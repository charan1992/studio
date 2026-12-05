# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow", "gradio_client"]
# ///
"""Trending-theme coloring book for Amazon KDP, drawn free by FLUX.1-schnell (Apache-2.0: commercial use allowed).

  uv run themebook.py "cute dinosaurs" --age kids --pages 24
  uv run themebook.py "fantasy dragons" --age teens --pages 30 --author "Your Pen Name"
Writes out/books/<slug>/: interior.pdf (8.5x11 B&W, single-sided), cover-front.png, KDP-FORM.txt (every Amazon form
field, checked), listing.json, page PNGs. Re-run the same command to resume after a free-quota stop.
  uv run themebook.py --queue queue.txt     # daily automation: works through the queue, resumes tomorrow
Original themes only: no brand characters (Bluey, Pokemon, Disney...). Amazon removes those and bans repeat accounts.
Image sources, tried in order: Cloudflare Workers AI free tier (export CF_ACCOUNT_ID=... CF_API_TOKEN=..., ~150 pages/day),
then the Hugging Face Space (export HF_TOKEN=hf_... for more quota). When one runs out, the next takes over.
"""
import argparse, base64, json, os, pathlib, re, subprocess, types, urllib.error, urllib.request

from gradio_client import Client
from gradio_client.exceptions import AppError
from PIL import Image

import cover
import layout
from coloring import H, W

SPACE = "black-forest-labs/FLUX.1-schnell"
STYLE = {
    # realistic: true-to-life anatomy and habitats sell to buyers who find cartoon books babyish
    "kids": "realistic and true to life, accurate natural proportions, clear confident outlines, "
            "medium detail with open areas a child can color, simple natural background",
    "teens": "highly realistic, anatomically accurate, fine detailed line work showing texture (scales, fur, feathers), "
             "natural habitat background, dramatic composition",
}
MAX_BLACK = 0.30  # a page more than 30% black is shaded/filled, not colorable: redraw it
PAGE = ("Black and white coloring book page, {subject}, {style}. Clean black line art on pure white background, "
        "no shading, no gray, no color, no text, no border, whole subject in frame")

ASK = """You plan an original coloring book about "{theme}" for {age}. Return ONLY JSON:
{{"title": "Amazon title, <= 60 chars, includes the theme",
  "description": "3 short sentences for the Amazon page",
  "keywords": ["7 Amazon search phrases buyers type"],
  "kicker": "short catchy line above the title, <= 45 chars",
  "pages": [{{"scene": "short scene with one main character doing something",
             "name": "that character's name, 1-3 words, like Baby Allosaurus",
             "fact": "one true, simple fun fact about it, <= 90 chars"}}, ... {n} pages, all different]}}
No brand names, licensed characters or celebrities."""


def plan(theme, age, n, model="gemma3:4b"):
    body = json.dumps({"model": model, "prompt": ASK.format(theme=theme, age=age, n=n), "format": "json", "stream": False})
    req = urllib.request.Request("http://localhost:11434/api/generate", body.encode(), {"Content-Type": "application/json"})
    p = json.loads(json.loads(urllib.request.urlopen(req, timeout=300).read())["response"])
    # scene, name and fact come together per page, so a name can never end up over another page's picture
    rows = [r for r in p.get("pages") or [] if isinstance(r, dict) and str(r.get("scene", "")).strip()][:n]
    subjects = [str(r["scene"]) for r in rows]
    if len(subjects) < n:  # small models undercount: pad with numbered variations rather than failing
        subjects += [f"{theme}, scene {i + 1}" for i in range(n - len(subjects))]
    return {"title": str(p.get("title") or f"{theme.title()} Coloring Book")[:200],
            "description": str(p.get("description") or ""),
            "keywords": [str(k) for k in (p.get("keywords") or [])][:7], "subjects": subjects[:n],
            "kicker": str(p.get("kicker") or "")[:60], "theme": theme,
            # names/facts may come back short: missing ones just leave that page without a header name or fact box
            "names": [str(r.get("name", ""))[:30] for r in rows], "facts": [str(r.get("fact", ""))[:120] for r in rows]}


