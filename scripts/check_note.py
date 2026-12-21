#!/usr/bin/env python3
"""Check a math class note for the v2 Markdown/LaTeX format contract.

Usage:
    python check_note.py <note.md> [<note.md> ...] [--strict]

This is a structural and formatting linter only. It cannot verify mathematical
correctness or whether every source item was covered; do those checks against
the original images/pages by hand.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

Issue = tuple[str, int, str]  # (level, line number, message)

CALLOUT_RE = re.compile(r"^\s*>\s*\[!note\](.*)$", re.IGNORECASE)
CALLOUT_TITLE_RE = re.compile(
    r"^\s*(Definition|Theorem|Lemma|Proposition|Corollary|Remark)\b"
)
CHINESE_RE = re.compile(r"^\s*(?:\*\*中文\*\*|中文)\s*[：:]")
NOTE_LABEL_RE = re.compile(r"^\s*要点\s*[：:]\s*(.*)$")
LEGACY_NOTE_LABEL_RE = re.compile(r"^\s*即\s*[：:]")
TOP_BULLET_RE = re.compile(r"^-\s+\S")
NESTED_BULLET_RE = re.compile(r"^\s+[-*+]\s+")
HEADING_RE = re.compile(r"^(#{1,6})\s+\S")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
LEGACY_MATH_RE = re.compile(r"(?<!\\)\\[\(\)\[\]]")
BLOCK_LABEL_RE = re.compile(
    r"^\*\*(?:证明|补充例题|反例|评注|注|说明|答案|练习|习题|例\s*\d+|例[（(])"
)
TRAILING_SUMMARY_RE = re.compile(
    r"要点汇总|易错点汇总|重点总结|知识点总结|全文小结|总结与易错点|易错点总结"
)
FILLER_PATTERNS = [
    re.compile(r"^\s*好的[，,。!！\s]"),
    re.compile(r"^\s*好[，,]\s*"),
    re.compile(r"^\s*下面(?:我)?(?:来)?(?:为|给)你"),
    re.compile(r"^\s*以下是(?:我)?(?:为|给)你"),
    re.compile(r"^\s*根据你提供的(?:图片|照片|课件)"),
    re.compile(r"希望(?:这|以上|对你).{0,12}(?:帮助|有用)"),
    re.compile(r"^\s*(?:Sure|Here (?:is|are)|I hope this helps|Let me know)\b", re.I),
]


def is_escaped(text: str, index: int) -> bool:
    """Return True when text[index] is preceded by an odd number of backslashes."""
    backslashes = 0
    cursor = index - 1
    while cursor >= 0 and text[cursor] == "\\":
        backslashes += 1
        cursor -= 1
    return backslashes % 2 == 1


def strip_inline_code(line: str) -> str:
    """Blank out inline code spans while preserving character positions."""
    out: list[str] = []
    i = 0
    n = len(line)
    while i < n:
        if line[i] != "`":
            out.append(line[i])
            i += 1
            continue
        run_end = i
        while run_end < n and line[run_end] == "`":
            run_end += 1
        ticks = line[i:run_end]
        closing = line.find(ticks, run_end)
        if closing == -1:
            out.append(" " * (n - i))
            break
        out.append(" " * (closing + len(ticks) - i))
        i = closing + len(ticks)
    return "".join(out)


def split_table_row(line: str) -> list[str]:
    """Split a Markdown table row on unescaped pipes, dropping outer pipes."""
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and text and not is_escaped(text, len(text) - 1):
        text = text[:-1]

    cells: list[str] = []
    current: list[str] = []
    i = 0
    while i < len(text):
        if text[i] == "\\" and i + 1 < len(text):
            current.append(text[i : i + 2])
            i += 2
            continue
        if text[i] == "|":
            cells.append("".join(current))
            current = []
            i += 1
            continue
        current.append(text[i])
        i += 1
    cells.append("".join(current))
    return cells


def is_separator_row(line: str) -> bool:
    text = line.strip()
    return (
        bool(text)
        and "|" in text
        and "-" in text
        and re.fullmatch(r"[\s|:\-]+", text) is not None
    )


def math_segments(line: str) -> list[str]:
    """Return inline/on-line math contents from one non-code line."""
    text = strip_inline_code(line)
    segments: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        if text[i] != "$" or is_escaped(text, i):
            i += 1
            continue
        if i + 1 < n and text[i + 1] == "$":
            j = i + 2
            while j < n - 1:
                if (
                    text[j] == "$"
                    and text[j + 1] == "$"
                    and not is_escaped(text, j)
                ):
                    break
                j += 1
            if j >= n - 1:
                break
            segments.append(text[i + 2 : j])
            i = j + 2
        else:
            j = i + 1
            while j < n:
                if text[j] == "$" and not is_escaped(text, j):
                    break
                j += 1
            if j >= n:
                break
            segments.append(text[i + 1 : j])
            i = j + 1
    return segments


def find_code_lines(lines: list[str], issues: list[Issue]) -> list[bool]:
    code = [False] * len(lines)
    fence: tuple[str, int, int] | None = None  # (fence char, length, start line)
    for index, line in enumerate(lines):
        match = FENCE_RE.match(line)
        if fence is None:
            if match:
                seq = match.group(1)
                fence = (seq[0], len(seq), index + 1)
                code[index] = True
            continue
        code[index] = True
        if (
            match
            and match.group(1)[0] == fence[0]
            and len(match.group(1)) >= fence[1]
            and not match.group(2).strip()
        ):
            fence = None
    if fence is not None:
        issues.append(("ERROR", fence[2], "代码围栏未闭合"))
    return code


def check_math(
    lines: list[str], code: list[bool], issues: list[Issue]
) -> None:
    n = len(lines)
    i = 0
    while i < n:
        if code[i]:
            i += 1
            continue
        segment: list[tuple[int, str]] = []
        while i < n and not code[i]:
            segment.append((i + 1, lines[i]))
            i += 1

        in_display = False
        display_start = 0
        for line_no, raw in segment:
            text = strip_inline_code(raw)
            if LEGACY_MATH_RE.search(text):
                issues.append(
                    (
                        "ERROR",
                        line_no,
                        "出现 LaTeX 旧定界符 \\( \\) 或 \\[ \\]；改用 $...$ / $$...$$",
                    )
                )

            in_inline = False
            pos = 0
            while pos < len(text):
                if text[pos] != "$" or is_escaped(text, pos):
                    pos += 1
                    continue
                if pos + 1 < len(text) and text[pos + 1] == "$":
                    if in_inline:
                        issues.append(
                            ("ERROR", line_no, "行内 $ 尚未闭合就遇到 $$")
                        )
                        in_inline = False
                    if in_display:
                        in_display = False
                    else:
                        in_display = True
                        display_start = line_no
                    pos += 2
                    continue
                if not in_display:
                    in_inline = not in_inline
                pos += 1

            if in_inline:
                issues.append(("ERROR", line_no, "行内 $ 未在本行闭合"))
                in_inline = False

        if in_display:
            issues.append(("ERROR", display_start, "$$ 公式块未闭合"))


def check_tables(
    lines: list[str], code: list[bool], issues: list[Issue]
) -> None:
    n = len(lines)
    i = 0
    while i + 1 < n:
        if code[i] or code[i + 1] or "|" not in lines[i] or not is_separator_row(lines[i + 1]):
            i += 1
            continue

        header_cells = split_table_row(lines[i])
        columns = len(header_cells)
        row_indices = [i, i + 1]
        j = i + 2
        while j < n:
            stripped = lines[j].strip()
            if (
                code[j]
                or not stripped
                or "|" not in stripped
                or stripped.startswith((">", "#"))
            ):
                break
            row_indices.append(j)
            j += 1

        for row_index in row_indices:
            line_no = row_index + 1
            cells = split_table_row(lines[row_index])
            if len(cells) != columns:
                issues.append(
                    (
                        "ERROR",
                        line_no,
                        f"表格列数不一致：表头 {columns} 列，本行 {len(cells)} 列",
                    )
                )
            for segment in math_segments(lines[row_index]):
                for pos, char in enumerate(segment):
                    if char == "|" and not is_escaped(segment, pos):
                        issues.append(
                            (
                                "ERROR",
                                line_no,
                                "表格的数学公式中出现裸 '|'；改用 \\lvert...\\rvert 或 \\mid",
                            )
                        )
                        break
        i = j


def check_annotation(
    lines: list[str], code: list[bool], start: int, issues: list[Issue]
) -> None:
    """Validate one 要点 annotation block starting at line index *start*."""
    n = len(lines)
    line_no = start + 1
    match = NOTE_LABEL_RE.match(lines[start])
    if match is None:
        return

    rest = match.group(1).strip()
    if rest:
        nxt = start + 1
        if nxt < n and not code[nxt] and TOP_BULLET_RE.match(lines[nxt]):
            issues.append(
                (
                    "ERROR",
                    nxt + 1,
                    "多条要点时 '要点：' 必须单独成行，下面再列 '- ' 条目",
                )
            )
        return

    nxt = start + 1
    if nxt >= n or code[nxt]:
        issues.append(
            ("ERROR", line_no, "'要点：' 后缺少 '- ' 列表条目；单条请直接写在要点：后")
        )
        return
    if not lines[nxt].strip():
        issues.append(("ERROR", line_no, "'要点：' 后应紧接 '- ' 条目，中间不能留空行"))
        return
    if NESTED_BULLET_RE.match(lines[nxt]):
        issues.append(
            ("ERROR", nxt + 1, "要点列表不能嵌套或缩进；每条应顶格以 '- ' 开头")
        )
        return
    if not TOP_BULLET_RE.match(lines[nxt]):
        issues.append(("ERROR", nxt + 1, "'要点：' 单独成行后应紧接 '- ' 列表条目"))
        return

    count = 0
    shape_error = False
    i = nxt
    while i < n and not code[i]:
        raw = lines[i]
        stripped = raw.strip()
        if not stripped:
            j = i
            while j < n and not code[j] and not lines[j].strip():
                j += 1
            if j < n and not code[j] and (
                TOP_BULLET_RE.match(lines[j]) or NESTED_BULLET_RE.match(lines[j])
            ):
                issues.append(
                    ("ERROR", j + 1, "要点列表条目之间不能空行；删除条目间的空行")
                )
                shape_error = True
            break
        if TOP_BULLET_RE.match(raw):
            count += 1
            i += 1
            continue
        if NESTED_BULLET_RE.match(raw):
            issues.append(
                ("ERROR", i + 1, "要点列表不能嵌套或缩进；每条应顶格以 '- ' 开头")
            )
            shape_error = True
            i += 1
            continue
        if raw[:1].isspace():
            issues.append(
                ("ERROR", i + 1, "要点列表条目请单独成行；不要折行缩进或嵌套")
            )
            shape_error = True
            i += 1
            continue
        if stripped.startswith("-"):
            issues.append(
                ("ERROR", i + 1, "要点列表条目应以 '- ' 开头（短横线后加空格）")
            )
            shape_error = True
            i += 1
            continue
        break

    if count == 1 and not shape_error:
        issues.append(
            ("ERROR", line_no, "只有一条要点时不要用列表；改为单行 '要点：……'")
        )
    elif count == 0 and not shape_error:
        issues.append(("ERROR", line_no, "'要点：' 后缺少 '- ' 列表条目"))


def check_callouts(
    lines: list[str], code: list[bool], issues: list[Issue]
) -> None:
    n = len(lines)
    i = 0
    while i < n:
        if code[i]:
            i += 1
            continue
        match = CALLOUT_RE.match(lines[i])
        if not match:
            i += 1
            continue

        start = i
        title = match.group(1).strip()
        if not CALLOUT_TITLE_RE.match(title):
            issues.append(
                (
                    "WARN",
                    start + 1,
                    "callout 标题未以 Definition/Theorem/Lemma/Proposition/Corollary/Remark 开头",
                )
            )

        j = i + 1
        while j < n and not code[j] and lines[j].lstrip().startswith(">"):
            if CALLOUT_RE.match(lines[j]):
                issues.append(("ERROR", j + 1, "相邻 callout 之间缺少空行"))
                break
            j += 1
        block_end = j

        if block_end < n and not code[block_end] and not lines[block_end].strip():
            k = block_end
            while k < n and not code[k] and not lines[k].strip():
                k += 1
            if (
                k < n
                and not code[k]
                and lines[k].lstrip().startswith(">")
                and not CALLOUT_RE.match(lines[k])
            ):
                issues.append(
                    (
                        "ERROR",
                        k + 1,
                        "callout 内的空行必须写成 '>'，不能留成普通空行",
                    )
                )

        i = block_end

        k = block_end
        while k < n and not code[k] and not lines[k].strip():
            k += 1
        if k >= n:
            issues.append(("ERROR", start + 1, "callout 后缺少中文陈述与批注"))
            continue
        if code[k] or CALLOUT_RE.match(lines[k]):
            issues.append(
                ("ERROR", start + 1, "callout 后直接跟代码块或另一个 callout，缺少中文陈述与批注")
            )
            continue
        if not CHINESE_RE.match(lines[k]):
            issues.append(
                (
                    "ERROR",
                    k + 1,
                    "callout 后第一段应以 '**中文**：' 开头",
                )
            )

        annotation_found = False
        blocks_seen = 0
        t = k
        while t < n:
            if code[t]:
                break
            stripped = lines[t].strip()
            if not stripped:
                t += 1
                continue
            if (
                CALLOUT_RE.match(lines[t])
                or stripped.startswith(">")
                or HEADING_RE.match(lines[t])
                or stripped in {"---", "***", "___"}
                or BLOCK_LABEL_RE.match(stripped)
            ):
                break
            if NOTE_LABEL_RE.match(lines[t]):
                annotation_found = True
                check_annotation(lines, code, t, issues)
                break
            if LEGACY_NOTE_LABEL_RE.match(lines[t]):
                annotation_found = True
                break
            if t == k or (t > 0 and not lines[t - 1].strip()):
                blocks_seen += 1
                if blocks_seen > 10:
                    break
            t += 1

        if not annotation_found:
            issues.append(
                (
                    "WARN",
                    start + 1,
                    "中文陈述后未找到以 '要点：' 开头的随文批注（极短括号批注可忽略）",
                )
            )


def check_headings_and_filler(
    lines: list[str], code: list[bool], issues: list[Issue]
) -> None:
    h1_lines: list[int] = []
    for index, line in enumerate(lines):
        if code[index]:
            continue
        line_no = index + 1
        match = HEADING_RE.match(line)
        if match:
            level = len(match.group(1))
            if level == 1:
                h1_lines.append(line_no)
            elif level >= 4:
                issues.append(("WARN", line_no, "标题超过 ### 级；尽量压平层级"))
        if LEGACY_NOTE_LABEL_RE.match(line):
            issues.append(
                (
                    "ERROR",
                    line_no,
                    "旧批注标签 '即：' 不再使用；改为 '要点：'（多条用 '要点：' 加 '- ' 列表）",
                )
            )
        for pattern in FILLER_PATTERNS:
            if pattern.search(line):
                issues.append(("ERROR", line_no, "出现对话寒暄或过程性废话"))
                break

    if not h1_lines:
        issues.append(("ERROR", 1, "缺少 H1 标题（例如 '# 紧致性与 Lebesgue 数笔记'）"))
    elif len(h1_lines) > 1:
        joined = ", ".join(str(number) for number in h1_lines)
        issues.append(("ERROR", h1_lines[1], f"存在多个 H1 标题（行 {joined}）"))


def check_trailing_summary(
    lines: list[str], code: list[bool], issues: list[Issue]
) -> None:
    last_heading: tuple[int, str] | None = None
    for index, line in enumerate(lines):
        if code[index]:
            continue
        if re.match(r"^#{2,3}\s", line):
            last_heading = (index + 1, line)
    if last_heading and TRAILING_SUMMARY_RE.search(last_heading[1]):
        issues.append(
            (
                "WARN",
                last_heading[0],
                "文末疑似集中汇总要点/易错点；批注应紧贴对应内容",
            )
        )


def lint_file(path: Path) -> tuple[list[Issue], int]:
    issues: list[Issue] = []
    try:
        raw = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return [("ERROR", 0, f"文件不存在: {path}")], 0
    except UnicodeDecodeError:
        return [("ERROR", 0, "文件不是合法的 UTF-8 文本")], 0
    except OSError as exc:
        return [("ERROR", 0, f"无法读取文件: {exc}")], 0

    if not raw.strip():
        return [("ERROR", 1, "文件为空")], 0

    lines = raw.splitlines()
    code = find_code_lines(lines, issues)
    check_math(lines, code, issues)
    check_tables(lines, code, issues)
    check_callouts(lines, code, issues)
    check_headings_and_filler(lines, code, issues)
    check_trailing_summary(lines, code, issues)

    unresolved = 0
    for index, line in enumerate(lines):
        if not code[index]:
            unresolved += line.count("[?]") + line.count("原文不清")
    return issues, unresolved


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Lint math class notes for the v2 Markdown/LaTeX contract."
    )
    parser.add_argument("notes", nargs="+", help="Markdown note file(s) to check")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="treat warnings as failures as well",
    )
    args = parser.parse_args(argv)

    failed = False
    for raw_path in args.notes:
        path = Path(raw_path).expanduser()
        issues, unresolved = lint_file(path)
        errors = [item for item in issues if item[0] == "ERROR"]
        warnings = [item for item in issues if item[0] == "WARN"]

        for level, line_no, message in sorted(
            issues, key=lambda item: (0 if item[0] == "ERROR" else 1, item[1])
        ):
            location = f"{path}:{line_no}" if line_no else str(path)
            print(f"{level} {location}: {message}")

        print(
            f"{path}: {len(errors)} error(s), {len(warnings)} warning(s), "
            f"{unresolved} unresolved marker(s)"
        )
        if errors or (args.strict and warnings):
            failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
