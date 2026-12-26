#!/usr/bin/env python3
"""
Mechanical CI gate for agent-harness-interview-guide.

Checks:
1. All internal Markdown links resolve to existing files (and optional anchors / <a id="...">).
2. Zero chat-context leakage phrases (ensuring cold-open standalone readability).
3. Zero forbidden cliche buzzwords in content markdown files.
4. All <!-- spoken-script:start --> ... <!-- spoken-script:end --> blocks satisfy:
   - Estimated speaking duration in [25.0s, 60.0s] at 245 effective chars/min
   - Max single sentence length <= 40 chars (target <= 35)
5. All executable labs (05-labs/**/run_lab.py) execute cleanly with exit code 0.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Governance/meta files exempt from rule-example false positives
RULE_DOC_EXEMPT = {"AGENTS.md"}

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
    files: list[Path] = []
    for p in ROOT.rglob("*.md"):
        if ".git" in p.parts:
            continue
        files.append(p)
    return sorted(files)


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


def strip_code(text: str) -> str:
    no_fences = re.sub(r"```.*?```", "", text, flags=re.S)
    no_inline = re.sub(r"`[^`\n]+`", "", no_fences)
    return no_inline


def check_links(md_files: list[Path]) -> list[str]:
    errors: list[str] = []
    anchor_cache: dict[Path, set[str]] = {}
    link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")

    for md in md_files:
        text = strip_code(md.read_text(encoding="utf-8"))
        for match in link_re.finditer(text):
            raw_target = match.group(1).strip()
            if (
                raw_target.startswith("http://")
                or raw_target.startswith("https://")
                or raw_target.startswith("mailto:")
            ):
                continue
            target_part, _, anchor_part = raw_target.partition("#")
            if not target_part:
                target_path = md
            else:
                target_path = (md.parent / target_part).resolve()
            if not target_path.exists():
                rel = md.relative_to(ROOT)
                errors.append(f"[BROKEN LINK] {rel}: target '{raw_target}' does not exist")
                continue
            if anchor_part and target_path.suffix == ".md":
                if target_path not in anchor_cache:
                    anchor_cache[target_path] = extract_anchors(target_path)
                if anchor_part.lower() not in anchor_cache[target_path]:
                    rel = md.relative_to(ROOT)
                    errors.append(
                        f"[BROKEN ANCHOR] {rel}: anchor '#{anchor_part}' not found in {target_path.relative_to(ROOT)}"
                    )
    return errors


def check_cold_open_and_style(md_files: list[Path]) -> list[str]:
    errors: list[str] = []
    for md in md_files:
        rel_str = str(md.relative_to(ROOT)).replace("\\", "/")
        if rel_str in RULE_DOC_EXEMPT:
            continue
        raw = md.read_text(encoding="utf-8")
        body = strip_code(raw)
        for phrase in CHAT_LEAKAGE_PATTERNS:
            if phrase in body:
                errors.append(f"[CHAT LEAKAGE] {rel_str}: found forbidden context phrase '{phrase}'")
        for cliche in FORBIDDEN_CLICHES:
            if cliche in body:
                errors.append(f"[CLICHE] {rel_str}: found forbidden cliche '{cliche}'")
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
        content = strip_code(md.read_text(encoding="utf-8"))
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
                    f"[SPOKEN TOO LONG] {rel_str} block #{idx}: est {est_sec:.1f}s > 60.0s (CN={cn}, EN={en})"
                )
            if est_sec < 25.0:
                errors.append(
                    f"[SPOKEN TOO SHORT] {rel_str} block #{idx}: est {est_sec:.1f}s < 25.0s (CN={cn}, EN={en})"
                )
            sents = [s.strip() for s in re.split(r"[。！？\n]+", cleaned) if s.strip()]
            for s in sents:
                if len(s) > 40:
                    errors.append(
                        f"[SENTENCE TOO LONG] {rel_str} block #{idx}: len={len(s)} > 40 -> '{s}'"
                    )
            print(f"[SPOKEN OK] {rel_str} #{idx}: CN={cn}, EN={en}, est={est_sec:.1f}s")
    if checked == 0:
        errors.append("[NO SPOKEN SCRIPTS] Expected at least one <!-- spoken-script:start --> block.")
    return errors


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
            errors.append(f"[LAB FAILED] {rel_str}: exit={res.returncode}\n{res.stderr}")
        else:
            print(f"[LAB OK] {rel_str} exited 0")
    return errors


def main() -> int:
    md_files = iter_markdown_files()
    print(f"Scanning {len(md_files)} markdown files in {ROOT} ...")
    all_errors: list[str] = []
    all_errors.extend(check_links(md_files))
    all_errors.extend(check_cold_open_and_style(md_files))
    all_errors.extend(check_spoken_scripts(md_files))
    all_errors.extend(check_labs())

    if all_errors:
        print("\n=== VERIFICATION FAILED ===")
        for err in all_errors:
            print(" -", err)
        return 1

    print("\n=== ALL CHECKS PASSED (0 errors) ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
