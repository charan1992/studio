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
