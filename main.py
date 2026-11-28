#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261127 bounty.

Copies the pre-rendered entry.png from the repository root to
$MAKEFUN_OUTPUT_DIR/entry.png. Standard library only.
"""
import os
import shutil
from pathlib import Path


def main():
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR")
    src_dir = Path(bot_dir) if bot_dir else Path(__file__).resolve().parent
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src_dir / "entry.png", os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
