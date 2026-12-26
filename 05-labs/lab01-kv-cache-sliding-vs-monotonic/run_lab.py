#!/usr/bin/env python3
"""
Lab 01: KV Cache Prefix Simulation — No Compaction vs Sliding-Window Stub vs Monotonic Boundary.

Demonstrates why naive per-step sliding-window stub replacement destroys Prompt Cache
and burns >80% of total cost on 12.5x-priced cache_write tokens.
Zero external dependencies; runs in < 0.1s.
"""

from __future__ import annotations

from dataclasses import dataclass

# Pricing in USD per 1M tokens (Sonnet-class 12.5x write-to-read ratio)
PRICE_CACHE_READ = 0.30
PRICE_CACHE_WRITE = 3.75  # 12.5x cache_read
PRICE_OUTPUT = 15.00

SYSTEM_PROMPT_TOKENS = 4_000
STUB_TOKENS = 40
OUTPUT_TOKENS_PER_STEP = 180


@dataclass
class SimResult:
    name: str
    steps: int
    total_cache_read: int
    total_cache_write: int
    total_output: int
    peak_context_tokens: int
    cache_write_events: int

    @property
    def read_cost(self) -> float:
        return self.total_cache_read / 1_000_000 * PRICE_CACHE_READ

    @property
    def write_cost(self) -> float:
        return self.total_cache_write / 1_000_000 * PRICE_CACHE_WRITE

    @property
    def output_cost(self) -> float:
        return self.total_output / 1_000_000 * PRICE_OUTPUT

    @property
    def total_cost(self) -> float:
        return self.read_cost + self.write_cost + self.output_cost

    @property
    def write_cost_share(self) -> float:
        return (self.write_cost / self.total_cost * 100.0) if self.total_cost else 0.0


def build_workload(steps: int = 177) -> list[int]:
    """Deterministic realistic tool-output token sizes per step."""
    sizes: list[int] = []
    for i in range(steps):
        if i % 7 == 0:
            sizes.append(4_500)  # Large grep / log dump
        elif i % 3 == 0:
            sizes.append(1_800)  # File read
        else:
            sizes.append(650)    # Short tool call + assistant response
    return sizes


def compute_prefix_match(prev_parts: list[tuple[int, str]], curr_parts: list[tuple[int, str]]) -> int:
    """Return total matched prefix tokens before the first byte-level divergence."""
    matched = 0
    for (p_tok, p_sig), (c_tok, c_sig) in zip(prev_parts, curr_parts):
        if p_tok == c_tok and p_sig == c_sig:
            matched += c_tok
        else:
            break
    return matched


def simulate(strategy: str, step_tokens: list[int]) -> SimResult:
    prev_parts: list[tuple[int, str]] = []
    # State per step index: (tokens, version_tag)
    history: list[tuple[int, str]] = []

    total_read = 0
    total_write = 0
    total_out = 0
    peak_ctx = 0
    big_writes = 0

    keep_recent = 10
    high_watermark = 110_000
    monotonic_cut_idx = 0

    for step_idx, tok in enumerate(step_tokens):
        history.append((tok, f"raw:{step_idx}"))

        if strategy == "no_compaction":
            pass
        elif strategy == "sliding_window":
            # Anti-pattern: every step shifts window by 1 and rewrites history[step_idx - keep_recent]
            if len(history) > keep_recent:
                old_idx = len(history) - keep_recent - 1
                history[old_idx] = (STUB_TOKENS, f"stub:{old_idx}")
        elif strategy == "monotonic_boundary":
            # Best practice: do nothing until high watermark, then compact once and lock forever
            curr_sum = SYSTEM_PROMPT_TOKENS + sum(t for t, _ in history)
            if curr_sum >= high_watermark:
                new_cut = max(monotonic_cut_idx, len(history) - keep_recent)
                for j in range(monotonic_cut_idx, new_cut):
                    history[j] = (STUB_TOKENS, f"stub:{j}")
                monotonic_cut_idx = new_cut
        else:
            raise ValueError(f"Unknown strategy: {strategy}")

        curr_parts = [(SYSTEM_PROMPT_TOKENS, "sys:v1")] + history
        curr_total = sum(t for t, _ in curr_parts)
        peak_ctx = max(peak_ctx, curr_total)

        matched = compute_prefix_match(prev_parts, curr_parts)
        written = curr_total - matched

        total_read += matched
        total_write += written
        total_out += OUTPUT_TOKENS_PER_STEP
        if written > tok + 2_000:
            big_writes += 1

        prev_parts = list(curr_parts)

    return SimResult(
        name=strategy,
        steps=len(step_tokens),
        total_cache_read=total_read,
        total_cache_write=total_write,
        total_output=total_out,
        peak_context_tokens=peak_ctx,
        cache_write_events=big_writes,
    )


def main() -> int:
    workload = build_workload(steps=177)
    results = [
        simulate("no_compaction", workload),
        simulate("sliding_window", workload),
        simulate("monotonic_boundary", workload),
    ]

    print(f"=== Lab 01: 177-Step Agent KV Cache Simulation (write = 12.5x read) ===")
    header = (
        f"{'Strategy':<20} | {'Peak Ctx':>9} | {'CacheRead(M)':>12} | "
        f"{'CacheWrite(M)':>13} | {'RewriteEvts':>11} | {'Total($)':>8} | {'WriteShare':>10}"
    )
    print(header)
    print("-" * len(header))
    for r in results:
        print(
            f"{r.name:<20} | {r.peak_context_tokens:>9,d} | "
            f"{r.total_cache_read / 1e6:>12.2f} | {r.total_cache_write / 1e6:>13.2f} | "
            f"{r.cache_write_events:>11d} | {r.total_cost:>8.2f} | {r.write_cost_share:>9.1f}%"
        )

    no_comp = results[0]
    sliding = results[1]
    monotonic = results[2]
    assert sliding.total_cost > no_comp.total_cost, "Expected sliding window to cost even more than no compaction"
    assert sliding.write_cost_share > 80.0, "Expected sliding window to burn >80% cost on cache_write"
    assert monotonic.total_cost < sliding.total_cost * 0.55, "Expected monotonic boundary to cut cost sharply"
    print(
        f"\n[VERIFIED] Sliding-window burns {sliding.write_cost_share:.1f}% on cache_write "
        f"(${sliding.total_cost:.2f}, even higher than no_compaction ${no_comp.total_cost:.2f}), "
        f"while monotonic boundary drops total cost to ${monotonic.total_cost:.2f} "
        f"(saving {(1 - monotonic.total_cost / sliding.total_cost) * 100:.1f}%)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
