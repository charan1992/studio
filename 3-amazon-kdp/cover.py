# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Designed, print-ready KDP paperback cover: one full-wrap PDF (back + spine + front) at KDP's exact size.

  uv run cover.py out/books/cute-dinosaurs-kids      # needs cover-front.png (art), listing.json, page-*.png
Front: full-bleed art, big outlined title, "N Coloring Pages" ribbon, age badge. Back: "Inside this book" page
previews, description, KDP's barcode area kept clear. Upload cover.pdf on KDP: "Upload a cover you already have".
"""
import json, pathlib, sys, textwrap

from PIL import Image, ImageDraw, ImageFont, ImageOps

DPI = 300
TRIM_W, TRIM_H, BLEED = 8.5, 11.0, 0.125
SPINE_PER_PAGE = 0.002252  # inches per page, KDP black & white interior on white paper
SAFE = 0.375  # keep text this far inside the trim (KDP needs 0.125; extra room looks better)
FONT = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
INK = (34, 28, 48)


def px(inches):
    return round(inches * DPI)


def cover_size(page_count):
    spine = page_count * SPINE_PER_PAGE
    return px(2 * BLEED + 2 * TRIM_W + spine), px(2 * BLEED + TRIM_H), spine


def fit_text(draw, text, max_w, start, wrap):
    """Largest font size (from start down) at which the wrapped text fits max_w."""
    for size in range(start, 40, -6):
        f = ImageFont.truetype(FONT, size)
        body = "\n".join(textwrap.wrap(text, wrap))
        box = draw.multiline_textbbox((0, 0), body, font=f, align="center", spacing=size // 6, stroke_width=size // 9)
        if box[2] - box[0] <= max_w:
            return f, body, box
    return f, body, box


def front(art, title, subtitle_line, age, author):
    w, h = px(TRIM_W + BLEED), px(TRIM_H + 2 * BLEED)  # front panel incl. outer and top/bottom bleed
    img = ImageOps.fit(art.convert("RGB"), (w, h), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    inner_w = w - px(BLEED) - 2 * px(SAFE)
    # title: white with a thick dark outline reads on any art and at thumbnail size on Amazon
    f, body, box = fit_text(d, title.upper(), inner_w, 300, 14)
    stroke = f.size // 9
    d.multiline_text(((w - px(BLEED) - (box[2] - box[0])) / 2, px(BLEED + SAFE) + 20), body, font=f, fill="white",
                     align="center", spacing=f.size // 6, stroke_width=stroke, stroke_fill=INK)
    # ribbon with the page count near the bottom
    rf = ImageFont.truetype(FONT, 120)
    rb = d.textbbox((0, 0), subtitle_line, font=rf)
    rw, rh = rb[2] - rb[0] + 140, rb[3] - rb[1] + 90
    rx, ry = (w - px(BLEED) - rw) // 2, h - px(BLEED + SAFE) - rh - 170
    d.rounded_rectangle((rx, ry, rx + rw, ry + rh), radius=rh // 2, fill=(255, 214, 64), outline=INK, width=12)
    d.text((rx + 70, ry + 45 - rb[1]), subtitle_line, font=rf, fill=INK)
    # round age badge, top-right under the title area
    r = 190
    cx, cy = w - px(BLEED + SAFE) - r, ry - r - 60
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 92, 120), outline="white", width=14)
    for text, size, dy in (("AGES", 70, -55), (age, 110, 45)):
        bf = ImageFont.truetype(FONT, size)
        d.text((cx, cy + dy), text, font=bf, fill="white", anchor="mm")
    af = ImageFont.truetype(FONT, 70)
    d.text(((w - px(BLEED)) / 2, h - px(BLEED + SAFE) - 40), author, font=af, fill="white", anchor="mm",
           stroke_width=6, stroke_fill=INK)
    return img


def back(size, color, pages, description):
    w, h = size
    img = Image.new("RGB", (w, h), color)
    d = ImageDraw.Draw(img)
    left = px(BLEED + SAFE)
    hf = ImageFont.truetype(FONT, 110)
    d.text((w // 2, px(BLEED + SAFE) + 80), "Inside this book", font=hf, fill="white", anchor="mm")
    # 2x2 page previews in white frames
    tw, th = 820, 1050
    gap = (w - left * 2 - 2 * tw) // 3
    for i, p in enumerate(pages[:4]):
        x = left + gap + (i % 2) * (tw + gap)
        y = px(BLEED + SAFE) + 220 + (i // 2) * (th + 70)
        d.rounded_rectangle((x - 18, y - 18, x + tw + 18, y + th + 18), radius=30, fill="white")
        img.paste(ImageOps.fit(Image.open(p).convert("RGB"), (tw, th), Image.LANCZOS), (x, y))
    df = ImageFont.truetype(FONT, 62)
    body = "\n".join(textwrap.wrap(description, 44))
    top = px(BLEED + SAFE) + 220 + 2 * (th + 70) + 30
    d.multiline_text((left + 40, top), body, font=df, fill="white", spacing=18)
    # KDP prints the barcode bottom-right of the back cover: keep a 2 x 1.2 in white box free
    bx1, by1 = w - left, h - left
    d.rectangle((bx1 - px(2.0), by1 - px(1.2), bx1, by1), fill="white")
    return img


def build(book_dir, author="Pip Studio", age="4-8"):
    book = json.loads((book_dir / "listing.json").read_text())
    pages = sorted(book_dir.glob("page-*.png"))
    page_count = 2 + 2 * len(book["subjects"])  # same layout as themebook's interior: title + blank, then page + blank back
    W, H, spine = cover_size(page_count)
    art = Image.open(book_dir / "cover-front.png")
    color = tuple(int(c * 0.55) for c in art.convert("RGB").resize((1, 1), Image.LANCZOS).getpixel((0, 0)))
    full = Image.new("RGB", (W, H), color)
    panel_w = px(BLEED + TRIM_W)
    full.paste(back((panel_w, H), color, pages, book["description"]), (0, 0))
    full.paste(front(art, book["title"], f"{len(book['subjects'])} Coloring Pages", age, author), (W - panel_w, 0))
    # spine text needs 79+ pages on KDP; below that the spine stays plain colour
    pdf = book_dir / "cover.pdf"
    full.save(pdf, resolution=DPI)
    full.crop((W - panel_w, 0, W, H)).resize((850, 1125)).save(book_dir / "cover-preview.jpg", quality=90)
    return pdf, (W / DPI, H / DPI, spine)


if __name__ == "__main__":
    pdf, (w, h, spine) = build(pathlib.Path(sys.argv[1]).resolve(), *(sys.argv[2:3] or []))
    print(f"done: {pdf}  ({w:.3f} x {h:.3f} in, spine {spine:.3f} in)")
