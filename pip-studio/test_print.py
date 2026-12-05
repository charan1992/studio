# /// script
# dependencies = ["pillow"]
# ///
import tempfile, pathlib
from PIL import Image, ImageDraw
import coloring, stickers

d = pathlib.Path(tempfile.mkdtemp())
Image.new("RGB", (2100, 2100), "white").save(d / "a.png")
story = {"title": "Pip and the Moon", "scenes": [{"narration": "Pip chased the moon across the field, giggling."}] * 11}
pages = coloring.build_pages(story, [d / "a.png"] * 11, "Pip Studio")
assert len(pages) == 24 and all(p.size == (2550, 3300) for p in pages)  # KDP minimum, 8.5x11 @300dpi
assert pages[3].getbbox() is None or pages[3].convert("L").getextrema() == (255, 255)  # backs stay blank

art = Image.new("RGBA", (400, 400), (0, 0, 0, 0))
ImageDraw.Draw(art).ellipse((100, 100, 300, 300), fill=(255, 120, 20, 255))
art.save(d / "s.png")
cut = stickers.die_cut(d / "s.png")
assert cut.width > 200 + stickers.BORDER  # border added around the art
assert cut.getpixel((cut.width // 2, 5))[:3] == (255, 255, 255)  # white ring above the art
assert cut.getpixel((0, 0))[3] == 0  # corners stay transparent: a round die-cut, not a square
print("ok")
