# /// script
# dependencies = ["pillow"]
# ///
import tempfile, pathlib
from PIL import Image
import book

d = pathlib.Path(tempfile.mkdtemp())
art = []
for i in range(11):
    Image.new("RGB", (book.W, book.H), "orange").save(d / f"{i}.png"); art.append(d / f"{i}.png")
story = {"title": "Pip and the Very Big Moon", "scenes": [{"narration": "Pip looked up. The moon looked back, round and bright like a friend." * 1, "mood": "night"}] * 11}
pages = book.build_pages(story, art, "Pip Studio")
assert len(pages) == 26 and len(pages) % 2 == 0, len(pages)  # >= 24 (KDP min), even
assert all(p.size == (book.W, book.H) for p in pages)
pages[2].save(d / "p.png"); print("ok", len(pages), d / "p.png")
