"""Rebuild the licensed runtime font subsets without modifying UI artwork."""

import argparse
from pathlib import Path

from build_ui_assets import build_fonts


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--font-cache", type=Path, required=True)
    args = parser.parse_args()
    build_fonts(args.font_cache)


if __name__ == "__main__":
    main()
