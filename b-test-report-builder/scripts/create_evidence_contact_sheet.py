#!/usr/bin/env python3
"""Create labeled contact sheets for semantic screenshot review."""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from audit_test_report import read_cases


def font(size=18):
    candidates = [
        Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", required=True, type=Path)
    parser.add_argument("--shots", required=True, type=Path, nargs="+")
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--columns", type=int, default=4)
    parser.add_argument("--per-sheet", type=int, default=20)
    args = parser.parse_args()

    cases = read_cases(args.cases)
    images = [path for directory in args.shots for path in directory.rglob("*")]
    images = [path for path in images if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}]
    by_stem = {}
    for image in images:
        by_stem.setdefault(image.stem, []).append(image)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    tile_width, image_height, label_height = 420, 292, 34
    label_font = font(18)
    missing = []

    for sheet_index in range(math.ceil(len(cases) / args.per_sheet)):
        batch = cases[sheet_index * args.per_sheet : (sheet_index + 1) * args.per_sheet]
        tiles = []
        for case in batch:
            test_id = str(case["test_id"])
            choices = by_stem.get(test_id, [])
            tile = Image.new("RGB", (tile_width, image_height + label_height), "white")
            draw = ImageDraw.Draw(tile)
            draw.text((8, 5), test_id, font=label_font, fill="#1F4E78")
            if not choices:
                missing.append(test_id)
                draw.text((20, image_height // 2), "MISSING", font=font(26), fill="#C00000")
            else:
                with Image.open(choices[0]) as source:
                    image = source.convert("RGB")
                    image.thumbnail((tile_width, image_height))
                    tile.paste(
                        image,
                        ((tile_width - image.width) // 2, label_height + (image_height - image.height) // 2),
                    )
            tiles.append(tile)

        rows = math.ceil(len(tiles) / args.columns)
        gap = 10
        sheet = Image.new(
            "RGB",
            (
                args.columns * tile_width + (args.columns - 1) * gap,
                rows * (image_height + label_height) + (rows - 1) * gap,
            ),
            "#D9E2F3",
        )
        for index, tile in enumerate(tiles):
            row, column = divmod(index, args.columns)
            sheet.paste(
                tile,
                (column * (tile_width + gap), row * (image_height + label_height + gap)),
            )
        output = args.output_dir / f"evidence-review-{sheet_index + 1}.jpg"
        sheet.save(output, quality=88)
        print(output)

    if missing:
        print("Missing screenshots: " + ", ".join(missing), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
