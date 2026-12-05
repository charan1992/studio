# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Story -> Amazon KDP coloring book interior (8.5x11 in, no bleed, 300 dpi, black & white PDF).

  uv run coloring.py out/<slug>/story.json [--author "Pip Studio"]
Each scene becomes a line-art page with its story line underneath. Pages are single-sided (blank backs), the
coloring-book norm so markers don't bleed through. Needs >= 11 scenes (KDP minimum 24 pages): use make.py --format long.
"""
import argparse, json, pathlib, textwrap

from PIL import Image, ImageDraw, ImageFont

from book import FONT, render_stills

W, H = 2550, 3300          # 8.5 x 11 in at 300 dpi
MARGIN = 180               # 0.6 in: clears KDP's 0.375 in gutter for 24-150 pages


def caption_page(art, text, size=78):
    page = Image.new("RGB", (W, H), "white")
    img = Image.open(art).convert("RGB")
    page.paste(img, ((W - img.width) // 2, MARGIN + 120))
    d, f = ImageDraw.Draw(page), ImageFont.truetype(FONT, size)
    body = "\n".join(textwrap.wrap(text, 42))
    box = d.multiline_textbbox((0, 0), body, font=f, spacing=24, align="center")
    assert box[2] - box[0] <= W - 2 * MARGIN, "caption wider than the safe area"
    d.multiline_text(((W - box[2]) / 2, MARGIN + 120 + img.height + 110), body, font=f, fill="black", spacing=24, align="center")
    return page


def title_page(title, author, subtitle="A Pip Coloring Book"):
    page = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(page)
    for text, size, y in ((title, 150, 1000), (subtitle, 90, 1350), (f"by {author}", 70, 1500),
                          ("This book belongs to:", 80, 2300), ("_" * 24, 80, 2480)):
        f = ImageFont.truetype(FONT, size)
        body = "\n".join(textwrap.wrap(text, 18 if size > 100 else 40))
        box = d.multiline_textbbox((0, 0), body, font=f, align="center")
        d.multiline_text(((W - box[2]) / 2, y), body, font=f, fill="black", align="center")
    return page


def build_pages(story, art, author):
    blank = Image.new("RGB", (W, H), "white")
    pages = [title_page(story["title"], author), blank]
    for sc, img in zip(story["scenes"], art):
        pages += [caption_page(img, sc["narration"]), blank]
    return pages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--author", default="Pip Studio")
    a = ap.parse_args()
    story = json.loads(pathlib.Path(a.story).read_text())
    if len(story["scenes"]) < 11:
        raise SystemExit(f"{len(story['scenes'])} scenes gives under 24 pages; make a story with make.py --format long")
    out = pathlib.Path(a.story).parent / "coloring"
    pages = build_pages(story, render_stills(story["scenes"], out, "line"), a.author)
    pdf = out / "interior.pdf"
    pages[0].save(pdf, save_all=True, append_images=pages[1:], resolution=300)
    print(f"done: {pdf} ({len(pages)} pages, 8.5x11 in, black & white)")


if __name__ == "__main__":
    main()