def to_line_art(src, box_w, box_h):
    """Upscale to 300 dpi, then force pure black/white so lines print crisp and no gray shading survives."""
    img = Image.open(src).convert("L")
    scale = min(box_w / img.width, box_h / img.height)
    img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    return img.point(lambda v: 255 if v > 150 else 0).convert("1")


def black_ratio(img):
    return img.histogram()[0] / (img.width * img.height)  # mode "1": bucket 0 counts black pixels


HERE = pathlib.Path(__file__).resolve().parent
CF_MODEL = "@cf/black-forest-labs/flux-1-schnell"  # same Apache-2.0 model as the HF Space, ~15x more free images a day


def cloudflare(tmp):
    """Cloudflare Workers AI free tier (10,000 neurons/day). Needs CF_ACCOUNT_ID + CF_API_TOKEN (Workers AI permission)."""
    url = f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CF_ACCOUNT_ID']}/ai/run/{CF_MODEL}"

    def draw(prompt, w, h):  # returns 1024x1024; to_line_art / the cover fit it to the page
        req = urllib.request.Request(url, json.dumps({"prompt": prompt[:2048], "steps": 4}).encode(),
                                     {"Authorization": f"Bearer {os.environ['CF_API_TOKEN']}", "Content-Type": "application/json"})
        try:
            r = json.loads(urllib.request.urlopen(req, timeout=120).read())
        except urllib.error.HTTPError as e:  # 429 = daily free allowance used; anything else: let the next provider try
            body = e.read().decode(errors="replace")[:300]
            if e.code == 400 and "prompt" in body.lower():  # Cloudflare's own prompt check: treat like a filter block
                raise AppError(f"content filter (cloudflare): {body}")
            raise AppError(f"cloudflare {e.code}: {body}")
        path = tmp / "cf-last.jpg"
        path.write_bytes(base64.b64decode(r["result"]["image"]))
        return str(path)
    return draw


FREEFIELD = pathlib.Path(os.environ.get("FREEFIELD_DIR", pathlib.Path.home() / "freefield"))


def freefield_ready():
    env = FREEFIELD / ".env"
    return env.exists() and re.search(r"^COMFY_BASE_URL=https://(?!YOUR-WORKSPACE)\S+", env.read_text(), re.M) is not None


def freefield(tmp, app="z-image"):
    """Freefield (github.com/neuregex/freefield) on your Modal GPU: Z-Image Turbo (Apache-2.0), more realistic than
    FLUX-schnell. Paid from Modal's free monthly credits; the backend sleeps when idle."""
    def draw(prompt, w, h):  # z-image takes 768/1024/1280/1536 per side
        cmd = ["node", "--env-file-if-exists=.env", "--experimental-strip-types", "--disable-warning=ExperimentalWarning",
               "server/cli.ts", "app", app, "--set", f"prompt={prompt}", "--set", "width=1024",
               "--set", f"height={1280 if h > w else 1024}", "--out", str(tmp / "freefield")]
        r = subprocess.run(cmd, cwd=FREEFIELD, capture_output=True, text=True, timeout=1200)
        saved = re.findall(r"^saved (.+)$", r.stdout, re.M)
        if r.returncode or not saved:
            raise AppError(f"freefield: {(r.stderr or r.stdout).strip()[-300:]}")
        return saved[-1]
    return draw


def hf_space():
    client = Client(SPACE, token=os.environ.get("HF_TOKEN") or None, verbose=False)

    def draw(prompt, w, h):
        img, _ = client.predict(prompt=prompt, seed=0, randomize_seed=True, width=w, height=h,
                                num_inference_steps=4, api_name="/infer")
        return img
    return draw


def providers(tmp):
    cf = [cloudflare(tmp)] if os.environ.get("CF_ACCOUNT_ID") and os.environ.get("CF_API_TOKEN") else []
    ff = [freefield(tmp)] if freefield_ready() else []
    return ff + cf + [hf_space()]


