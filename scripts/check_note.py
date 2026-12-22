#!/usr/bin/env python3
"""Check a math class note for deterministic Markdown/LaTeX format errors.

Usage:
    python check_note.py <note.md> [<note.md> ...]

This is a structural and formatting linter only. It cannot verify mathematical
correctness or whether every source item was covered; do those checks against
the original images/pages by hand.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

Issue = tuple[int, str]  # (line number, message)

CALLOUT_RE = re.compile(r"^\s*>\s*\[!note\](.*)$", re.IGNORECASE)
HEADING_RE = re.compile(r"^(#{1,6})\s+\S")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")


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
        issues.append((fence[2], "代码围栏未闭合"))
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

            in_inline = False
            pos = 0
            while pos < len(text):
                if text[pos] != "$" or is_escaped(text, pos):
                    pos += 1
                    continue
                if pos + 1 < len(text) and text[pos + 1] == "$":
                    if in_inline:
                        issues.append((line_no, "行内 $ 尚未闭合就遇到 $$"))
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
                issues.append((line_no, "行内 $ 未在本行闭合"))
                in_inline = False

        if in_display:
            issues.append((display_start, "$$ 公式块未闭合"))


def check_tables(
    lines: list[str], code: list[bool], issues: list[Issue]
) -> None:
    n = len(lines)
    i = 0
    while i + 1 < n:
        if (
            code[i]
            or code[i + 1]
            or "|" not in lines[i]
            or not is_separator_row(lines[i + 1])
        ):
            i += 1
            continue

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
            for segment in math_segments(lines[row_index]):
                for pos, char in enumerate(segment):
                    if char == "|" and not is_escaped(segment, pos):
                        issues.append(
                            (
                                line_no,
                                "表格的数学公式中出现裸 '|'；改用 \\lvert...\\rvert 或 \\mid",
                            )
                        )
                        break
        i = j


def next_nonblank(lines: list[str], code: list[bool], index: int) -> int:
    """Return the first non-blank, non-code line index at or after index."""
    n = len(lines)
    while index < n and not code[index] and not lines[index].strip():
        index += 1
    return index


def check_callouts(
    lines: list[str], code: list[bool], issues: list[Issue]
) -> None:
    n = len(lines)
    i = 0
    while i < n:
        if code[i]:
            i += 1
            continue
        if not CALLOUT_RE.match(lines[i]):
            i += 1
            continue

        start = i
        j = i + 1
        while j < n and not code[j] and lines[j].lstrip().startswith(">"):
            if CALLOUT_RE.match(lines[j]):
                issues.append((j + 1, "相邻 callout 之间缺少空行"))
                break
            j += 1
        i = j

        k = next_nonblank(lines, code, j)
        if k >= n:
            issues.append((start + 1, "callout 后缺少正文内容"))
            continue
        if code[k] or CALLOUT_RE.match(lines[k]):
            issues.append(
                (start + 1, "callout 后直接跟代码块或另一个 callout，缺少正文内容")
            )
            continue


def check_headings(
    lines: list[str], code: list[bool], issues: list[Issue]
) -> None:
    h1_lines: list[int] = []
    for index, line in enumerate(lines):
        if code[index]:
            continue
        match = HEADING_RE.match(line)
        if match and len(match.group(1)) == 1:
            h1_lines.append(index + 1)

    if not h1_lines:
        issues.append((1, "缺少 H1 标题（例如 '# 紧致性与 Lebesgue 数笔记'）"))
    elif len(h1_lines) > 1:
        joined = ", ".join(str(number) for number in h1_lines)
        issues.append((h1_lines[1], f"存在多个 H1 标题（行 {joined}）"))


def lint_file(path: Path) -> tuple[list[Issue], int]:
    issues: list[Issue] = []
    try:
        raw = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return [(0, f"文件不存在: {path}")], 0
    except UnicodeDecodeError:
        return [(0, "文件不是合法的 UTF-8 文本")], 0
    except OSError as exc:
        return [(0, f"无法读取文件: {exc}")], 0

    if not raw.strip():
        return [(1, "文件为空")], 0

    lines = raw.splitlines()
    code = find_code_lines(lines, issues)
    check_math(lines, code, issues)
    check_tables(lines, code, issues)
    check_callouts(lines, code, issues)
    check_headings(lines, code, issues)

    unresolved = 0
    for index, line in enumerate(lines):
        if not code[index]:
            unresolved += line.count("[?]") + line.count("原文不清")
    return issues, unresolved


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Lint math class notes for deterministic Markdown/LaTeX format errors."
    )
    parser.add_argument("notes", nargs="+", help="Markdown note file(s) to check")
    args = parser.parse_args(argv)

    failed = False
    for raw_path in args.notes:
        path = Path(raw_path).expanduser()
        issues, unresolved = lint_file(path)

        for line_no, message in sorted(issues, key=lambda item: item[0]):
            location = f"{path}:{line_no}" if line_no else str(path)
            print(f"ERROR {location}: {message}")

        print(
            f"{path}: {len(issues)} error(s), "
            f"{unresolved} unresolved marker(s)"
        )
        if issues:
            failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
