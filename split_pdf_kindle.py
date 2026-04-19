#!/usr/bin/env python3
"""Split a large PDF into smaller chunks suitable for Kindle."""

import argparse
import sys
from pathlib import Path


def split_pdf(input_path: str, output_dir: str, pages_per_chunk: int = 50) -> list[str]:
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError:
        print("Install pypdf first:  pip install pypdf")
        sys.exit(1)

    src = Path(input_path)
    if not src.exists():
        print(f"File not found: {input_path}")
        sys.exit(1)

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    reader = PdfReader(str(src))
    total = len(reader.pages)
    chunks = (total + pages_per_chunk - 1) // pages_per_chunk
    pad = len(str(chunks))

    print(f"PDF has {total} pages → splitting into {chunks} part(s) of up to {pages_per_chunk} pages each")

    output_files = []
    for i in range(chunks):
        start = i * pages_per_chunk
        end = min(start + pages_per_chunk, total)

        writer = PdfWriter()
        for page_num in range(start, end):
            writer.add_page(reader.pages[page_num])

        part_name = f"{src.stem}_part{str(i + 1).zfill(pad)}.pdf"
        part_path = out / part_name
        with open(part_path, "wb") as f:
            writer.write(f)

        size_mb = part_path.stat().st_size / (1024 * 1024)
        print(f"  {part_name}  (pages {start + 1}–{end}, {size_mb:.1f} MB)")

        if size_mb > 50:
            print(f"  WARNING: {part_name} exceeds 50 MB — too large for Kindle email delivery")

        output_files.append(str(part_path))

    return output_files


def main():
    parser = argparse.ArgumentParser(
        description="Split a large PDF into Kindle-friendly chunks",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("input", help="Path to the source PDF")
    parser.add_argument(
        "-o", "--output-dir",
        default="kindle_parts",
        help="Directory to write the output parts",
    )
    parser.add_argument(
        "-p", "--pages",
        type=int,
        default=50,
        help="Number of pages per chunk",
    )
    args = parser.parse_args()

    split_pdf(args.input, args.output_dir, args.pages)
    print("Done.")


if __name__ == "__main__":
    main()
