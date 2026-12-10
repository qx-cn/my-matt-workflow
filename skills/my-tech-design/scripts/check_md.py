#!/usr/bin/env python3
"""Minimal deterministic checks for Markdown design/release/test-report drafts.

Checks only objective defects (placeholders, source line-number leaks, em-dashes,
heading skips) and extreme structural warnings (oversized list items, text walls,
raw arrow chains). Intentionally avoids brittle Chinese grammar/negation regexes.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

OPEN_FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})(?:\s+(.*))?$")
LIST_ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+(.*)$")
THEMATIC_BREAK_RE = re.compile(r"^ {0,3}(?:-\s*-+\s*-*|_\s*_+\s*_*|\*\s*\*+\s*\**)\s*$")
INLINE_CODE_RE = re.compile(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)")
SCHEME_URL_RE = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*://\S+")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->")

PLACEHOLDER_RE = re.compile(r"\[待补充|TODO[:：]|{{\s*[^{}]+\s*}}")
# Match file:line leaks while avoiding version suffixes (:1.2) and ccTLD hostnames (api.example.cc:8080).
SOURCE_LINE_RE = re.compile(
    r"(?<![A-Za-z0-9_.-])(?:"
    r"[\w./-]+\.(?:go|py|ts|tsx|js|jsx|java|sql|proto|cpp|hpp|h)"
    r"|[\w./-]+/[\w./-]+\.(?:cc|rs)"
    r"|[A-Za-z0-9_-]+\.(?:cc|rs)"
    r"):\d+(?![.\d])"
)
DASH_RE = re.compile(r"—+")
ARROW_RE = re.compile(r"(?<!-)→|(?<!-)->")

MAX_LIST_ITEM_UNITS = 240
MAX_PARAGRAPH_UNITS = 300


def visual_char_units(text: str) -> float:
    units = 0.0
    for ch in text:
        units += 1.0 if ord(ch) > 127 else 0.58
    return units


def strip_inline_code(text: str) -> str:
    return INLINE_CODE_RE.sub(" ", text)


def snippet(text: str, limit: int = 36) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    return clean[:limit] + ("..." if len(clean) > limit else "")


def check_markdown(md_path: Path) -> tuple[list[str], list[str], dict[str, int]]:
    errors: list[str] = []
    warnings: list[str] = []
    try:
        lines = md_path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        return [f"无法按 UTF-8 读取文件：{exc}"], [], {"lines": 0, "headings": 0, "errors": 1, "warnings": 0}

    in_fence = False
    fence_char = ""
    fence_len = 0
    prev_heading_level: int | None = None
    heading_count = 0

    para_lines: list[tuple[int, str]] = []

    def flush_paragraph() -> None:
        nonlocal para_lines
        if not para_lines:
            return
        start_line = para_lines[0][0]
        joined = " ".join(text.strip() for _, text in para_lines)
        units = round(visual_char_units(joined))
        if units > MAX_PARAGRAPH_UNITS:
            warnings.append(
                f"L{start_line}: 段落形成文字墙（视觉字宽 {units} > {MAX_PARAGRAPH_UNITS}），建议按逻辑层次拆成两段或子列表：「{snippet(joined)}」"
            )
        para_lines = []

    for lineno, raw_line in enumerate(lines, 1):
        if in_fence:
            close_re = re.compile(rf"^ {{0,3}}{re.escape(fence_char)}{{{fence_len},}}\s*$")
            if close_re.match(raw_line):
                in_fence = False
                fence_char = ""
                fence_len = 0
            continue

        open_match = OPEN_FENCE_RE.match(raw_line)
        if open_match:
            marker, info = open_match.group(1), open_match.group(2)
            # CommonMark: backtick fence info string cannot contain backticks
            if not (marker[0] == "`" and "`" in info):
                flush_paragraph()
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                continue

        stripped = raw_line.strip()
        if not stripped or THEMATIC_BREAK_RE.match(raw_line):
            flush_paragraph()
            continue

        # Skip 4-space indented code blocks when not continuing a paragraph
        if not para_lines and (raw_line.startswith("    ") or raw_line.startswith("\t")):
            continue

        no_code = strip_inline_code(raw_line)
        no_url = SCHEME_URL_RE.sub(" ", raw_line)
        no_comment = HTML_COMMENT_RE.sub(" ", no_code)

        for match in PLACEHOLDER_RE.finditer(no_code):
            tok = match.group(0)
            errors.append(f"L{lineno}: 存在未清理的占位符：{tok!r}")

        src_match = SOURCE_LINE_RE.search(no_url)
        if src_match:
            errors.append(
                f"L{lineno}: 正文泄露了源码行号「{src_match.group(0)}」，技术文档应省略具体行号"
            )

        if DASH_RE.search(no_comment):
            errors.append(
                f"L{lineno}: 正文含破折号，请改用逗号、冒号、句号或括号：「{snippet(raw_line)}」"
            )

        if len(ARROW_RE.findall(no_comment)) >= 2:
            warnings.append(
                f"L{lineno}: 单行内连续使用多组箭头符号，建议改写为完整短句或分点：「{snippet(raw_line)}」"
            )

        h_match = HEADING_RE.match(raw_line)
        if h_match:
            flush_paragraph()
            level = len(h_match.group(1))
            heading_count += 1
            if prev_heading_level is not None and level > prev_heading_level + 1:
                errors.append(
                    f"L{lineno}: 标题层级跳级（从 h{prev_heading_level} 直接跳到 h{level}）：「{snippet(h_match.group(2) or '')}」"
                )
            prev_heading_level = level
            continue

        li_match = LIST_ITEM_RE.match(raw_line)
        if li_match:
            flush_paragraph()
            li_units = round(visual_char_units(li_match.group(1).strip()))
            if li_units > MAX_LIST_ITEM_UNITS:
                warnings.append(
                    f"L{lineno}: 单条列表项过长（视觉字宽 {li_units} > {MAX_LIST_ITEM_UNITS}），建议拆为短引导句加子列表或独立小表：「{snippet(li_match.group(1))}」"
                )
            continue

        if stripped.startswith("|") or stripped.startswith(">"):
            flush_paragraph()
            continue

        para_lines.append((lineno, stripped))

    flush_paragraph()
    stats = {
        "lines": len(lines),
        "headings": heading_count,
        "errors": len(errors),
        "warnings": len(warnings),
    }
    return errors, warnings, stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Markdown engineering draft for objective defects.")
    parser.add_argument("markdown", type=Path, help="Path to Markdown file")
    args = parser.parse_args()

    errors, warnings, stats = check_markdown(args.markdown)
    for warn in warnings:
        print(f"WARN {warn}")
    for err in errors:
        print(f"ERROR {err}")
    print(
        f"CHECK errors={len(errors)} warnings={len(warnings)} "
        f"lines={stats['lines']} headings={stats['headings']}"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
