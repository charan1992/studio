# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Designed, print-ready KDP paperback cover: one full-wrap PDF (back + spine + front) at KDP's exact size.

  uv run cover.py out/books/cute-dinosaurs-kids      # needs cover-front.png (art), listing.json, page-*.png
Front: title and tagline on a clean gradient (no art under the title), art band, "N Coloring Pages" ribbon, age badge.
Back: description, benefit bullets built from the book's real contents, 3 captioned page previews, KDP's barcode area
kept clear. Upload cover.pdf on KDP: "Upload a cover you already have".
"""
import json, pathlib, sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

DPI = 300
TRIM_W, TRIM_H, BLEED = 8.5, 11.0, 0.125
SPINE_PER_PAGE = 0.002252  # inches per page, KDP black & white interior on white paper
SAFE = 0.375  # keep text this far inside the trim (KDP needs 0.125; extra room looks better)
FONT = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
BOLD_FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
BODY_FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
INK = (34, 28, 48)


def px(inches):
    return round(inches * DPI)


def cover_size(page_count):
    spine = page_count * SPINE_PER_PAGE
    return px(2 * BLEED + 2 * TRIM_W + spine), px(2 * BLEED + TRIM_H), spine


def wrap_px(d, text, f, max_w):
    """Greedy word wrap by pixel width."""
    lines, cur = [], ""
    for w in text.split():
        t = f"{cur} {w}".strip()
        if cur and d.textlength(t, font=f) > max_w:
            lines.append(cur); cur = w
        else:
            cur = t
    return lines + ([cur] if cur else [])


def gradient(size, top, bottom):
    w, h = size
    col = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        col.putpixel((0, y), tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    return col.resize((w, h))


PALETTE = {"4-8": ((232, 224, 247), (250, 226, 160)), "13+": ((28, 32, 64), (86, 44, 96))}
YELLOW, PINK, ORANGE = (255, 205, 60), (255, 92, 120), (236, 110, 50)


def pill(d, cx, cy, text, f, fill, pad=(60, 28), outline=INK, color=INK):
    tw = d.textlength(text, font=f)
    h = f.size + 2 * pad[1]
    d.rounded_rectangle((cx - tw / 2 - pad[0], cy - h / 2, cx + tw / 2 + pad[0], cy + h / 2), radius=h // 2,
                        fill=fill, outline=outline, width=8)
    d.text((cx, cy), text, font=f, fill=color, anchor="mm")
    return cy + h / 2


def front(art, title, kicker, n_pages, age, author):
    w, h = px(TRIM_W + BLEED), px(TRIM_H + 2 * BLEED)  # front panel incl. outer and top/bottom bleed
    img = gradient((w, h), *PALETTE[age])
    d = ImageDraw.Draw(img)
    cx = (w - px(BLEED)) / 2  # centre of the trimmed front (the bleed is on the right)
    inner = w - px(BLEED) - 2 * px(SAFE)
    # title on plain background: the art never sits under it, so no AI-made lettering can clash with it
    t = title.upper()
    second = "COLORING BOOK" if t.endswith("COLORING BOOK") else ""
    first = t[: -len(second)].strip(" :-") if second else t
    y = px(BLEED + SAFE) + 40
    for text, color, start in ((first, "white", 250), (second, YELLOW, 200)):
        if not text:
            continue
        size = start
        while True:
            f = ImageFont.truetype(FONT, size)
            lines = wrap_px(d, text, f, inner)
            if len(lines) <= 2 or size < 100:
                break
            size -= 10
        for line in lines:
            d.text((cx, y), line, font=f, fill=color, anchor="mt", stroke_width=size // 12, stroke_fill=INK)
            y += size * 1.08
    y += 30
    if kicker:
        y = pill(d, cx, y + 60, kicker, ImageFont.truetype(BOLD_FONT, 62), "white") + 40
    # art band between the title block and the bottom ribbon; crop toward the lower part, where the characters are
    band_bottom = h - px(BLEED + SAFE) - 330
    band = ImageOps.fit(art.convert("RGB"), (w, int(band_bottom - y)), Image.LANCZOS, centering=(0.5, 0.7))
    img.paste(band, (0, int(y)))
    rf = ImageFont.truetype(FONT, 100)
    ry = band_bottom + 110
    pill(d, cx - 120, ry, f"{n_pages} Coloring Pages", rf, YELLOW, pad=(90, 34))
    r = 180
    bx, by = w - px(BLEED + SAFE) - r, ry - 40
    d.ellipse((bx - r, by - r, bx + r, by + r), fill=PINK, outline="white", width=14)
    d.text((bx, by - 55), "AGES", font=ImageFont.truetype(FONT, 66), fill="white", anchor="mm")
    d.text((bx, by + 45), age.replace("-", "\u2013"), font=ImageFont.truetype(FONT, 110), fill="white", anchor="mm")
    d.text((cx, h - px(BLEED + SAFE) - 30), author, font=ImageFont.truetype(BOLD_FONT, 64), fill=INK if age == "4-8" else "white", anchor="mb")
    return img


def back(size, age, book, pages, author):
    w, h = size
    img = gradient((w, h), *PALETTE[age])
    d = ImageDraw.Draw(img)
    left, right = px(BLEED + SAFE), w - px(SAFE)
    n = len(book["subjects"])
    theme = book.get("theme", "").title() or "Pages"
    names = book.get("names") or []
    card_bottom = h - px(BLEED + SAFE) - 520
    d.rounded_rectangle((left, px(BLEED + SAFE), right, card_bottom), radius=60, fill=(252, 251, 248), outline=INK, width=8)
    cw = right - left - 160
    cx = (left + right) / 2
    y = px(BLEED + SAFE) + 110
    hf = ImageFont.truetype(BOLD_FONT, 96)
    for line in wrap_px(d, f"Meet {n} {theme}!", hf, cw):
        d.text((cx, y), line, font=hf, fill=ORANGE, anchor="mt"); y += 112
    bf, bbf = ImageFont.truetype(BODY_FONT, 52), ImageFont.truetype(BOLD_FONT, 52)
    y += 30
    for line in wrap_px(d, book.get("description", ""), bf, cw):
        d.text((cx, y), line, font=bf, fill=INK, anchor="mt"); y += 66
    # benefits built from what the book really contains: an LLM claim about the book could be false
    bullets = [(f"{n} original designs:", "a different scene on every page" + (", with its name and a fun fact." if names else ".")),
               ("Bold, clear outlines:" if age == "4-8" else "Detailed line work:",
                "open spaces for crayons, markers and colored pencils." if age == "4-8" else "rewarding detail for pens and pencils."),
               ("Single-sided 8.5 x 11 in pages:", "blank backs help prevent bleed-through."),
               ("Completion certificate:", "celebrate finishing the whole book.")]
    y += 40
    for head, rest in bullets:
        d.text((left + 80, y), "\u2605", font=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Unicode.ttf", 52), fill=ORANGE)
        lines = wrap_px(d, f"{head} {rest}", bf, cw - 80)
        for i, line in enumerate(lines):
            if i == 0 and line.startswith(head):
                d.text((left + 150, y), head, font=bbf, fill=INK)
                d.text((left + 150 + d.textlength(head + " ", font=bbf), y), line[len(head):].strip(), font=bf, fill=INK)
            else:
                d.text((left + 150, y), line, font=bf, fill=INK)
            y += 66
        y += 18
    y += 40
    d.text((cx, y), "PEEK INSIDE THE BOOK", font=ImageFont.truetype(BOLD_FONT, 60), fill=INK, anchor="mt")
    y += 110
    k = min(3, len(pages))
    gap = 60
    tw = int((cw - (k - 1) * gap) / max(k, 1))
    th = int(card_bottom - 80 - y)  # fill the card down to its bottom edge
    for i in range(k):
        x = int(left + 80 + i * (tw + gap))
        d.rounded_rectangle((x, y, x + tw, y + th), radius=30, fill="white", outline=INK, width=6)
        thumb = Image.open(pages[i]).convert("RGB")
        thumb.thumbnail((tw - 60, th - 150), Image.LANCZOS)
        img.paste(thumb, (x + (tw - thumb.width) // 2, int(y + 30 + (th - 150 - thumb.height) / 2)))
        cap = names[i] if i < len(names) else f"Page {i + 1}"
        d.text((x + tw / 2, y + th - 60), cap, font=ImageFont.truetype(BOLD_FONT, 46), fill=INK, anchor="mm")
    fy = card_bottom + 120
    tc = INK if age == "4-8" else "white"
    d.text((left, fy), author, font=ImageFont.truetype(BOLD_FONT, 60), fill=tc)
    sf = ImageFont.truetype(BODY_FONT, 46)
    d.text((left, fy + 90), "Large 8.5 x 11 in. Format \u2022 Single-Sided Pages", font=sf, fill=tc)
    d.text((left, fy + 150), "Designed for " + ("Kids Ages 4\u20138" if age == "4-8" else "Teens"), font=sf, fill=tc)
    # KDP prints the barcode bottom-right of the back cover: keep a 2 x 1.2 in white box free
    bx1, by1 = w - px(SAFE), h - px(BLEED + SAFE)
    d.rectangle((bx1 - px(2.0), by1 - px(1.2), bx1, by1), fill="white")
    return img


def build(book_dir, author="Pip Studio", age="4-8", page_count=None):
    book = json.loads((book_dir / "listing.json").read_text())
    pages = sorted(book_dir.glob("page-*.png"))
    page_count = page_count or 4 + 2 * len(book["subjects"])  # themebook's interior: title, designs, certificate, each + blank back
    W, H, spine = cover_size(page_count)
    art = Image.open(book_dir / "cover-front.png")
    full = Image.new("RGB", (W, H), PALETTE[age][1])
    panel_w = px(BLEED + TRIM_W)
    full.paste(back((panel_w, H), age, book, pages, author), (0, 0))
    full.paste(front(art, book["title"], book.get("kicker", ""), len(book["subjects"]), age, author), (W - panel_w, 0))
    # spine text needs 79+ pages on KDP; below that the spine stays plain colour
    pdf = book_dir / "cover.pdf"
    full.save(pdf, resolution=DPI)
    full.resize((W // 4, H // 4)).save(book_dir / "cover-wrap-preview.jpg", quality=90)
    full.crop((W - panel_w, 0, W, H)).resize((850, 1125)).save(book_dir / "cover-preview.jpg", quality=90)
    return pdf, (W / DPI, H / DPI, spine)


if __name__ == "__main__":
    pdf, (w, h, spine) = build(pathlib.Path(sys.argv[1]).resolve(), *(sys.argv[2:3] or []))
    print(f"done: {pdf}  ({w:.3f} x {h:.3f} in, spine {spine:.3f} in)")
