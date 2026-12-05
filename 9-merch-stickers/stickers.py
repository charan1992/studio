# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Pip die-cut sticker art: transparent PNGs with a white cut border, 300 dpi.

  uv run stickers.py            # -> out/pip-01.png ... (12 poses: 4 actions x 3 angles)
Upload to print-on-demand sticker shops (Redbubble, Etsy printers). Amazon KDP and Merch on Demand don't print stickers.
"""
import pathlib, sys

from PIL import Image, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "3-amazon-kdp"))  # business folders aren't packages; reuse the book's Blender still renderer
from book import render_stills  # noqa: E402

BORDER = 45  # px at 300 dpi, about 4 mm of white around the art: the die-cut line


def die_cut(src):
    art = Image.open(src).convert("RGBA")
    art = art.crop(art.getchannel("A").getbbox())
    pad = BORDER * 2
    canvas = Image.new("RGBA", (art.width + 2 * pad, art.height + 2 * pad), (0, 0, 0, 0))
    canvas.alpha_composite(art, (pad, pad))
    # blur-then-threshold grows the silhouette by ~BORDER (a fast dilation), small blur smooths the cut line
    grown = canvas.getchannel("A").filter(ImageFilter.GaussianBlur(BORDER / 2)).point(lambda v: 255 if v > 6 else 0)
    white = Image.new("RGBA", canvas.size, (255, 255, 255, 255))
    white.putalpha(grown.filter(ImageFilter.GaussianBlur(2)))
    white.alpha_composite(canvas)
    return white.crop(white.getchannel("A").getbbox())


def main():
    poses = [{"narration": "", "mood": "day", "action": act} for act in ("idle", "jump", "walk", "spin") for _ in range(3)]
    out = HERE / "out"
    for i, src in enumerate(render_stills(poses, out / "render", "sticker"), 1):
        die_cut(src).save(out / f"pip-{i:02d}.png", dpi=(300, 300))
    print(f"done: {out} ({len(poses)} stickers)")


if __name__ == "__main__":
    main()
