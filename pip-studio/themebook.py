# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow", "gradio_client"]
# ///
"""Trending-theme coloring book for Amazon KDP, drawn free by FLUX.1-schnell (Apache-2.0: commercial use allowed).

  uv run themebook.py "cute dinosaurs" --age kids --pages 24
  uv run themebook.py "fantasy dragons" --age teens --pages 30 --author "Your Pen Name"
Writes out/books/<slug>/: interior.pdf (8.5x11 B&W, single-sided), cover-front.png, listing.json (title,
description, keywords for the KDP form), page PNGs. Re-run the same command to resume after a free-quota stop.
Original themes only: no brand characters (Bluey, Pokemon, Disney...). Amazon removes those and bans repeat accounts.
Optional: export HF_TOKEN=hf_... (free Hugging Face account) for a bigger daily free GPU quota.
"""
import argparse, json, os, pathlib, re, urllib.request

from gradio_client import Client
from gradio_client.exceptions import AppError
from PIL import Image

from coloring import H, MARGIN, W, title_page

SPACE = "black-forest-labs/FLUX.1-schnell"
STYLE = {
    "kids": "for children ages 4-8, bold thick outlines, big simple shapes, large open areas to color, cute and friendly",
    "teens": "for teens, detailed intricate line work, decorative patterns, dynamic composition, cool and stylish",
}
MAX_BLACK = 0.30  # a page more than 30% black is shaded/filled, not colorable: redraw it
PAGE = ("Black and white coloring book page, {subject}, {style}. Clean black line art on pure white background, "
        "no shading, no gray, no color, no text, no border, whole subject in frame")

ASK = """You plan an original coloring book about "{theme}" for {age}. Return ONLY JSON:
{{"title": "Amazon title, <= 60 chars, includes the theme",
  "description": "3 short sentences for the Amazon page",
  "keywords": ["7 Amazon search phrases buyers type"],
  "subjects": ["{n} different page ideas, each one short scene with one main character doing something"]}}
No brand names, licensed characters or celebrities."""


def plan(theme, age, n, model="gemma3:4b"):
    body = json.dumps({"model": model, "prompt": ASK.format(theme=theme, age=age, n=n), "format": "json", "stream": False})
    req = urllib.request.Request("http://localhost:11434/api/generate", body.encode(), {"Content-Type": "application/json"})
    p = json.loads(json.loads(urllib.request.urlopen(req, timeout=300).read())["response"])
    subjects = [str(s) for s in p.get("subjects") or [] if str(s).strip()]
    if len(subjects) < n:  # small models undercount: pad with numbered variations rather than failing
        subjects += [f"{theme}, scene {i + 1}" for i in range(n - len(subjects))]
    return {"title": str(p.get("title") or f"{theme.title()} Coloring Book")[:200],
            "description": str(p.get("description") or ""),
            "keywords": [str(k) for k in (p.get("keywords") or [])][:7], "subjects": subjects[:n]}


def to_line_art(src, box_w, box_h):
    """Upscale to 300 dpi, then force pure black/white so lines print crisp and no gray shading survives."""
    img = Image.open(src).convert("L")
    scale = min(box_w / img.width, box_h / img.height)
    img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    return img.point(lambda v: 255 if v > 150 else 0).convert("1")


def black_ratio(img):
    return img.histogram()[0] / (img.width * img.height)  # mode "1": bucket 0 counts black pixels


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("theme")
    ap.add_argument("--age", choices=STYLE, default="kids")
    ap.add_argument("--pages", type=int, default=24, help="designs; each gets a blank back, so the book has 2x+2 pages")
    ap.add_argument("--author", default="Pip Studio")
    a = ap.parse_args()
    if a.pages < 12:
        raise SystemExit("KDP needs >= 24 pages: use --pages 12 or more")
    out = pathlib.Path(__file__).resolve().parent / "out" / "books" / re.sub(r"[^a-z0-9]+", "-", f"{a.theme}-{a.age}".lower()).strip("-")
    out.mkdir(parents=True, exist_ok=True)
    plan_file = out / "listing.json"
    if not plan_file.exists():
        plan_file.write_text(json.dumps(plan(a.theme, a.age, a.pages), indent=2))
    book = json.loads(plan_file.read_text())
    # subtitle built from real numbers: an LLM-written page count was wrong, and a false listing breaks KDP rules
    book["subtitle"] = f"{a.pages} Original Coloring Pages for " + ("Kids Ages 4-8" if a.age == "kids" else "Teens")
    plan_file.write_text(json.dumps(book, indent=2))

    client = Client(SPACE, token=os.environ.get("HF_TOKEN"), verbose=False)
    box_w, box_h = W - 2 * MARGIN, H - 2 * MARGIN

    def draw(prompt, w, h):
        img, _ = client.predict(prompt=prompt, seed=0, randomize_seed=True, width=w, height=h,
                                num_inference_steps=4, api_name="/infer")
        return img

    try:
        draw_all(book, out, a, draw, box_w, box_h)
    except AppError as e:  # free GPU quota; finished pages are kept on disk
        done = len(list(out.glob("page-*.png")))
        raise SystemExit(f"stopped at {done}/{len(book['subjects'])} pages: {e}\n"
                         "Set HF_TOKEN (free account at huggingface.co/settings/tokens) or wait, then re-run to resume.")

    blank = Image.new("RGB", (W, H), "white")
    pages = [title_page(book["title"], a.author, book["subtitle"]), blank]
    for i in range(len(book["subjects"])):
        art = Image.open(out / f"page-{i + 1:02d}.png").convert("RGB")
        p = blank.copy()
        p.paste(art, ((W - art.width) // 2, (H - art.height) // 2))
        pages += [p, blank]
    pages[0].save(out / "interior.pdf", save_all=True, append_images=pages[1:], resolution=300)
    print(f"done: {out / 'interior.pdf'} ({len(pages)} pages) · cover: {out / 'cover-front.png'} · listing: {plan_file}")


def draw_all(book, out, a, draw, box_w, box_h):
    for i, subject in enumerate(book["subjects"]):
        page = out / f"page-{i + 1:02d}.png"
        if page.exists():
            continue  # resume
        prompt = PAGE.format(subject=subject, style=STYLE[a.age])
        for attempt in range(3):
            try:
                src = draw(prompt, 1024, 1312)
            except AppError as e:
                if "content filter" not in str(e).lower():
                    raise  # quota and outages stop the run (resumable); only filter blocks are retried
                subject = f"a cute friendly cartoon character from the theme {a.theme}, smiling, in a sunny meadow"
                book["subjects"][i] = subject  # keep listing.json in step with what the page actually shows
                (out / "listing.json").write_text(json.dumps(book, indent=2))
                print(f"  page {i + 1}: blocked by the image filter, using a gentler subject")
                prompt = PAGE.format(subject=subject, style=STYLE[a.age])
                continue
            art = to_line_art(src, box_w, box_h)
            if black_ratio(art) <= MAX_BLACK:
                break
            print(f"  page {i + 1}: too dark ({black_ratio(art):.0%}), redrawing")
        art.save(page)
        print(f"page {i + 1}/{len(book['subjects'])}: {subject}", flush=True)

    cover = out / "cover-front.png"
    if not cover.exists():
        src = draw(f"Children's coloring book front cover illustration, {a.theme}, {STYLE[a.age]}, bright cheerful colors, "
                   "centered characters, plain top area left empty for a title, no text, no letters", 1024, 1312)
        Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS).save(cover)



if __name__ == "__main__":
    main()
