"""Create a labeled review sheet of exported textures; source PNGs stay intact.

Optional dependency: Pillow. This helper is for visual inspection, not packing.
"""

import argparse
import math
from pathlib import Path
from PIL import Image, ImageDraw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    files = sorted(args.directory.glob("*.mip0.png"), key=lambda p: int(p.name.split(".")[-3]))
    if not files:
        parser.error("No exported mip0 textures found")
    cell_width, cell_height, columns = 150, 175, 8
    sheet = Image.new("RGB", (columns * cell_width, math.ceil(len(files) / columns) * cell_height), "#303438")
    draw = ImageDraw.Draw(sheet)
    for index, file in enumerate(files):
        x, y = (index % columns) * cell_width, (index // columns) * cell_height
        with Image.open(file) as original:
            size = original.size
            thumb = original.convert("RGBA")
            thumb.thumbnail((140, 140))
            sheet.paste(thumb, (x + (cell_width - thumb.width) // 2, y + 4), thumb)
        draw.text((x + 5, y + 147), file.name.split(".")[1] + f" / {size[0]}x{size[1]}", fill="white")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.output)
    print(args.output)


if __name__ == "__main__":
    main()
