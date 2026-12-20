#!/usr/bin/env python3
"""Split dense or collage slide pages into overlapping tiles at a chosen DPI.

Usage:
    python tile_pdf.py <input.pdf> <output_dir> [--pages 3-4] [--dpi 180]
                       [--grid 2x2] [--overlap 0.12]

Outputs p03_r1c1.png, p03_r1c2.png, ... and tiles.json inside <output_dir>.
stdout is a single summary line; read the tile images themselves in one batch.

Tiles are clipped directly from the page at --dpi so tiny handwriting stays
sharp without repeated crop/zoom turns. Default: 2 rows x 2 cols, 180 dpi, and
0.12 extra bleed on each interior edge (relative to the core tile size), so
interior tiles are about 1.24x the core width/height. Do not lower DPI to save
tokens: if a page is still unclear, rerun just that page with --dpi 200 or 220,
or use --grid 2x3. Embedded PDF images are never extracted here.
"""

from __future__ import annotations

import argparse
import json
import re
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

DEFAULT_DPI = 180
MIN_DPI = 120
MAX_DPI = 400
GRID_RE = re.compile(r"^\s*(\d+)\s*[xX×]\s*(\d+)\s*$")
PAGE_TOKEN_RE = re.compile(r"^(\d+)(?:\s*-\s*(\d+))?$")
TILE_NAME_RE = re.compile(r"^p\d+_r\d+c\d+\.png$")


def fail(message: str, code: int = 2) -> NoReturn:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def parse_grid(value: str) -> tuple[int, int]:
    match = GRID_RE.fullmatch(value)
    if not match:
        raise argparse.ArgumentTypeError("grid must look like 2x2 (rows x cols)")
    rows, cols = int(match.group(1)), int(match.group(2))
    if not (1 <= rows <= 4 and 1 <= cols <= 4):
        raise argparse.ArgumentTypeError("rows and cols must each be between 1 and 4")
    return rows, cols


def parse_overlap(value: str) -> float:
    try:
        overlap = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("overlap must be a number like 0.12") from exc
    if not (0.0 <= overlap < 0.5):
        raise argparse.ArgumentTypeError("overlap must be in [0, 0.5)")
    return overlap


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Split dense or collage PDF pages into overlapping tiles."
    )
    parser.add_argument("pdf", help="input PDF file")
    parser.add_argument("output_dir", help="directory for tiles and tiles.json")
    parser.add_argument(
        "--pages",
        default="all",
        help='pages to tile, e.g. "3-4,7" or "all" (default: all)',
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=DEFAULT_DPI,
        help=f"tile resolution in DPI, {MIN_DPI}-{MAX_DPI} (default: {DEFAULT_DPI})",
    )
    parser.add_argument(
        "--grid",
        type=parse_grid,
        default=(2, 2),
        metavar="RxC",
        help="row x col tile grid, each 1-4 (default: 2x2)",
    )
    parser.add_argument(
        "--overlap",
        type=parse_overlap,
        default=0.12,
        help="bleed on each interior edge as a fraction of core tile size (default: 0.12)",
    )
    args = parser.parse_args(argv)
    if not (MIN_DPI <= args.dpi <= MAX_DPI):
        parser.error(f"--dpi must be between {MIN_DPI} and {MAX_DPI}")
    return args


def parse_pages(spec: str, page_count: int) -> list[int]:
    text = (spec or "all").strip()
    if text.lower() == "all":
        return list(range(1, page_count + 1))

    pages: set[int] = set()
    for raw in text.split(","):
        token = raw.strip()
        match = PAGE_TOKEN_RE.fullmatch(token)
        if not match:
            fail(f"invalid --pages token {raw!r}; use e.g. 3-4,7 or all")
        start = int(match.group(1))
        end = int(match.group(2) or start)
        if start < 1 or end > page_count or start > end:
            fail(f"--pages token {raw!r} is outside 1..{page_count}")
        pages.update(range(start, end + 1))
    if not pages:
        fail("--pages selected no pages")
    return sorted(pages)


def tile_rect(
    page_rect: "fitz.Rect",
    row: int,
    col: int,
    rows: int,
    cols: int,
    overlap: float,
) -> "fitz.Rect":
    width, height = page_rect.width, page_rect.height
    core_w, core_h = width / cols, height / rows
    x0, x1 = col * core_w, (col + 1) * core_w
    y0, y1 = row * core_h, (row + 1) * core_h
    if col > 0:
        x0 -= overlap * core_w
    if col < cols - 1:
        x1 += overlap * core_w
    if row > 0:
        y0 -= overlap * core_h
    if row < rows - 1:
        y1 += overlap * core_h
    return fitz.Rect(
        max(0.0, x0), max(0.0, y0), min(width, x1), min(height, y1)
    )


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
            fail("PDF is password-protected; remove the password before tiling.")
        page_count = doc.page_count
        if page_count == 0:
            fail("PDF has no pages.")

        pages = parse_pages(args.pages, page_count)
        rows, cols = args.grid
        out_dir = Path(args.output_dir).expanduser()
        out_dir.mkdir(parents=True, exist_ok=True)

        # Remove only tile files this script owns, so a re-run with another grid
        # cannot leave stale Pxx_rYcZ.png images beside the fresh ones.
        for old in out_dir.glob("p*_r*c*.png"):
            if old.is_file() and TILE_NAME_RE.fullmatch(old.name):
                try:
                    old.unlink()
                except OSError as exc:
                    fail(f"cannot replace old tile {old.name}: {exc}")

        width = max(2, len(str(page_count)))
        page_entries = []
        total = 0
        first_name = ""
        last_name = ""
        for page_no in pages:
            page = doc.load_page(page_no - 1)
            rect = page.rect
            tiles = []
            for row in range(rows):
                for col in range(cols):
                    clip = tile_rect(rect, row, col, rows, cols, args.overlap)
                    name = f"p{page_no:0{width}d}_r{row + 1}c{col + 1}.png"
                    image_path = out_dir / name
                    try:
                        pix = page.get_pixmap(dpi=args.dpi, clip=clip, alpha=False)
                        pix.save(str(image_path))
                    except Exception as exc:  # noqa: BLE001
                        fail(f"failed to render page {page_no} tile r{row + 1}c{col + 1}: {exc}")
                    tiles.append(
                        {
                            "file": name,
                            "row": row + 1,
                            "col": col + 1,
                            "width": pix.width,
                            "height": pix.height,
                        }
                    )
                    if not first_name:
                        first_name = name
                    last_name = name
                    total += 1
            page_entries.append({"page": page_no, "tiles": tiles})

    manifest = {
        "input": str(pdf_path.resolve()),
        "dpi": args.dpi,
        "grid": {"rows": rows, "cols": cols},
        "overlap": args.overlap,
        "page_count": len(pages),
        "tile_count": total,
        "pages": page_entries,
    }
    (out_dir / "tiles.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    span = first_name if total == 1 else f"{first_name} .. {last_name}"
    print(
        f"tiled {len(pages)} page(s) at {args.dpi} dpi, grid {rows}x{cols}, "
        f"overlap {args.overlap:g} -> {out_dir} "
        f"({total} tiles: {span}; tiles.json)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
