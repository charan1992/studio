# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Finished coloring book -> Etsy instant-download pack (same pages, second income stream).

  uv run etsy_pack.py ../3-amazon-kdp/out/books/cute-dinosaurs-kids
Writes out/<book>/: coloring-letter.pdf (US), coloring-a4.pdf (EU/UK), preview.jpg (listing photo), listing.txt
(title <= 140 chars, 13 tags <= 20 chars: Etsy's limits). Upload as a Digital listing on Etsy.
"""
import json, pathlib, sys

from PIL import Image

SIZES = {"letter": (2550, 3300), "a4": (2480, 3508)}  # 300 dpi
MARGIN = 150  # 0.5 in: home printers can't print to the edge
MAX_FILE = 20 * 1024 * 1024  # Etsy's per-file limit for digital downloads
FIXED_TAGS = ["printable coloring", "instant download", "kids activity", "coloring pages pdf"]


def fit(art, size):
    page = Image.new("RGB", size, "white")
    scale = min((size[0] - 2 * MARGIN) / art.width, (size[1] - 2 * MARGIN) / art.height)
    art = art.convert("L").resize((int(art.width * scale), int(art.height * scale)), Image.LANCZOS)
    page.paste(art, ((size[0] - art.width) // 2, (size[1] - art.height) // 2))
    return page


def tags(keywords):
    out = []
    for t in [*keywords, *FIXED_TAGS]:
        t = t.lower().strip()
        if len(t) > 20:  # cut at a word boundary: a half word matches no search
            t = t[:21].rsplit(" ", 1)[0]
        if t and t not in out:
            out.append(t)
    return out[:13]


def build(book_dir, out):
    listing = json.loads((book_dir / "listing.json").read_text())
    pages = sorted(book_dir.glob("page-*.png"))
    if not pages:
        raise SystemExit(f"no page-*.png in {book_dir}")
    out.mkdir(parents=True, exist_ok=True)
    arts = [Image.open(p) for p in pages]
    for name, size in SIZES.items():
        sheets = [fit(a, size) for a in arts]
        pdf = out / f"coloring-{name}.pdf"
        sheets[0].save(pdf, save_all=True, append_images=sheets[1:], resolution=300)
        assert pdf.stat().st_size < MAX_FILE, f"{pdf.name} over Etsy's 20 MB limit"
    thumbs = [a.convert("L").resize((600, 770)) for a in arts[:9]]
    grid = Image.new("RGB", (3 * 640 + 40, 3 * 810 + 40), (238, 238, 238))
    for i, t in enumerate(thumbs):
        grid.paste(t, (40 + (i % 3) * 640, 40 + (i // 3) * 810))
    grid.save(out / "preview.jpg", quality=90)
    title = f"{listing['title']} | {len(pages)} Printable Coloring Pages | Instant Download PDF"[:140]
    (out / "listing.txt").write_text(
        f"TITLE: {title}\n\nTAGS (13): {', '.join(tags(listing['keywords']))}\n\nDESCRIPTION:\n{listing['description']}\n\n"
        f"What you get: {len(pages)} original coloring pages as PDF in US Letter and A4. Print at home as often as you like.\n"
        "This is a digital download: nothing is shipped. Personal use only.\n\n"
        "Etsy 'How it was made': designed with AI-assisted tools (Etsy asks you to disclose this).\n"
        "Files to upload: coloring-letter.pdf, coloring-a4.pdf · Listing photo: preview.jpg\n")
    return out


if __name__ == "__main__":
    src = pathlib.Path(sys.argv[1]).resolve()
    print("done:", build(src, pathlib.Path(__file__).resolve().parent / "out" / src.name))
