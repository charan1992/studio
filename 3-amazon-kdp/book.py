# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Story -> print-ready Amazon KDP picture-book interior (8.5x8.5 in, bleed, 300 dpi PDF).

  uv run book.py out/<slug>/story.json [--author "Pip Studio"]
Layout: title, copyright, then per scene a text page facing a full-bleed illustration, then The End.
Needs >= 11 scenes (KDP paperback minimum is 24 pages): make long stories with `make.py --format long`.
Cover: use KDP Cover Creator with any illustration from book/ (spine width depends on paper and page count).
"""
import argparse, json, pathlib, shutil, subprocess, textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 2588, 2625          # 8.625 x 8.75 in at 300 dpi = 8.5 in trim + 0.125 bleed (KDP)
SAFE = 0.5 * 300 + 38      # text stays inside KDP's 0.375 in margin plus bleed, with room to spare
FONT = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
TINT = {"dawn": (255, 236, 226), "day": (232, 243, 255), "dusk": (250, 228, 238), "night": (226, 230, 248)}
BLENDER = shutil.which("blender") or "/Applications/Blender.app/Contents/MacOS/Blender"
HERE = pathlib.Path(__file__).resolve().parent


def text_page(text, size, bg=(255, 250, 240), width=22):
    page = Image.new("RGB", (W, H), bg)
    d, f = ImageDraw.Draw(page), ImageFont.truetype(FONT, size)
    body = "\n".join(textwrap.wrap(text, width))
    box = d.multiline_textbbox((0, 0), body, font=f, spacing=size // 3, align="center")
    assert box[2] - box[0] <= W - 2 * SAFE, "text wider than the safe area"
    d.multiline_text(((W - box[2]) / 2, (H - box[3]) / 2), body, font=f, fill=(40, 34, 52), spacing=size // 3, align="center")
    return page


def build_pages(story, art, author):
    pages = [text_page(story["title"], 190, width=14),
             text_page(f"Text and illustrations © 2026 {author}. All rights reserved.", 60, width=40)]
    for sc, img in zip(story["scenes"], art):
        pages += [text_page(sc["narration"], 120, TINT.get(sc["mood"], (255, 250, 240))), Image.open(img).convert("RGB")]
    pages.append(text_page("The End", 220))
    if len(pages) % 2:
        pages.append(Image.new("RGB", (W, H), "white"))
    return pages


def render_stills(scenes, out, fmt):
    """One Blender still per scene (fmt: book | line | sticker); returns the PNG paths in scene order."""
    out.mkdir(parents=True, exist_ok=True)
    (out / "render.json").write_text(json.dumps([dict(sc, seconds=3) for sc in scenes]))
    subprocess.run([BLENDER, "-b", "--factory-startup", "-P", str(HERE.parent / "engine" / "blender_scene.py"), "--",
                    str(out / "render.json"), str(out), fmt], check=True, stdout=subprocess.DEVNULL)
    return [next((out / f"s{i}").glob("*.png")) for i in range(len(scenes))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--author", default="Pip Studio")
    a = ap.parse_args()
    story = json.loads(pathlib.Path(a.story).read_text())
    if len(story["scenes"]) < 11:
        raise SystemExit(f"{len(story['scenes'])} scenes gives under 24 pages; make a story with make.py --format long")
    out = pathlib.Path(a.story).parent / "book"
    art = render_stills(story["scenes"], out, "book")
    pages = build_pages(story, art, a.author)
    pdf = out / "interior.pdf"
    # dpi per axis so the page is exactly 8.625 x 8.75 in (whole pixels at 300 dpi can't hit 8.625)
    pages[0].save(pdf, save_all=True, append_images=pages[1:], dpi=(W / 8.625, H / 8.75))
    print(f"done: {pdf} ({len(pages)} pages, 8.5x8.5 in with bleed)")


if __name__ == "__main__":
    main()