def make_draw(chain):
    """Try image providers in order; one that runs out of quota or fails is dropped for the rest of the run.
    Content-filter blocks are re-raised: draw_all swaps in a gentler subject instead."""
    chain = list(chain)

    def draw(prompt, w, h):
        while True:
            try:
                return chain[0](prompt, w, h)
            except AppError as e:
                if "content filter" in str(e).lower() or len(chain) == 1:
                    raise
                print(f"  image provider stopped ({str(e)[:80]}), switching to the next one")
                chain.pop(0)
    return draw
BRANDS = ("disney", "pixar", "marvel", "pokemon", "pokémon", "bluey", "barbie", "minecraft", "roblox", "fortnite", "labubu",
          "kpop demon hunters", "paw patrol", "peppa", "sonic", "mario", "frozen", "hello kitty", "stitch", "spider-man")


def book_dir(theme, age):
    return HERE / "out" / "books" / re.sub(r"[^a-z0-9]+", "-", f"{theme}-{age}".lower()).strip("-")


def kdp_problems(book, page_count):
    """Amazon's form limits plus our brand blocklist; an empty list means the listing can go up."""
    errs = []
    if len(book["title"]) + len(book["subtitle"]) >= 200:
        errs.append("title + subtitle must be under 200 characters")
    if len(book["description"]) > 4000:
        errs.append("description over 4000 characters")
    if len(book["keywords"]) > 7 or any(len(k) > 50 for k in book["keywords"]):
        errs.append("KDP allows 7 keywords of up to 50 characters each")
    if page_count < 24:
        errs.append(f"{page_count} pages: KDP paperback minimum is 24")
    text = " ".join([book["title"], book["subtitle"], book["description"], *book["keywords"]]).lower()
    errs += [f"brand name '{b}' in listing: trademark takedown risk" for b in BRANDS if b in text]
    return errs


def kdp_form(book, a, page_count):
    kids = a.age == "kids"
    price = "9.99" if page_count >= 50 else "7.99"
    keywords = "\n".join(f"  {i}. {k}" for i, k in enumerate(book["keywords"], 1))
    problems = kdp_problems(book, page_count)
    return f"""KDP PAPERBACK FORM: copy each field in order (kdp.amazon.com > Bookshelf > + Create > Paperback)
CHECKS: {"OK" if not problems else "FIX BEFORE UPLOADING: " + "; ".join(problems)}
Also flip through every page in the Previewer (step 2) before publishing.

== 1. PAPERBACK DETAILS ==
Language: English
Book title: {book["title"]}
Subtitle: {book["subtitle"]}
Author: {a.author}
Description: {book["description"]}
Publishing rights: I own the copyright and I hold the necessary publishing rights
Sexually explicit content: No
Reading age: {"4 to 8" if kids else "13 to 18"}
Primary marketplace: Amazon.com
Categories: {"Children's Books > Activities, Crafts & Games > Coloring Books" if kids else "Teen & Young Adult > Art"}
Keywords (one per box):
{keywords}
Release: Release my book for sale now
> Save and Continue

== 2. PAPERBACK CONTENT ==
ISBN: Get a free KDP ISBN
Print options: Black & white interior, white paper | Trim size 8.5 x 11 in | Bleed: No bleed | Cover finish: Matte
Manuscript: upload interior.pdf   ({page_count} pages)
Book cover: "Upload a cover you already have" > upload cover.pdf (designed full wrap, exact size; preview: cover-preview.jpg)
AI-generated content: Yes. Images: AI-generated. Text: AI-assisted (pick the options that match how much you edited)
> Launch Previewer > check every page, and that every fun fact is true (AI-written: fix wrong ones in listing.json and re-run) > Approve > Save and Continue

== 3. RIGHTS & PRICING ==
Territories: All territories (worldwide rights)
Primary marketplace: Amazon.com
List price (USD): {price}   (check the printing cost KDP shows; $9.99+ earns 60%, below earns 50%)
Other marketplaces: let KDP convert from USD
Expanded Distribution: off
> Publish Your Paperback Book   (Amazon reviews it, usually within 72 hours)
"""


