#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261127 bounty.

Copies the pre-rendered entry.png from the repository root to
$MAKEFUN_OUTPUT_DIR/entry.png. Standard library only.
"""
import os
import shutil


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile("entry.png", os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
