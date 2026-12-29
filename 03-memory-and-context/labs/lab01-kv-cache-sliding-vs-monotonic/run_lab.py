#!/usr/bin/env python3
"""
Lab 01: KV Cache Prefix Simulation — No Compaction vs Level-Triggered Sliding Stub
vs Two-Threshold Monotonic Hysteresis.

Compares sliding-window stubbing and monotonic hysteresis at the EXACT SAME high-watermark
trigger (110K tokens, ~55%–60% of a 200K window), accounts for >200K 2x long-context pricing
surcharge / overflow risk, and optionally simulates 5-minute Prompt Cache TTL expirations
across inter-turn pauses (--simulate-ttl).

Zero external dependencies; runs in < 0.1s.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass

# Pricing in USD per 1M tokens (Anthropic Sonnet-class 5-min TTL 12.5x write-to-read ratio)
PRICE_CACHE_READ = 0.30
PRICE_CACHE_WRITE = 3.75      # 12.5x cache_read
PRICE_OUTPUT = 15.00

# Anthropic >200K long-context surcharge (2x input/cache rates, 1.5x output)
CONTEXT_LIMIT = 200_000
PRICE_CACHE_READ_LONG = 0.60
PRICE_CACHE_WRITE_LONG = 7.50
PRICE_OUTPUT_LONG = 22.50

SYSTEM_PROMPT_TOKENS = 4_000
STUB_TOKENS = 40
OUTPUT_TOKENS_PER_STEP = 300

# Apples-to-apples compaction watermarks (both strategies activate at the SAME 110K threshold)
HIGH_WATERMARK = 110_000
PROTECT_RECENT_TOKENS = 30_000  # Low-watermark trailing tail kept intact during bulk compaction


@dataclass
class SimResult:
    name: str
    steps: int
    total_cache_read: int
    total_cache_write: int
    total_output: int
    read_cost: float
    write_cost: float
    output_cost: float
    peak_context_tokens: int
    overflow_steps: int
    cache_write_events: int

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


def find_protected_start_idx(history: list[tuple[int, str]], protect_budget: int) -> int:
    """Return index of the earliest message kept inside the trailing protection budget."""
    acc = 0
    for idx in range(len(history) - 1, -1, -1):
        acc += history[idx][0]
        if acc >= protect_budget:
            return idx
    return 0


def simulate(strategy: str, step_tokens: list[int], simulate_ttl: bool = False) -> SimResult:
    prev_parts: list[tuple[int, str]] = []
    history: list[tuple[int, str]] = []

    total_read = 0
    total_write = 0
    total_out = 0
    read_cost = 0.0
    write_cost = 0.0
    output_cost = 0.0
    peak_ctx = 0
    overflow_steps = 0
    big_writes = 0

    # Simulate 3 inter-turn user pauses > 5 min in a 4-turn 59-min session
    ttl_expiry_steps = {44, 88, 132} if simulate_ttl else set()

    sliding_active = False
    sliding_cut_idx = 0
    monotonic_cut_idx = 0

    for step_idx, tok in enumerate(step_tokens):
        step_msg_tokens = tok + OUTPUT_TOKENS_PER_STEP
        history.append((step_msg_tokens, f"raw:{step_idx}"))
        curr_sum = SYSTEM_PROMPT_TOKENS + sum(t for t, _ in history)

        if strategy == "no_compaction":
            pass
        elif strategy == "sliding_window":
            # Level-triggered sliding window (reproduces Tencent's failure mode):
            # Activates at HIGH_WATERMARK (110K), then on every subsequent step stubs
            # whatever newly exits the rolling 90K tail (~1 msg/step -> rewrites ~80K–110K/step).
            if curr_sum >= HIGH_WATERMARK:
                sliding_active = True
            if sliding_active:
                protect_start = find_protected_start_idx(history, HIGH_WATERMARK - 20_000)
                while sliding_cut_idx < protect_start:
                    history[sliding_cut_idx] = (STUB_TOKENS, f"stub:{sliding_cut_idx}")
                    sliding_cut_idx += 1
        elif strategy == "monotonic_hysteresis":
            # Two-threshold hysteresis (correct engineering fix):
            # Trigger at the EXACT SAME HIGH_WATERMARK (110K), compact aggressively down toward
            # LOW_WATERMARK (~30K-50K recent tail), then FREEZE all edits until climbing back to 110K.
            if curr_sum >= HIGH_WATERMARK:
                protect_start = find_protected_start_idx(history, PROTECT_RECENT_TOKENS)
                new_cut = max(monotonic_cut_idx, protect_start)
                for j in range(monotonic_cut_idx, new_cut):
                    history[j] = (STUB_TOKENS, f"stub:{j}")
                monotonic_cut_idx = new_cut
        else:
            raise ValueError(f"Unknown strategy: {strategy}")

        curr_parts = [(SYSTEM_PROMPT_TOKENS, "sys:v1")] + history
        curr_total = sum(t for t, _ in curr_parts)
        peak_ctx = max(peak_ctx, curr_total)

        if step_idx in ttl_expiry_steps:
            matched = 0  # Prompt cache TTL (5 min) expired during user pause
        else:
            matched = compute_prefix_match(prev_parts, curr_parts)
        written = curr_total - matched

        is_long = curr_total > CONTEXT_LIMIT
        if is_long:
            overflow_steps += 1
            r_rate, w_rate, o_rate = PRICE_CACHE_READ_LONG, PRICE_CACHE_WRITE_LONG, PRICE_OUTPUT_LONG
        else:
            r_rate, w_rate, o_rate = PRICE_CACHE_READ, PRICE_CACHE_WRITE, PRICE_OUTPUT

        total_read += matched
        total_write += written
        total_out += OUTPUT_TOKENS_PER_STEP
        read_cost += matched / 1_000_000 * r_rate
        write_cost += written / 1_000_000 * w_rate
        output_cost += OUTPUT_TOKENS_PER_STEP / 1_000_000 * o_rate

        # Exclude step 0 initial cold-start prompt write from rewrite events
        if step_idx > 0 and written > step_msg_tokens + 2_000:
            big_writes += 1

        prev_parts = list(curr_parts)

    return SimResult(
        name=strategy,
        steps=len(step_tokens),
        total_cache_read=total_read,
        total_cache_write=total_write,
        total_output=total_out,
        read_cost=read_cost,
        write_cost=write_cost,
        output_cost=output_cost,
        peak_context_tokens=peak_ctx,
        overflow_steps=overflow_steps,
        cache_write_events=big_writes,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Lab 01 KV Cache Compaction Simulator")
    parser.add_argument(
        "--simulate-ttl",
        action="store_true",
        help="Simulate 3 inter-turn >5min Prompt Cache TTL expirations across 4 turns.",
    )
    args = parser.parse_args()

    workload = build_workload(steps=177)
    results = [
        simulate("no_compaction", workload, simulate_ttl=args.simulate_ttl),
        simulate("sliding_window", workload, simulate_ttl=args.simulate_ttl),
        simulate("monotonic_hysteresis", workload, simulate_ttl=args.simulate_ttl),
    ]

    ttl_note = " + 3x TTL expiry" if args.simulate_ttl else ""
    print(f"=== Lab 01: 177-Step KV Cache Simulation (same 110K trigger, write=12.5x read{ttl_note}) ===")
    header = (
        f"{'Strategy':<21} | {'Peak Ctx':>10} | {'Over200K':>8} | {'CacheRead(M)':>12} | "
        f"{'CacheWrite(M)':>13} | {'RewriteEvts':>11} | {'Total($)':>8} | {'WriteShare':>10}"
    )
    print(header)
    print("-" * len(header))
    for r in results:
        peak_str = f"{r.peak_context_tokens:,d}"
        over_str = f"{r.overflow_steps} steps" if r.overflow_steps else "0"
        print(
            f"{r.name:<21} | {peak_str:>10} | {over_str:>8} | "
            f"{r.total_cache_read / 1e6:>12.2f} | {r.total_cache_write / 1e6:>13.2f} | "
            f"{r.cache_write_events:>11d} | {r.total_cost:>8.2f} | {r.write_cost_share:>9.1f}%"
        )

    no_comp, sliding, monotonic = results
    assert no_comp.overflow_steps > 0, "Expected no_compaction to overflow 200K window"
    assert sliding.total_cost > no_comp.total_cost, "Expected sliding window to cost more than no compaction"
    assert sliding.write_cost_share > 80.0, "Expected sliding window to burn >80% cost on cache_write"
    assert monotonic.total_cost < sliding.total_cost * 0.25, "Expected monotonic hysteresis to slash cost sharply"
    print(
        f"\n[VERIFIED] At the same 110K trigger, sliding_window burns {sliding.write_cost_share:.1f}% on cache_write "
        f"(${sliding.total_cost:.2f}, {sliding.cache_write_events} rewrite events), while monotonic_hysteresis drops total cost "
        f"to ${monotonic.total_cost:.2f} ({monotonic.cache_write_events} rewrite events, saving "
        f"{(1 - monotonic.total_cost / sliding.total_cost) * 100:.1f}%). no_compaction overflows 200K on {no_comp.overflow_steps} steps."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