def make_book(theme, age, pages, author):
    """Draw, assemble and package one book. True when finished; False when the free GPU quota stopped it (resumable)."""
    a = types.SimpleNamespace(theme=theme, age=age, pages=pages, author=author)
    out = book_dir(theme, age)
    out.mkdir(parents=True, exist_ok=True)
    plan_file = out / "listing.json"
    if not plan_file.exists():
        plan_file.write_text(json.dumps(plan(theme, age, pages), indent=2))
    book = json.loads(plan_file.read_text())
    # subtitle built from real numbers: an LLM-written page count was wrong, and a false listing breaks KDP rules
    book.setdefault("theme", theme)
    book["subtitle"] = f"{pages} Original Coloring Pages for " + ("Kids Ages 4-8" if age == "kids" else "Teens")
    plan_file.write_text(json.dumps(book, indent=2))

    draw = make_draw(providers(out))

    try:
        draw_all(book, out, a, draw, *layout.art_box())
    except AppError as e:  # free GPU quota; finished pages are kept on disk
        done = len(list(out.glob("page-*.png")))
        print(f"{theme}: stopped at {done}/{len(book['subjects'])} pages: {e}\n"
              "Set HF_TOKEN (free account at huggingface.co/settings/tokens) or wait, then re-run to resume.")
        return False

    arts = [Image.open(out / f"page-{i + 1:02d}.png") for i in range(len(book["subjects"]))]
    pdf_pages = layout.interior(book, arts, age)
    pdf_pages[0].save(out / "interior.pdf", save_all=True, append_images=pdf_pages[1:], resolution=300)
    cover.build(out, author, "4-8" if age == "kids" else "13+", len(pdf_pages))  # spine width follows the page count
    (out / "KDP-FORM.txt").write_text(kdp_form(book, a, len(pdf_pages)))
    print(f"done: {out}  (interior.pdf {len(pdf_pages)} pages, cover.pdf, KDP-FORM.txt)")
    return True


def read_queue(path):
    """queue.txt lines: theme | kids|teens | designs   (# comments and blank lines ignored)"""
    rows = []
    for line in pathlib.Path(path).read_text().splitlines():
        line = line.split("#")[0].strip()
        if line:
            theme, age, pages = [x.strip() for x in line.split("|")]
            if age not in STYLE or int(pages) < 12:
                raise SystemExit(f"bad queue line: {line!r} (age kids|teens, designs >= 12)")
            rows.append((theme, age, int(pages)))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("theme", nargs="?")
    ap.add_argument("--age", choices=STYLE, default="kids")
    ap.add_argument("--pages", type=int, default=24, help="designs; each gets a blank back, so the book has 2x+2 pages")
    ap.add_argument("--author", default="Pip Studio")
    ap.add_argument("--queue", help="queue.txt: make every unfinished book in order until the free quota runs out")
    a = ap.parse_args()
    if a.queue:
        for theme, age, pages in read_queue(a.queue):
            if (book_dir(theme, age) / "KDP-FORM.txt").exists():
                continue  # finished earlier
            if not make_book(theme, age, pages, a.author):
                break  # quota used up for today: the next run resumes here
        return
    if not a.theme:
        ap.error("give a theme or --queue")
    if a.pages < 12:
        raise SystemExit("KDP needs >= 24 pages: use --pages 12 or more")
    if not make_book(a.theme, a.age, a.pages, a.author):
        raise SystemExit(1)


def cover_prompt(theme, age):
    # the words "book" or "cover" make FLUX letter a fake title that clashes with ours: describe a picture only
    look = "friendly, bright and colorful" if age == "kids" else "epic and dramatic"
    return (f"Photorealistic {look} image of {theme}, two or three of them in the lower half, true to life detail, "
            "natural cinematic lighting, vivid colors, simple open sky in the upper third, "
            "picture only, no words, no lettering, no signs, no logos")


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
                subject = f"a calm, friendly {a.theme} resting in a peaceful natural setting"
                book["subjects"][i] = subject  # keep listing.json in step with what the page actually shows
                for k in ("names", "facts"):  # the old name/fact no longer match this page's picture
                    if i < len(book.get(k) or []):
                        book[k][i] = ""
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
        src = draw(cover_prompt(a.theme, a.age), 1024, 1312)
        Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS).save(cover)



if __name__ == "__main__":
    main()
