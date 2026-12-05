# /// script
# dependencies = ["pillow"]
# ///
import tempfile, pathlib
from PIL import Image, ImageDraw
import stickers

d = pathlib.Path(tempfile.mkdtemp())
art = Image.new("RGBA", (400, 400), (0, 0, 0, 0))
ImageDraw.Draw(art).ellipse((100, 100, 300, 300), fill=(255, 120, 20, 255))
art.save(d / "s.png")
cut = stickers.die_cut(d / "s.png")
assert cut.width > 200 + stickers.BORDER  # border added around the art
assert cut.getpixel((cut.width // 2, 5))[:3] == (255, 255, 255)  # white ring above the art
assert cut.getpixel((0, 0))[3] == 0  # corners stay transparent: a round die-cut, not a square
print("ok")
