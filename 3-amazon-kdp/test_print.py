# /// script
# dependencies = ["pillow"]
# ///
import tempfile, pathlib
from PIL import Image, ImageDraw
import coloring

d = pathlib.Path(tempfile.mkdtemp())
Image.new("RGB", (2100, 2100), "white").save(d / "a.png")
story = {"title": "Pip and the Moon", "scenes": [{"narration": "Pip chased the moon across the field, giggling."}] * 11}
pages = coloring.build_pages(story, [d / "a.png"] * 11, "Pip Studio")
assert len(pages) == 24 and all(p.size == (2550, 3300) for p in pages)  # KDP minimum, 8.5x11 @300dpi
assert pages[3].getbbox() is None or pages[3].convert("L").getextrema() == (255, 255)  # backs stay blank

print("ok")
