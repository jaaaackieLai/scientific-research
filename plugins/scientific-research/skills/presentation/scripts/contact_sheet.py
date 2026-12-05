"""Assemble the two catalogs from PowerPoint slide renders."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont


def sheet(folder, prefix, name, cols):
    files = sorted((folder / "previews").glob(prefix + "*.png"))
    rows = (len(files) + cols - 1) // cols
    out = Image.new("RGB", (cols * 508 + 20, rows * 335 + 20), "#E1E5EA")
    draw = ImageDraw.Draw(out)
    font = ImageFont.truetype("calibrib.ttf", 26)
    for i, file in enumerate(files):
        x, y = 20 + i % cols * 508, 20 + i // cols * 335
        draw.text((x, y), file.stem, font=font, fill="#15202B")
        with Image.open(file) as image:
            out.paste(image.resize((488, 275), Image.LANCZOS), (x, y + 40))
    out.save(folder / (name + ".png"))


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    sheet(folder, "S", "styles", 2)
    sheet(folder, "L", "layouts", 4)
