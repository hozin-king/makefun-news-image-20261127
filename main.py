#!/usr/bin/env python3
"""Entry program for the 27 November 2026 world-news broadsheet.

Copies the front page (entry.png, built by build_news.py from
stories.json) to the grader's output directory as entry.png.
Standard library only; no network; deterministic: the same bytes
every run.
"""
import os
import shutil


HERE = os.path.dirname(os.path.abspath(__file__))
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    with open(src, "rb") as fh:
        head = fh.read(len(PNG_MAGIC))
    if head != PNG_MAGIC:
        raise SystemExit("entry.png is not a PNG file")
    if os.path.getsize(src) > MAX_BYTES:
        raise SystemExit("entry.png is over the 1 MiB gate limit")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes)")


if __name__ == "__main__":
    main()
