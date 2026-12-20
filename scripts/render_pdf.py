#!/usr/bin/env python3
"""Render a slide PDF to page PNGs and print a compact per-page outline.

Usage:
    python render_pdf.py <input.pdf> <output_dir> [--dpi 144] [--text]

Writes page-001.png, ..., manifest.json, and outline.txt inside <output_dir>.
stdout is one summary line plus one compact outline line per page in the form
"pN: <first ~200 collapsed characters>" or "pN: [no text layer]".
With --text, raw text layers are also written to text/page-001.txt, ... for
searching. Extracted text is only an index; images are the source of truth.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import NoReturn

try:
    import pymupdf as fitz  # PyMuPDF >= 1.24
except ImportError:  # pragma: no cover - depends on installed version
    try:
        import fitz  # type: ignore[no-redef]
    except ImportError:
        fitz = None  # type: ignore[assignment]

DEFAULT_DPI = 144
OUTLINE_CHARS = 200


def fail(message: str, code: int = 2) -> NoReturn:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render a slide PDF to page images with a compact outline."
    )
    parser.add_argument("pdf", help="input PDF file")
    parser.add_argument("output_dir", help="directory for page images and manifest.json")
    parser.add_argument(
        "--dpi",
        type=int,
        default=DEFAULT_DPI,
        help=f"render resolution in DPI (default: {DEFAULT_DPI})",
    )
    parser.add_argument(
        "--text",
        action="store_true",
        help="also dump raw text layers to text/page-XXX.txt",
    )
    args = parser.parse_args(argv)
    if args.dpi < 72 or args.dpi > 600:
        parser.error("--dpi must be between 72 and 600")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if fitz is None:
        fail("PyMuPDF is not installed. Install it with: pip install pymupdf")

    pdf_path = Path(args.pdf).expanduser()
    if not pdf_path.is_file():
        fail(f"PDF not found: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        fail(f"not a PDF file: {pdf_path}")

    try:
        doc = fitz.open(str(pdf_path))
    except Exception as exc:  # noqa: BLE001 - surface PyMuPDF errors verbatim
        fail(f"cannot open PDF: {exc}")

    with doc:
        if getattr(doc, "needs_pass", False):
            fail("PDF is password-protected; remove the password before rendering.")
        page_count = doc.page_count
        if page_count == 0:
            fail("PDF has no pages.")

        out_dir = Path(args.output_dir).expanduser()
        out_dir.mkdir(parents=True, exist_ok=True)
        text_dir = out_dir / "text"
        if args.text:
            text_dir.mkdir(parents=True, exist_ok=True)

        width = max(3, len(str(page_count)))
        pages = []
        outline_lines = []
        for index in range(page_count):
            page = doc.load_page(index)
            number = index + 1
            name = f"page-{number:0{width}d}.png"
            image_path = out_dir / name
            try:
                pix = page.get_pixmap(dpi=args.dpi, alpha=False)
                pix.save(str(image_path))
            except Exception as exc:  # noqa: BLE001
                fail(f"failed to render page {number}: {exc}")

            try:
                raw_text = page.get_text("text") or ""
            except Exception as exc:  # noqa: BLE001
                if args.text:
                    fail(f"failed to extract text from page {number}: {exc}")
                raw_text = ""
                outline = "[text extraction failed]"
            else:
                outline = " ".join(raw_text.split())
                if outline:
                    if len(outline) > OUTLINE_CHARS:
                        outline = outline[:OUTLINE_CHARS].rstrip() + "…"
                else:
                    outline = "[no text layer]"
            outline_lines.append(f"p{number}: {outline}")

            entry = {
                "page": number,
                "image": name,
                "width": pix.width,
                "height": pix.height,
            }
            if args.text:
                text_name = f"page-{number:0{width}d}.txt"
                try:
                    (text_dir / text_name).write_text(raw_text, encoding="utf-8")
                except OSError as exc:
                    fail(f"failed to write text for page {number}: {exc}")
                entry["text"] = f"text/{text_name}"
            pages.append(entry)

    manifest = {
        "input": str(pdf_path.resolve()),
        "page_count": page_count,
        "dpi": args.dpi,
        "outline": "outline.txt",
        "pages": pages,
    }
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (out_dir / "outline.txt").write_text(
        "\n".join(outline_lines) + "\n", encoding="utf-8"
    )

    first = pages[0]["image"]
    last = pages[-1]["image"]
    span = first if page_count == 1 else f"{first} .. {last}"
    print(
        f"rendered {page_count} pages at {args.dpi} dpi -> {out_dir} "
        f"({span}; manifest.json; outline.txt)"
    )
    print("\n".join(outline_lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
