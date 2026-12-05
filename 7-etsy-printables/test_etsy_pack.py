# /// script
# dependencies = ["pillow"]
# ///
import json, pathlib, tempfile
from PIL import Image, ImageDraw
import etsy_pack as e

d = pathlib.Path(tempfile.mkdtemp()); book = d / "book"; book.mkdir()
for i in range(3):
    im = Image.new("1", (2190, 2800), 1); ImageDraw.Draw(im).ellipse((300, 300, 1800, 2300), outline=0, width=20)
    im.save(book / f"page-{i + 1:02d}.png")
(book / "listing.json").write_text(json.dumps({"title": "Dino Pals Coloring Book", "description": "Cute dinos.",
    "keywords": ["cute dinosaur coloring book for toddlers", "dino", "dino"]}))
out = e.build(book, d / "out")
for f in ("coloring-letter.pdf", "coloring-a4.pdf", "preview.jpg", "listing.txt"):
    assert (out / f).exists(), f
t = e.tags(["cute dinosaur coloring book for toddlers", "dino", "dino"])
assert all(len(x) <= 20 for x in t) and len(t) == len(set(t)) <= 13
assert t[0] == "cute dinosaur" and not any(x.endswith("colori") for x in t)
txt = (out / "listing.txt").read_text()
assert len(txt.split("\n")[0]) - len("TITLE: ") <= 140 and "3 Printable" in txt
print("ok")
