# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Interior pages of a theme coloring book (8.5x11, 300 dpi): the layout of the hand-made Baby Dinosaurs book.

Title page with a "belongs to" box and a coloring tip, then per design: "#n NAME" header, the art, a fun-fact box,
and a back page that says why it is blank; a completion certificate at the end.
"""
from PIL import Image, ImageDraw, ImageFont

from coloring import H, W

SANS = "/System/Library/Fonts/Supplemental/Arial.ttf"
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
ITALIC = "/System/Library/Fonts/Supplemental/Arial Italic.ttf"
M = 150  # 0.5 in margin, inside KDP's no-bleed safe area
HEADER_H, FACT_H = 260, 300


def font(path, size):
    return ImageFont.truetype(path, size)


def centered(d, y, text, f, width=W - 2 * M, fill="black", spacing=14):
    """Wrap text to width, draw it centred from y; returns the y below it."""
    lines, cur = [], ""
    for w in text.split():  # wrap by measured width
        t = f"{cur} {w}".strip()
        if cur and d.textlength(t, font=f) > width:
            lines.append(cur); cur = w
        else:
            cur = t
    body = "\n".join(lines + ([cur] if cur else []))
    box = d.multiline_textbbox((0, 0), body, font=f, align="center", spacing=spacing)
    d.multiline_text(((W - (box[2] - box[0])) / 2, y), body, font=f, fill=fill, align="center", spacing=spacing)
    return y + box[3] - box[1] + spacing


def dashed_rect(d, box, dash=28, gap=18, width=5):
    x0, y0, x1, y1 = box
    for x in range(x0, x1, dash + gap):
        d.line((x, y0, min(x + dash, x1), y0), fill="black", width=width)
        d.line((x, y1, min(x + dash, x1), y1), fill="black", width=width)
    for y in range(y0, y1, dash + gap):
        d.line((x0, y, x0, min(y + dash, y1)), fill="black", width=width)
        d.line((x1, y, x1, min(y + dash, y1)), fill="black", width=width)


def title_page(title, kicker, subtitle):
    page = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(page)
    d.rounded_rectangle((M, M, W - M, H - M), radius=60, outline="black", width=10)
    y = centered(d, 600, kicker.upper(), font(BOLD, 52))
    y = centered(d, y + 50, title.upper(), font(BOLD, 150), width=W - 4 * M)
    y = centered(d, y + 40, subtitle, font(ITALIC, 62))
    top = y + 150
    dashed_rect(d, (M + 180, top, W - M - 180, top + 900))
    for label, ly in (("This Coloring Book Belongs To:", top + 150), ("Date Started:", top + 520)):
        centered(d, ly, label, font(BOLD, 64))
        d.line((W / 2 - 560, ly + 270, W / 2 + 560, ly + 270), fill="black", width=5)
    tip = top + 1060
    d.rounded_rectangle((M + 180, tip, W - M - 180, tip + 230), radius=30, outline="black", width=5, fill=(242, 242, 242))
    centered(d, tip + 55, "Coloring Tip: place a blank sheet of paper behind the page you are coloring "
             "if you use markers!", font(SANS, 50), width=W - 2 * M - 480)
    return page


def blank_back():
    page = Image.new("RGB", (W, H), "white")
    centered(ImageDraw.Draw(page), H // 2, "Page intentionally left blank to prevent bleed-through.",
             font(ITALIC, 40), fill=(150, 150, 150))
    return page


def art_box():
    """Room the art gets between the header and the fact box."""
    return W - 2 * M, H - 2 * M - HEADER_H - FACT_H - 120


def design_page(art, n, name, fact, fact_label):
    page = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(page)
    # header: "(#n) NAME" over a rule
    hf, nf = font(BOLD, 88), font(BOLD, 60)
    tag, label = f"#{n}", (name or "").upper()
    tw = d.textbbox((0, 0), tag, font=nf)[2] + 60
    lw = d.textbbox((0, 0), label, font=hf)[2] if label else 0
    x = (W - tw - (40 + lw if label else 0)) / 2
    cy = M + 90
    d.rounded_rectangle((x, cy - 55, x + tw, cy + 55), radius=55, outline="black", width=6)
    d.text((x + tw / 2, cy), tag, font=nf, fill="black", anchor="mm")
    if label:
        d.text((x + tw + 40, cy), label, font=hf, fill="black", anchor="lm")
    d.line((M, M + HEADER_H - 60, W - M, M + HEADER_H - 60), fill="black", width=6)
    # art, scaled to its box and centred in it
    bw, bh = art_box()
    s = min(bw / art.width, bh / art.height)
    art = art.convert("RGB").resize((int(art.width * s), int(art.height * s)), Image.LANCZOS)
    top = M + HEADER_H
    page.paste(art, ((W - art.width) // 2, top + (bh - art.height) // 2))
    if fact:
        fy = H - M - FACT_H
        d.rounded_rectangle((M, fy, W - M, H - M), radius=40, outline="black", width=6)
        centered(d, fy + 70, f"{fact_label}: {fact}", font(SANS, 56), width=W - 2 * M - 160)
    return page


def certificate(title, subject_word):
    page = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(page)
    d.rounded_rectangle((M, M, W - M, H - M), radius=40, outline="black", width=14)
    d.rounded_rectangle((M + 50, M + 50, W - M - 50, H - M - 50), radius=30, outline="black", width=5)
    y = centered(d, 650, "CONGRATULATIONS!", font(BOLD, 140))
    y = centered(d, y + 60, f"{subject_word.upper()} COLORING CHAMPION", font(BOLD, 90))
    y = centered(d, y + 160, "This certifies that", font(ITALIC, 70))
    d.line((W / 2 - 750, y + 200, W / 2 + 750, y + 200), fill="black", width=6)
    y = centered(d, y + 300, f"has colored every page of {title}!", font(SANS, 70), width=W - 4 * M)
    for label, ly in (("Date Completed", y + 400), ("Favorite Page", y + 800)):
        d.line((W / 2 - 600, ly, W / 2 + 600, ly), fill="black", width=5)
        centered(d, ly + 30, label, font(BOLD, 56))
    return page


def interior(book, arts, age):
    """All PDF pages, in order. Every printed page is followed by a blank back (single-sided coloring)."""
    names, facts = book.get("names") or [], book.get("facts") or []
    word = book.get("theme", "").replace("realistic ", "").split(" and ")[0].strip().title() or "Coloring"
    label = f"{word.rstrip('s')} Fact" if word else "Fun Fact"
    pages = [title_page(book["title"], book.get("kicker") or f"A coloring adventure for {'kids ages 4-8' if age == 'kids' else 'teens'}",
                        book["subtitle"]), blank_back()]
    for i, art in enumerate(arts):
        pages += [design_page(art, i + 1, names[i] if i < len(names) else "", facts[i] if i < len(facts) else "",
                              label.upper()), blank_back()]
    pages += [certificate(book["title"], word), blank_back()]
    return pages
