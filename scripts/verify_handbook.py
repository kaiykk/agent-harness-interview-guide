#!/usr/bin/env python3
"""
Mechanical CI gate, Knowledge Graph builder, and Doc-Gardening sensor
for agent-harness-interview-guide.

Inspired by OpenAI Harness Engineering:
- Every error message includes an actionable `FIX:` remediation instruction.
- Enforces One Home Per Fact via YAML frontmatter (`concepts` -> explicit
  `<a id="...">` anchors in GLOSSARY.md; `answers_questions` -> bidirectional
  backlink in type=question docs under 00-interview-questions/).
- Generates machine-readable `docs-graph.json` when `--write-graph` is passed,
  and fails CI if `docs-graph.json` is stale when `--check-graph` is passed.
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

RULE_DOC_EXEMPT = {"AGENTS.md", "HANDOFF_SERVER_LABS.md", "PROGRESS.md"}
FRONTMATTER_DIRS = {
    "00-interview-questions",
    "01-foundations",
    "02-harness-core",
    "03-memory-and-context",
    "04-tools-mcp-skills",
    "05-eval-and-observability",
    "06-agentic-rl",
    "07-harness-rsi",
}
TOPIC_SLOTS = {"papers", "cases", "repos", "labs"}
FRONTMATTER_EXEMPT_NAMES = {"INDEX.md", "GLOSSARY.md"}


def is_frontmatter_exempt(rel: str, name: str) -> bool:
    if name in FRONTMATTER_EXEMPT_NAMES:
        return True
    parts = rel.split("/")
    # Exempt domain overview README (`02-harness-core/README.md`) and
    # empty 4-slot placeholder README (`04-tools-mcp-skills/papers/README.md`),
    # while STILL requiring frontmatter for real lab docs (`<domain>/labs/<lab>/README.md`).
    if name == "README.md":
        if len(parts) == 2:
            return True
        if len(parts) == 3 and parts[1] in TOPIC_SLOTS:
            return True
    return False


def derive_topic(top_dir: str) -> str:
    return re.sub(r"^\d+-", "", top_dir)

ALLOWED_TYPES = {"question", "foundation", "paper", "case", "repo", "lab"}
ALLOWED_LAYERS = {"I_obs", "C", "L", "I_act", "S", "V"}
ALLOWED_STATUS = {"draft", "needs_revision", "verified"}
SPOKEN_REQUIRED_TYPES = {"question", "paper", "case", "repo"}
LIST_FIELDS = ("concepts", "answers_questions", "harness_layers")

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
    """Extract both Markdown heading slugs and explicit `<a id="...">` anchors."""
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
        for aid in re.findall(r'<a\s+id=["\']([^"\']+)["\']\s*>', line):
            anchors.add(aid.strip().lower())
    return anchors


def extract_explicit_anchors(md_path: Path) -> set[str]:
    """Extract ONLY explicit `<a id="...">` concept anchors (excludes section headings)."""
    anchors: set[str] = set()
    content = md_path.read_text(encoding="utf-8")
    in_code = False
    for line in content.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        for aid in re.findall(r'<a\s+id=["\']([^"\']+)["\']\s*>', line):
            anchors.add(aid.strip().lower())
    return anchors


def parse_frontmatter(md_path: Path) -> dict[str, object]:
    """Zero-dependency YAML frontmatter parser supporting scalars, inline lists, and block lists."""
    text = md_path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, flags=re.S)
    if not m:
        return {}
    meta: dict[str, object] = {}
    current_list_key: str | None = None
    for raw_line in m.group(1).splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if re.match(r"^\s*-\s+", raw_line) and current_list_key is not None:
            item = re.sub(r"^\s*-\s+", "", raw_line).strip().strip("'\"")
            existing = meta.get(current_list_key)
            if isinstance(existing, list):
                existing.append(item)
            else:
                meta[current_list_key] = [item]
            continue
        current_list_key = None
        if ":" not in stripped:
            continue
        k, v = stripped.split(":", 1)
        k = k.strip()
        v = v.strip()
        if v == "":
            # Prepare for a possible YAML block list on subsequent indented `- item` lines
            meta[k] = []
            current_list_key = k
        elif v.startswith("[") and v.endswith("]"):
            inner = v[1:-1].strip()
            items = [x.strip().strip("'\"") for x in inner.split(",") if x.strip()] if inner else []
            meta[k] = items
        else:
            meta[k] = v.strip("'\"")
    return meta


def strip_frontmatter_and_fences(text: str) -> str:
    no_fm = re.sub(r"^---\s*\n.*?\n---\s*\n", "", text, flags=re.S)
    no_fences = re.sub(r"```.*?```", "", no_fm, flags=re.S)
    return no_fences


def strip_code_and_frontmatter(text: str) -> str:
    no_fences = strip_frontmatter_and_fences(text)
    no_inline = re.sub(r"`[^`\n]+`", "", no_fences)
    return no_inline


def collect_internal_links(md_path: Path) -> list[tuple[str, Path, str]]:
    """Return list of (raw_target, resolved_path, anchor)."""
    results: list[tuple[str, Path, str]] = []
    text = strip_code_and_frontmatter(md_path.read_text(encoding="utf-8"))
    for match in re.finditer(r"!?\[[^\]]*\]\(([^)]+)\)", text):
        raw_inner = match.group(1).strip()
        # Strip optional markdown link title: path.md "title" or path.md 'title'
        raw_target = re.split(r'\s+(?=["\'])', raw_inner, maxsplit=1)[0].strip()
        if raw_target.startswith("<") and raw_target.endswith(">"):
            raw_target = raw_target[1:-1].strip()
        if raw_target.startswith(("http://", "https://", "mailto:")):
            continue
        target_part, _, anchor_part = raw_target.partition("#")
        target_path = md_path if not target_part else (md_path.parent / target_part).resolve()
        results.append((raw_target, target_path, anchor_part))
    return results


def check_links(md_files: list[Path]) -> tuple[list[str], dict[str, set[str]], dict[str, set[str]]]:
    errors: list[str] = []
    anchor_cache: dict[Path, set[str]] = {}
    outbound: dict[str, set[str]] = {}
    glossary_refs: dict[str, set[str]] = {}
    glossary_resolved = (ROOT / "01-foundations" / "GLOSSARY.md").resolve()

    for md in md_files:
        rel = str(md.relative_to(ROOT)).replace("\\", "/")
        outbound[rel] = set()
        glossary_refs[rel] = set()
        for raw_target, target_path, anchor_part in collect_internal_links(md):
            try:
                target_rel = str(target_path.relative_to(ROOT)).replace("\\", "/")
            except ValueError:
                errors.append(
                    f"[LINK ESCAPES REPO] {rel}: '{raw_target}' resolves outside repository root. "
                    f"FIX: use a relative link inside the repository or an external https:// URL."
                )
                continue
            if not target_path.exists():
                errors.append(
                    f"[BROKEN LINK] {rel}: '{raw_target}' not found. "
                    f"FIX: update the relative path or create the target file."
                )
                continue
            outbound[rel].add(target_rel)
            if anchor_part and target_path.suffix == ".md":
                if target_path not in anchor_cache:
                    anchor_cache[target_path] = extract_anchors(target_path)
                if anchor_part.lower() not in anchor_cache[target_path]:
                    errors.append(
                        f"[BROKEN ANCHOR] {rel}: '#{anchor_part}' missing in {target_rel}. "
                        f"FIX: add `<a id=\"{anchor_part}\"></a>` in target or fix the anchor slug."
                    )
                elif target_path == glossary_resolved:
                    glossary_refs[rel].add(anchor_part.lower())
    return errors, outbound, glossary_refs


def check_cold_open_and_style(md_files: list[Path]) -> list[str]:
    errors: list[str] = []
    for md in md_files:
        rel_str = str(md.relative_to(ROOT)).replace("\\", "/")
        if rel_str in RULE_DOC_EXEMPT:
            continue
        raw_no_fences = strip_frontmatter_and_fences(md.read_text(encoding="utf-8"))
        for code_span in re.findall(r"`([^`\n]+)`", raw_no_fences):
            if r"\$" in code_span:
                errors.append(
                    f"[ESCAPED DOLLAR IN CODE] {rel_str}: found '\\$' inside inline code `{code_span}`. "
                    f"FIX: write bare '$' inside backticks (backslashes render literally in Markdown code spans)."
                )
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


def check_spoken_scripts(md_files: list[Path], nodes: dict[str, dict[str, object]]) -> list[str]:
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
        # Keep inline backtick text intact so spoken terms like `mini-SWE-agent` are counted!
        content = strip_frontmatter_and_fences(md.read_text(encoding="utf-8"))
        matches = list(block_re.finditer(content))
        node_info = nodes.get(rel_str)
        if node_info and str(node_info.get("type", "")) in SPOKEN_REQUIRED_TYPES and not matches:
            errors.append(
                f"[MISSING SPOKEN SCRIPT] {rel_str}: type='{node_info['type']}' requires a spoken script block. "
                f"FIX: add a 45-55s `<!-- spoken-script:start --> ... <!-- spoken-script:end -->` section."
            )
            continue

        for idx, m in enumerate(matches, 1):
            checked += 1
            raw_script = m.group(1).strip()
            # Unwrap markdown formatting (inline code backticks, bold/italic) while preserving spoken words
            unwrapped = re.sub(r"`([^`\n]+)`", r"\1", raw_script)
            unwrapped = re.sub(r"\*\*([^*]+)\*\*", r"\1", unwrapped)
            lines = [re.sub(r"^>\s*", "", ln).strip() for ln in unwrapped.splitlines()]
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
                # Count Chinese chars + weighted English/number tokens so long technical names don't force awkward splits
                s_cn = len(re.findall(r"[\u4e00-\u9fff]", s))
                s_en = len(re.findall(r"[A-Za-z0-9._%-]+", s))
                weighted_len = s_cn + s_en * 1.5
                if weighted_len > 40.0:
                    errors.append(
                        f"[SENTENCE TOO LONG] {rel_str} #{idx}: weighted_len={weighted_len:.1f} > 40 -> '{s}'. "
                        f"FIX: split into two crisp short sentences (<= 35 weighted chars each)."
                    )
            print(f"[SPOKEN OK] {rel_str} #{idx}: CN={cn}, EN={en}, est={est_sec:.1f}s")
    if checked == 0:
        errors.append("[NO SPOKEN SCRIPTS] Expected at least one <!-- spoken-script:start --> block.")
    return errors


def check_knowledge_graph(
    md_files: list[Path],
    outbound: dict[str, set[str]],
    glossary_refs: dict[str, set[str]],
) -> tuple[list[str], dict[str, object], set[str]]:
    errors: list[str] = []
    glossary_path = ROOT / "01-foundations" / "GLOSSARY.md"
    glossary_concepts = extract_explicit_anchors(glossary_path) if glossary_path.exists() else set()

    nodes: dict[str, dict[str, object]] = {}
    id_to_rel: dict[str, str] = {}

    for md in md_files:
        rel = str(md.relative_to(ROOT)).replace("\\", "/")
        top_dir = rel.split("/")[0]
        if top_dir not in FRONTMATTER_DIRS or is_frontmatter_exempt(rel, md.name):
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

        # Enforce strict list types for list fields
        bad_type = False
        for lf in LIST_FIELDS:
            if lf in meta and not isinstance(meta[lf], list):
                bad_type = True
                errors.append(
                    f"[FRONTMATTER TYPE] {rel}: '{lf}' must be a YAML list (e.g. `[a, b]`), got {type(meta[lf]).__name__}. "
                    f"FIX: rewrite `{lf}` as an inline `[...]` or indented `- item` YAML list."
                )
        if bad_type:
            continue

        doc_type = str(meta.get("type", ""))
        if doc_type and doc_type not in ALLOWED_TYPES:
            errors.append(
                f"[INVALID TYPE] {rel}: type '{doc_type}' not in {sorted(ALLOWED_TYPES)}. "
                f"FIX: set `type` to one of {sorted(ALLOWED_TYPES)}."
            )

        doc_status = str(meta.get("status", ""))
        if doc_status and doc_status not in ALLOWED_STATUS:
            errors.append(
                f"[INVALID STATUS] {rel}: status '{doc_status}' not in {sorted(ALLOWED_STATUS)}. "
                f"FIX: set `status` to one of {sorted(ALLOWED_STATUS)}."
            )

        layers = [str(x) for x in meta.get("harness_layers", [])]  # type: ignore[union-attr]
        for layer in layers:
            if layer not in ALLOWED_LAYERS:
                errors.append(
                    f"[INVALID LAYER] {rel}: harness_layer '{layer}' not in {sorted(ALLOWED_LAYERS)}. "
                    f"FIX: use standard layer codes {sorted(ALLOWED_LAYERS)}."
                )

        doc_id = str(meta.get("id", ""))
        if doc_id:
            if doc_id in id_to_rel:
                errors.append(
                    f"[DUPLICATE ID] '{doc_id}' used in both {id_to_rel[doc_id]} and {rel}. "
                    f"FIX: assign a unique frontmatter id."
                )
            id_to_rel[doc_id] = rel

        concepts = [str(c) for c in meta.get("concepts", [])]  # type: ignore[union-attr]
        answers_q = [str(q) for q in meta.get("answers_questions", [])]  # type: ignore[union-attr]

        nodes[rel] = {
            "id": doc_id,
            "type": doc_type,
            "topic": derive_topic(top_dir),
            "concepts": concepts,
            "answers_questions": answers_q,
            "harness_layers": layers,
            "status": doc_status,
            "outbound_links": sorted(outbound.get(rel, set())),
            "glossary_body_refs": sorted(glossary_refs.get(rel, set())),
        }

        # Validate every declared concept exists as an explicit <a id="..."> in GLOSSARY.md
        for concept in concepts:
            if concept.lower() not in glossary_concepts:
                errors.append(
                    f"[UNREGISTERED CONCEPT] {rel}: concept '{concept}' not found as `<a id=\"{concept}\">` in GLOSSARY.md. "
                    f"FIX: define `<a id=\"{concept}\"></a>` in 01-foundations/GLOSSARY.md."
                )

    # Validate bidirectional backlinks between evidence docs and declared question docs
    for rel, info in nodes.items():
        if info["type"] == "question":
            continue
        for qid in info["answers_questions"]:  # type: ignore[union-attr]
            q_rel = id_to_rel.get(str(qid))
            if not q_rel:
                errors.append(
                    f"[UNKNOWN QUESTION] {rel}: answers_questions references '{qid}', no matching question doc. "
                    f"FIX: create 00-interview-questions/{qid}-*.md or leave `answers_questions: []` until the question exists."
                )
                continue
            if nodes[q_rel]["type"] != "question":
                errors.append(
                    f"[NON-QUESTION TARGET] {rel}: answers_questions references '{qid}' ({q_rel}), which has type='{nodes[q_rel]['type']}', not 'question'. "
                    f"FIX: reference only `type: question` docs in `answers_questions`."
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
        "schema_version": 2,
        "glossary_concept_count": len(glossary_concepts),
        "node_count": len(nodes),
        "nodes": nodes,
    }
    return errors, graph, glossary_concepts


def check_labs() -> list[str]:
    errors: list[str] = []
    labs = sorted(p for p in ROOT.rglob("run_lab.py") if ".git" not in p.parts)
    if not labs:
        errors.append("[NO LABS] Expected at least one runnable lab (`**/labs/**/run_lab.py`)")
        return errors
    for lab in labs:
        rel_str = str(lab.relative_to(ROOT)).replace("\\", "/")
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        try:
            res = subprocess.run(
                [sys.executable, str(lab)],
                cwd=str(lab.parent),
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                timeout=30,
            )
        except subprocess.TimeoutExpired:
            errors.append(
                f"[LAB TIMEOUT] {rel_str}: exceeded 30s timeout. "
                f"FIX: ensure default no-arg run executes fast deterministic --dry-run mode (< 5s, zero network calls)."
            )
            continue
        if res.returncode != 0:
            errors.append(
                f"[LAB FAILED] {rel_str}: exit={res.returncode}. "
                f"FIX: inspect stderr and fix the lab script.\n{res.stderr}"
            )
        else:
            print(f"[LAB OK] {rel_str} exited 0")
    return errors


def print_garden_report(graph: dict[str, object], glossary_concepts: set[str]) -> None:
    nodes: dict[str, dict[str, object]] = graph["nodes"]  # type: ignore[assignment]
    by_type: dict[str, int] = {}
    by_topic: dict[str, int] = {}
    concept_usage: dict[str, int] = {}
    for info in nodes.values():
        t = str(info["type"])
        by_type[t] = by_type.get(t, 0) + 1
        tp = str(info.get("topic", "unknown"))
        by_topic[tp] = by_topic.get(tp, 0) + 1
        for c in info["concepts"]:  # type: ignore[union-attr]
            concept_usage[str(c).lower()] = concept_usage.get(str(c).lower(), 0) + 1

    unused_concepts = sorted(c for c in glossary_concepts if c not in concept_usage)
    thin_questions = [
        (
            info["id"],
            rel,
            len([s for s in info.get("inbound_links", []) if s in nodes]),  # type: ignore[arg-type]
        )
        for rel, info in nodes.items()
        if info["type"] == "question"
        and len([s for s in info.get("inbound_links", []) if s in nodes]) < 3  # type: ignore[arg-type]
    ]
    drift_items: list[str] = []
    for rel, info in nodes.items():
        fm_set = {str(c).lower() for c in info["concepts"]}  # type: ignore[union-attr]
        body_set = {str(c).lower() for c in info.get("glossary_body_refs", [])}  # type: ignore[union-attr]
        only_body = sorted(body_set - fm_set)
        if only_body:
            drift_items.append(f"{rel} links {only_body} in body without frontmatter declaration")

    print("\n=== DOC-GARDENING HEALTH REPORT ===")
    print(f"Glossary explicit concepts   : {graph['glossary_concept_count']}")
    print(f"Graph nodes indexed          : {graph['node_count']} ({by_type})")
    print(f"Nodes by domain topic        : {by_topic}")
    if concept_usage:
        top = sorted(concept_usage.items(), key=lambda kv: (-kv[1], kv[0]))[:6]
        print("Most linked concepts         :", ", ".join(f"{k}({v})" for k, v in top))
    print("Unused glossary concepts     :", ", ".join(unused_concepts) if unused_concepts else "none")
    if thin_questions:
        print("Questions with <3 evidence   :", ", ".join(f"{qid}({cnt})" for qid, _, cnt in thin_questions))
    else:
        print("Questions with <3 evidence   : none")
    if drift_items:
        print("Frontmatter/body link drift  :")
        for d in drift_items:
            print("  *", d)
    else:
        print("Frontmatter/body link drift  : none")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify handbook quality and knowledge graph.")
    parser.add_argument("--write-graph", action="store_true", help="Write docs-graph.json to repo root.")
    parser.add_argument("--check-graph", action="store_true", help="Fail if committed docs-graph.json is stale.")
    parser.add_argument("--garden", action="store_true", help="Print Doc-Gardening health report.")
    args = parser.parse_args()

    md_files = iter_markdown_files()
    print(f"Scanning {len(md_files)} markdown files in {ROOT} ...")
    all_errors: list[str] = []

    link_errors, outbound, glossary_refs = check_links(md_files)
    graph_errors, graph, glossary_concepts = check_knowledge_graph(md_files, outbound, glossary_refs)
    rendered_graph = json.dumps(graph, ensure_ascii=False, indent=2) + "\n"
    graph_path = ROOT / "docs-graph.json"

    if args.write_graph and not graph_errors:
        graph_path.write_text(rendered_graph, encoding="utf-8")
        print(f"[GRAPH WRITTEN] {graph_path.relative_to(ROOT)}")
        # Re-check links so references to freshly generated docs-graph.json pass on bootstrap
        link_errors, outbound, glossary_refs = check_links(md_files)
        graph_errors, graph, glossary_concepts = check_knowledge_graph(md_files, outbound, glossary_refs)
        rendered_graph = json.dumps(graph, ensure_ascii=False, indent=2) + "\n"
        graph_path.write_text(rendered_graph, encoding="utf-8")

    if args.check_graph and not graph_errors:
        if not graph_path.exists():
            all_errors.append(
                "[STALE GRAPH] docs-graph.json is missing. "
                "FIX: run `python scripts/verify_handbook.py --write-graph` and commit docs-graph.json."
            )
        elif graph_path.read_text(encoding="utf-8") != rendered_graph:
            all_errors.append(
                "[STALE GRAPH] docs-graph.json is out of date with current markdown/frontmatter. "
                "FIX: run `python scripts/verify_handbook.py --write-graph` and commit the updated file."
            )

    all_errors.extend(link_errors)
    all_errors.extend(check_cold_open_and_style(md_files))
    all_errors.extend(check_spoken_scripts(md_files, graph["nodes"]))  # type: ignore[arg-type]
    all_errors.extend(graph_errors)
    all_errors.extend(check_labs())

    if args.garden:
        print_garden_report(graph, glossary_concepts)

    if all_errors:
        print("\n=== VERIFICATION FAILED ===")
        for err in all_errors:
            print(" -", err)
        return 1

    print("\n=== ALL CHECKS PASSED (0 errors) ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
