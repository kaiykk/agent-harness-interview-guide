#!/usr/bin/env python3
"""
Mechanical CI gate, Knowledge Graph builder, and Doc-Gardening sensor
for agent-harness-interview-guide.

Inspired by OpenAI Harness Engineering:
- Every error message includes an actionable `FIX:` remediation instruction.
- Enforces One Home Per Fact via YAML frontmatter (`concepts` -> GLOSSARY.md anchors,
  `answers_questions` -> bidirectional backlink in 00-interview-questions/).
- Generates machine-readable `docs-graph.json` when `--write-graph` is passed.
- Prints a Doc-Gardening health report when `--garden` is passed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RULE_DOC_EXEMPT = {"AGENTS.md", "HANDOFF_SERVER_LABS.md"}
FRONTMATTER_DIRS = {
    "00-interview-questions",
    "01-foundations",
    "02-papers",
    "03-industry-cases",
    "04-repo-teardowns",
}
FRONTMATTER_EXEMPT_NAMES = {"INDEX.md", "GLOSSARY.md", "README.md"}

CHAT_LEAKAGE_PATTERNS = [
    "上一篇",
    "你刚背完",
    "前面我们聊",
    "刚才那篇",
    "上轮对话",
    "你前面学",
    "刚才讲过",
    "我们上一轮",
]

FORBIDDEN_CLICHES = [
    "底层逻辑",
    "降维打击",
    "打通",
    "抓手",
    "反杀",
    "拉满",
    "分锅",
    "铁律",
    "大坑",
    "挽具",
    "驾具",
]


def iter_markdown_files() -> list[Path]:
    return sorted(p for p in ROOT.rglob("*.md") if ".git" not in p.parts)


def slugify_heading(text: str) -> str:
    s = text.strip().lower()
    s = re.sub(r"`([^`]*)`", r"\1", s)
    s = re.sub(r"[^\w\u4e00-\u9fff\s-]", "", s)
    s = re.sub(r"\s+", "-", s)
    return s


def extract_anchors(md_path: Path) -> set[str]:
    anchors: set[str] = set()
    content = md_path.read_text(encoding="utf-8")
    in_code = False
    for line in content.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r"^#{1,6}\s+(.+?)\s*$", line)
        if m:
            anchors.add(slugify_heading(m.group(1)))
        for aid in re.findall(r'<a\s+id="([^"]+)"\s*>', line):
            anchors.add(aid.strip().lower())
    return anchors


def parse_frontmatter(md_path: Path) -> dict[str, object]:
    """Minimal zero-dependency YAML frontmatter parser for simple key: value / list fields."""
    text = md_path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, flags=re.S)
    if not m:
        return {}
    meta: dict[str, object] = {}
    for raw_line in m.group(1).splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        k = k.strip()
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            inner = v[1:-1].strip()
            items = [x.strip().strip("'\"") for x in inner.split(",") if x.strip()] if inner else []
            meta[k] = items
        else:
            meta[k] = v.strip("'\"")
    return meta


def strip_code_and_frontmatter(text: str) -> str:
    no_fm = re.sub(r"^---\s*\n.*?\n---\s*\n", "", text, flags=re.S)
    no_fences = re.sub(r"```.*?```", "", no_fm, flags=re.S)
    no_inline = re.sub(r"`[^`\n]+`", "", no_fences)
    return no_inline


def collect_internal_links(md_path: Path) -> list[tuple[str, Path, str]]:
    """Return list of (raw_target, resolved_path, anchor)."""
    results: list[tuple[str, Path, str]] = []
    text = strip_code_and_frontmatter(md_path.read_text(encoding="utf-8"))
    for match in re.finditer(r"!?\[[^\]]*\]\(([^)]+)\)", text):
        raw_target = match.group(1).strip()
        if raw_target.startswith(("http://", "https://", "mailto:")):
            continue
        target_part, _, anchor_part = raw_target.partition("#")
        target_path = md_path if not target_part else (md_path.parent / target_part).resolve()
        results.append((raw_target, target_path, anchor_part))
    return results


def check_links(md_files: list[Path]) -> tuple[list[str], dict[str, set[str]]]:
    errors: list[str] = []
    anchor_cache: dict[Path, set[str]] = {}
    outbound: dict[str, set[str]] = {}

    for md in md_files:
        rel = str(md.relative_to(ROOT)).replace("\\", "/")
        outbound[rel] = set()
        for raw_target, target_path, anchor_part in collect_internal_links(md):
            if not target_path.exists():
                errors.append(
                    f"[BROKEN LINK] {rel}: '{raw_target}' not found. "
                    f"FIX: update the relative path or create the target file."
                )
                continue
            try:
                target_rel = str(target_path.relative_to(ROOT)).replace("\\", "/")
                outbound[rel].add(target_rel)
            except ValueError:
                pass
            if anchor_part and target_path.suffix == ".md":
                if target_path not in anchor_cache:
                    anchor_cache[target_path] = extract_anchors(target_path)
                if anchor_part.lower() not in anchor_cache[target_path]:
                    errors.append(
                        f"[BROKEN ANCHOR] {rel}: '#{anchor_part}' missing in {target_path.relative_to(ROOT)}. "
                        f"FIX: add `<a id=\"{anchor_part}\"></a>` in target or fix the anchor slug."
                    )
    return errors, outbound


def check_cold_open_and_style(md_files: list[Path]) -> list[str]:
    errors: list[str] = []
    for md in md_files:
        rel_str = str(md.relative_to(ROOT)).replace("\\", "/")
        if rel_str in RULE_DOC_EXEMPT:
            continue
        body = strip_code_and_frontmatter(md.read_text(encoding="utf-8"))
        for phrase in CHAT_LEAKAGE_PATTERNS:
            if phrase in body:
                errors.append(
                    f"[CHAT LEAKAGE] {rel_str}: found '{phrase}'. "
                    f"FIX: rewrite using cold-open standalone phrasing with explicit markdown links."
                )
        for cliche in FORBIDDEN_CLICHES:
            if cliche in body:
                errors.append(
                    f"[CLICHE] {rel_str}: found '{cliche}'. "
                    f"FIX: replace buzzword with concrete engineering verbs/nouns."
                )
    return errors


def check_spoken_scripts(md_files: list[Path]) -> list[str]:
    errors: list[str] = []
    block_re = re.compile(
        r"<!--\s*spoken-script:start\s*-->(.*?)<!--\s*spoken-script:end\s*-->",
        flags=re.S,
    )
    checked = 0
    for md in md_files:
        rel_str = str(md.relative_to(ROOT)).replace("\\", "/")
        if rel_str in RULE_DOC_EXEMPT:
            continue
        content = strip_code_and_frontmatter(md.read_text(encoding="utf-8"))
        for idx, m in enumerate(block_re.finditer(content), 1):
            checked += 1
            script = m.group(1).strip()
            lines = [re.sub(r"^>\s*", "", ln).strip() for ln in script.splitlines()]
            cleaned = "\n".join(ln for ln in lines if ln)
            cn = len(re.findall(r"[\u4e00-\u9fff]", cleaned))
            en = len(re.findall(r"[A-Za-z0-9._%-]+", cleaned))
            est_sec = (cn + en * 1.2) / 245.0 * 60.0
            if est_sec > 60.0:
                errors.append(
                    f"[SPOKEN TOO LONG] {rel_str} #{idx}: {est_sec:.1f}s > 60.0s. "
                    f"FIX: trim to <= 215 Chinese chars so speaking time stays under 60s."
                )
            if est_sec < 25.0:
                errors.append(
                    f"[SPOKEN TOO SHORT] {rel_str} #{idx}: {est_sec:.1f}s < 25.0s. "
                    f"FIX: expand with concrete numbers and causal anchors."
                )
            sents = [s.strip() for s in re.split(r"[。！？\n]+", cleaned) if s.strip()]
            for s in sents:
                if len(s) > 40:
                    errors.append(
                        f"[SENTENCE TOO LONG] {rel_str} #{idx}: len={len(s)} > 40 -> '{s}'. "
                        f"FIX: split into two crisp short sentences (<= 35 chars each)."
                    )
            print(f"[SPOKEN OK] {rel_str} #{idx}: CN={cn}, EN={en}, est={est_sec:.1f}s")
    if checked == 0:
        errors.append("[NO SPOKEN SCRIPTS] Expected at least one <!-- spoken-script:start --> block.")
    return errors


def check_knowledge_graph(
    md_files: list[Path], outbound: dict[str, set[str]]
) -> tuple[list[str], dict[str, object]]:
    errors: list[str] = []
    glossary_path = ROOT / "01-foundations" / "GLOSSARY.md"
    glossary_anchors = extract_anchors(glossary_path) if glossary_path.exists() else set()

    nodes: dict[str, dict[str, object]] = {}
    id_to_rel: dict[str, str] = {}

    for md in md_files:
        rel = str(md.relative_to(ROOT)).replace("\\", "/")
        top_dir = rel.split("/")[0]
        if top_dir not in FRONTMATTER_DIRS or md.name in FRONTMATTER_EXEMPT_NAMES:
            continue
        meta = parse_frontmatter(md)
        if not meta:
            errors.append(
                f"[MISSING FRONTMATTER] {rel}: missing YAML frontmatter. "
                f"FIX: add `---` block with id, type, concepts, answers_questions, harness_layers, status."
            )
            continue
        required = ("id", "type", "concepts", "answers_questions", "harness_layers", "status")
        for key in required:
            if key not in meta:
                errors.append(
                    f"[FRONTMATTER FIELD] {rel}: missing '{key}'. "
                    f"FIX: add `{key}: ...` in frontmatter."
                )
        doc_id = str(meta.get("id", ""))
        if doc_id:
            if doc_id in id_to_rel:
                errors.append(
                    f"[DUPLICATE ID] '{doc_id}' used in both {id_to_rel[doc_id]} and {rel}. "
                    f"FIX: assign a unique frontmatter id."
                )
            id_to_rel[doc_id] = rel
        nodes[rel] = {
            "id": doc_id,
            "type": meta.get("type", ""),
            "concepts": meta.get("concepts", []),
            "answers_questions": meta.get("answers_questions", []),
            "harness_layers": meta.get("harness_layers", []),
            "status": meta.get("status", ""),
            "outbound_links": sorted(outbound.get(rel, set())),
        }

        # Validate every declared concept exists in GLOSSARY.md (One Home Per Fact)
        for concept in meta.get("concepts", []):  # type: ignore[union-attr]
            if str(concept).lower() not in glossary_anchors:
                errors.append(
                    f"[UNREGISTERED CONCEPT] {rel}: concept '{concept}' not found in GLOSSARY.md. "
                    f"FIX: define `<a id=\"{concept}\"></a>` in 01-foundations/GLOSSARY.md."
                )

    # Validate bidirectional backlinks between evidence docs and declared questions
    for rel, info in nodes.items():
        if info["type"] == "question":
            continue
        for qid in info["answers_questions"]:  # type: ignore[union-attr]
            q_rel = id_to_rel.get(str(qid))
            if not q_rel:
                errors.append(
                    f"[UNKNOWN QUESTION] {rel}: answers_questions references '{qid}', no matching question doc. "
                    f"FIX: create 00-interview-questions/{qid}-*.md or remove invalid id."
                )
                continue
            if rel not in outbound.get(q_rel, set()):
                errors.append(
                    f"[MISSING BACKLINK] {rel} claims answers_questions '{qid}', but {q_rel} does not link back to {rel}. "
                    f"FIX: add a markdown link to `{rel}` inside `{q_rel}`."
                )

    # Compute inbound link counts for orphan detection
    inbound: dict[str, set[str]] = {rel: set() for rel in nodes}
    for src, targets in outbound.items():
        for dst in targets:
            if dst in inbound and src != dst:
                inbound[dst].add(src)
    for rel, srcs in inbound.items():
        nodes[rel]["inbound_links"] = sorted(srcs)
        if not srcs:
            errors.append(
                f"[ORPHAN DOC] {rel}: zero inbound links from any other markdown file. "
                f"FIX: link `{rel}` from README.md, 00-interview-questions/INDEX.md, or a related doc."
            )

    graph = {
        "schema_version": 1,
        "glossary_concept_count": len(glossary_anchors),
        "node_count": len(nodes),
        "nodes": nodes,
    }
    return errors, graph


def check_labs() -> list[str]:
    errors: list[str] = []
    labs = sorted((ROOT / "05-labs").rglob("run_lab.py"))
    if not labs:
        errors.append("[NO LABS] Expected at least one runnable lab under 05-labs/**/run_lab.py")
        return errors
    for lab in labs:
        rel_str = str(lab.relative_to(ROOT)).replace("\\", "/")
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        res = subprocess.run(
            [sys.executable, str(lab)],
            cwd=str(lab.parent),
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            timeout=30,
        )
        if res.returncode != 0:
            errors.append(
                f"[LAB FAILED] {rel_str}: exit={res.returncode}. "
                f"FIX: inspect stderr and fix the lab script.\n{res.stderr}"
            )
        else:
            print(f"[LAB OK] {rel_str} exited 0")
    return errors


def print_garden_report(graph: dict[str, object]) -> None:
    nodes: dict[str, dict[str, object]] = graph["nodes"]  # type: ignore[assignment]
    by_type: dict[str, int] = {}
    concept_usage: dict[str, int] = {}
    for info in nodes.values():
        t = str(info["type"])
        by_type[t] = by_type.get(t, 0) + 1
        for c in info["concepts"]:  # type: ignore[union-attr]
            concept_usage[str(c)] = concept_usage.get(str(c), 0) + 1

    print("\n=== DOC-GARDENING HEALTH REPORT ===")
    print(f"Glossary concepts registered : {graph['glossary_concept_count']}")
    print(f"Graph nodes indexed          : {graph['node_count']} ({by_type})")
    if concept_usage:
        top = sorted(concept_usage.items(), key=lambda kv: (-kv[1], kv[0]))[:6]
        print("Most linked concepts         :", ", ".join(f"{k}({v})" for k, v in top))


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify handbook quality and knowledge graph.")
    parser.add_argument("--write-graph", action="store_true", help="Write docs-graph.json to repo root.")
    parser.add_argument("--garden", action="store_true", help="Print Doc-Gardening health report.")
    args = parser.parse_args()

    md_files = iter_markdown_files()
    print(f"Scanning {len(md_files)} markdown files in {ROOT} ...")
    all_errors: list[str] = []

    link_errors, outbound = check_links(md_files)
    graph_errors, graph = check_knowledge_graph(md_files, outbound)
    if args.write_graph and not graph_errors:
        out_path = ROOT / "docs-graph.json"
        out_path.write_text(json.dumps(graph, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[GRAPH WRITTEN] {out_path.relative_to(ROOT)}")
        # Re-check links so references to freshly generated docs-graph.json pass on first bootstrap
        link_errors, outbound = check_links(md_files)

    all_errors.extend(link_errors)
    all_errors.extend(check_cold_open_and_style(md_files))
    all_errors.extend(check_spoken_scripts(md_files))
    all_errors.extend(graph_errors)
    all_errors.extend(check_labs())

    if args.garden:
        print_garden_report(graph)

    if all_errors:
        print("\n=== VERIFICATION FAILED ===")
        for err in all_errors:
            print(" -", err)
        return 1

    print("\n=== ALL CHECKS PASSED (0 errors) ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
