# /// script
# dependencies = ["pillow", "gradio_client"]
# ///
import tempfile, pathlib, types
from PIL import Image, ImageDraw
import themebook as tb

d = pathlib.Path(tempfile.mkdtemp())
light = d / "light.png"; dark = d / "dark.png"
im = Image.new("RGB", (1024, 1312), "white"); ImageDraw.Draw(im).ellipse((200, 200, 800, 900), outline="black", width=12); im.save(light)
Image.new("RGB", (1024, 1312), (20, 20, 20)).save(dark)

calls = []
def fake_draw(prompt, w, h):
    calls.append(prompt)
    if "Velociraptor" in prompt:
        raise tb.AppError("This request was blocked by our content filter.")
    return str(dark) if len(calls) == 1 else str(light)  # first page draw is too dark -> must be redrawn

book = {"subjects": ["a dino", "a dino with a hat", "a Velociraptor"]}
a = types.SimpleNamespace(theme="dinosaurs", age="kids")
tb.draw_all(book, d, a, fake_draw, 2190, 2940)
assert len(calls) == 6, len(calls)  # page1: dark + redraw, page2: 1, page3: blocked + fallback, cover: 1
assert "Velociraptor" not in book["subjects"][2] and (d / "page-03.png").exists()  # filter block falls back, listing updated
art = Image.open(d / "page-01.png")
assert art.mode == "1" and tb.black_ratio(art) <= tb.MAX_BLACK  # pure B&W, light page kept
assert max(art.size) <= 2940 and min(art.size) >= 2000  # upscaled to fill the 300-dpi art box
tb.draw_all(book, d, a, fake_draw, 2190, 2940)
assert len(calls) == 6  # resume: nothing redrawn
print("ok")

# KDP form checks
good = {"title": "Dino Pals Coloring Book", "subtitle": "12 Original Coloring Pages for Kids Ages 4-8",
        "description": "Cute dinosaurs to color.", "keywords": ["dinosaur coloring book"] * 7}
assert tb.kdp_problems(good, 26) == []
bad = dict(good, title="Bluey and Friends", keywords=["x" * 51])
errs = tb.kdp_problems(bad, 20)
assert any("bluey" in e for e in errs) and any("50 characters" in e for e in errs) and any("24" in e for e in errs)
form = tb.kdp_form(good, types.SimpleNamespace(age="kids", author="Pen Name"), 26)
assert "CHECKS: OK" in form and "8.5 x 11" in form and "7. dinosaur coloring book" in form and "Pen Name" in form

# queue parsing
q = d / "queue.txt"
q.write_text("# theme | age | designs\ncute dinosaurs | kids | 12\n\nfantasy dragons | teens | 30  # teen line\n")
assert tb.read_queue(q) == [("cute dinosaurs", "kids", 12), ("fantasy dragons", "teens", 30)]
print("kdp ok")
