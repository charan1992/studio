# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow", "gradio_client"]
# ///
"""Second pass on finished books before publishing: keyword titles, checked facts, illustrated covers, redrawn weak
pages, and a launch kit (launch/: pin images, free sample PDF, post captions).

  uv run polish.py            # all books in EDITS; safe to re-run (finished pictures are kept)
Needs CF_ACCOUNT_ID + CF_API_TOKEN or HF_TOKEN for the pictures.
"""
import json, types

from PIL import Image, ImageDraw, ImageFont, ImageOps

import cover, layout
import themebook as tb

KID_COVER = ("Cheerful children's picture-book cartoon illustration of {}, big friendly eyes, bold clean dark outlines, "
             "flat bright saturated colors, simple sunny background, picture only, no words, no lettering, no signs, no logos")
AXOLOTL = ("a cute axolotl salamander with a wide round smiling head, exactly three feathery gills on each side of the head, "
           "smooth skin without scales or spikes, four short legs and a long finned tail, {}")


def facts(text):
    """'Name: fact' lines -> [(name, fact)]."""
    return [tuple(x.strip() for x in line.split(":", 1)) for line in text.strip().splitlines()]


EDITS = {
    "realistic-axolotls-kids": {
        "title": "Axolotl Coloring Book", "noun": "Cute Axolotls",
        "cover": "three happy pink axolotls with feathery gills swimming together among water plants",
        "keywords": ["axolotl coloring book for kids", "axolotl gifts for girls and boys", "cute axolotl activity book",
                     "coloring book ages 4-8 animals", "ocean and pond animals coloring", "stocking stuffer axolotl",
                     "axolotl lovers gift"],
        "redraw": {i: AXOLOTL.format(s) for i, s in zip(range(6, 26), [
            "waving hello beside water plants", "sitting on a smooth pebble", "blowing big bubbles", "playing with a small ball",
            "sleeping on a lily leaf", "standing next to a small round rock, plain white background", "next to a spiral seashell, plain white background", "holding a flower",
            "wearing a party hat next to a cupcake", "reading a book underwater", "with a tiny baby axolotl", "chasing a little fish",
            "resting under a water lily", "building a tower of pebbles", "wearing a crown", "looking at a snail",
            "floating on its back", "exploring a sunken teapot", "beside a treasure chest", "hugging a heart"])},
        "facts": dict(zip(range(6, 26), facts("""
Luna: An axolotl's mouth shape makes it look like it is smiling.
Pebble: The name axolotl comes from the Aztec language, Nahuatl.
Bubbles: Axolotls have lungs and sometimes gulp air at the surface.
Scout: Wild axolotls live only near Mexico City.
Lily: Axolotls usually keep their young shape all their lives.
Nook: Axolotls are salamanders, not fish.
Shelly: Many axolotls grow to about 9 inches long.
Posy: Pink axolotls are common as pets but rare in the wild.
Sprinkles: Some axolotls can live for more than 10 years.
Paige: Axolotls have no eyelids.
Button: A female axolotl can lay hundreds of eggs.
Dash: Axolotls suck food into their mouths.
Misty: Axolotls like cool water.
Stack: Axolotls have four toes on each front foot.
King Axl: Axolotls have five toes on each back foot.
Sunny: Axolotl eggs hatch in about two weeks.
Floaty: A fin runs along an axolotl's back and tail.
Teapot: Axolotls can sense movement in the water.
Goldie: Wild axolotls are usually dark brown.
Heart: Axolotls can even repair parts of their own heart."""))),
    },
    "realistic-capybaras-kids": {
        "title": "Capybara Coloring Book", "noun": "Calm Capybaras",
        "cover": "a happy capybara relaxing in a warm pond with an orange fruit on its head and two baby capybaras",
        "keywords": ["capybara coloring book for kids", "capybara gifts for girls and boys", "capybara activity book",
                     "coloring book ages 4-8 animals", "cute animal coloring book", "stocking stuffer capybara",
                     "capybara lovers gift"],
        "facts": {6: ("Sleepy Sam", "Capybaras often rest in water or mud when the day is hot."),
                  8: ("Tiny Bud", "Baby capybaras are born with their eyes open."),
                  13: ("Wetland Wonders", "A big capybara can eat several pounds of grass a day."),
                  17: ("Bird Watchers", "A capybara's eyes, ears and nose sit high on its head."),
                  20: ("Starry Sue", "Capybaras are busiest around dawn and dusk."),
                  21: ("Log Playmates", "Capybaras have almost no tail at all."),
                  22: ("Plant Patty", "A capybara's thin, rough fur dries quickly.")},
    },
    "realistic-dinosaurs-kids": {
        "title": "Realistic Dinosaur Coloring Book", "noun": "Dinosaurs",
        "cover": "a friendly green T-rex, a triceratops and a long-necked brachiosaurus in a prehistoric valley",
        "keywords": ["dinosaur coloring book for kids ages 4-8", "realistic dinosaur coloring book", "dinosaur gifts for boys",
                     "dinosaur facts book for kids", "t rex coloring book", "stocking stuffer dinosaur",
                     "paleontology activity book"],
        "facts": {1: ("Quiet Day", "Scientists learn about dinosaurs from fossils."),
                  5: ("Para", "A Parasaurolophus crest probably helped it make loud calls."),
                  6: ("Rexy", "T. rex had one of the strongest bites of any land animal."),
                  7: ("Rappy", "Oviraptor means egg thief, but it was likely guarding its own eggs."),
                  9: ("Proto", "Protoceratops had a neck frill but no real horns."),
                  21: ("Resting Spot", "Birds are living dinosaurs."),
                  24: ("Para Two", "A long hollow crest may have worked like a trumpet.")},
    },
    "realistic-dragons-teens": {
        "title": "Dragon Coloring Book", "noun": "Fantasy Dragons",
        "cover": None,  # teens: painted, not cartoon
        "keywords": ["dragon coloring book for adults and teens", "fantasy coloring book dragons", "detailed dragon coloring pages",
                     "dragon lover gifts", "coloring book for teen boys", "stress relief coloring fantasy",
                     "mythical creatures coloring"],
        "redraw": {2: "a young winged dragon with horns perched on a mossy boulder, birds flying around",
                   7: "a winged dragon flying out of storm clouds, rain falling",
                   10: "a winged horned dragon curled on a sea cliff watching the sunset"},
        "facts": dict(zip(range(13, 31), facts("""
Thorn: Dragon lore says a wing can be read like a fingerprint.
Twinhorn: In many tales, dragons that hunt in pairs are the hardest to fool.
Crownscale: Old stories give the eldest dragon the longest horns.
Cinder: Legends say young dragons learn by copying their elders.
Sable: In folklore, a dragon's stare can freeze a knight mid-step.
Hydrin: The Hydra of Greek myth grew new heads when one was cut off.
Blossom: In East Asian tradition, dragons are linked with water and rain.
Kestrel: The word dragon comes from the Greek word drakon.
Ironhide: Saint George and the dragon is one of Europe's best known legends.
Frost: The wyvern of heraldry has two legs and two wings.
Vale: A red dragon flies on the flag of Wales.
Juniper: Norse myth tells of Fafnir, who turned into a dragon to guard gold.
Rook: Many Chinese dragons are drawn without wings.
Ashen: The Norse serpent Jormungandr was said to circle the world.
Quill: Medieval bestiaries listed dragons alongside real animals.
Onyx: The Year of the Dragon returns every 12 years in the Chinese zodiac.
Tempest: Quetzalcoatl was a feathered serpent of Aztec myth.
Elder: Stories of dragons appear on nearly every continent."""))),
    },
    "realistic-trucks-and-construction-vehicles-kids": {
        "title": "Trucks and Construction Coloring Book", "noun": "Trucks and Diggers",
        "cover": "a smiling yellow excavator and a smiling red dump truck side by side on a building site, only these two vehicles",
        "keywords": ["truck coloring book for kids ages 4-8", "construction vehicles coloring book", "excavator and digger coloring",
                     "gifts for boys who love trucks", "dump truck activity book", "stocking stuffer for boys",
                     "construction site book for kids"],
        "facts": {2: ("Convoy", "Building sites need many kinds of trucks working together.")},
    },
}


def description(book, n, kids, has_names):
    lead = f"{n} {book['noun'].lower()} to color, one on each large 8.5 x 11 inch page."
    extra = " Every page has a name and a short " + ("fun fact to read together." if kids else "piece of dragon lore.") if has_names else ""
    who = ("Clear outlines and open spaces suit ages 4 to 8." if kids else "Detailed line work for teens and adults.")
    return (f"{lead}{extra} {who} Pages are printed on one side only, which helps stop markers bleeding through, "
            "and the book ends with a certificate for the finished artist. Illustrations were made with AI tools.")


def pin(cover_img, pages, headline, path):
    """1000x1500 Pinterest image: the real cover plus two real pages."""
    img = Image.new("RGB", (1000, 1500), (250, 236, 190))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(cover.FONT, 58)
    for k, line in enumerate(cover.wrap_px(d, headline, f, 920)[:2]):
        d.text((500, 45 + k * 68), line, font=f, fill=cover.INK, anchor="mt")
    img.paste(ImageOps.fit(cover_img, (600, 776)), (200, 200))
    for k, page in enumerate(pages[:2]):
        img.paste(ImageOps.contain(Image.open(page).convert("RGB"), (440, 470)), (40 + k * 480, 1005))
    img.save(path, quality=90)


def launch_kit(out, book, pages):
    kit = out / "launch"
    kit.mkdir(exist_ok=True)
    art = Image.open(out / "cover-preview.jpg").convert("RGB")
    pin(art, pages[0:2], f"{len(pages)} {book['noun']} to Color", kit / "pin-1.jpg")
    pin(art, pages[2:4], "A screen-free gift they can finish", kit / "pin-2.jpg")
    sample = [Image.open(p).convert("L") for p in pages[:3]]
    sample[0].save(kit / "free-samples.pdf", save_all=True, append_images=sample[1:], resolution=300)
    tag = "#coloringbook #" + book["noun"].split()[-1].lower()
    (kit / "posts.txt").write_text(f"""Replace LINK with the book's Amazon link once it is live.

PINTEREST (pin-1.jpg, pin-2.jpg; link: LINK)
Title: {book['title']}: {len(pages)} pages
Text: {len(pages)} {book['noun'].lower()} to color, single-sided 8.5 x 11 pages. {tag}

INSTAGRAM / FACEBOOK PAGE
I made a coloring book: {book['title']}. {len(pages)} pages, one picture per sheet. Three free pages to print first, then the book: LINK
I used AI tools to draw it and checked every page. {tag}

PARENT OR HOBBY GROUPS (only where the group allows self-promotion)
Free printable: three {book['noun'].lower()} pages for a quiet afternoon. I made the book they come from, in case anyone wants more: LINK

AMAZON ADS (Sponsored Products, manual, about $5 a day; stop keywords that spend without selling)
{chr(10).join(book['keywords'])}

Never ask friends or family for reviews, and never trade reviews: Amazon removes them and can close the account.
""")


def polish(slug, edit):
    out = tb.HERE / "out" / "books" / slug
    book = json.loads((out / "listing.json").read_text())
    kids = slug.endswith("-kids")
    n = len(book["subjects"])
    names, lines = (list(book.get(k) or []) for k in ("names", "facts"))
    names += [""] * (n - len(names)); lines += [""] * (n - len(lines))
    for i, (name, fact) in edit.get("facts", {}).items():
        names[i - 1], lines[i - 1] = name, fact
    book.update(title=edit["title"], noun=edit["noun"], keywords=edit["keywords"], names=names, facts=lines,
                kicker=f"{n} {edit['noun']} to Color",
                subtitle=f"{n} {edit['noun']} to Color for " + ("Kids Ages 4-8" if kids else "Teens and Adults"))
    book["description"] = description(book, n, kids, all(names))
    done = set(book.get("redrawn") or [])
    for i, subject in edit.get("redraw", {}).items():
        if i not in done:  # first run only: drop the weak picture so it is drawn again
            book["subjects"][i - 1] = subject
            (out / f"page-{i:02d}.png").unlink(missing_ok=True)
    book["redrawn"] = sorted(done | set(edit.get("redraw", {})))
    (out / "listing.json").write_text(json.dumps(book, indent=2))

    draw = tb.make_draw(tb.providers(out))
    art_file = out / "cover-art.png"  # square art as the model returns it: the cover crops it, never stretches it
    if not art_file.exists():
        prompt = (KID_COVER.format(edit["cover"]) if edit["cover"] else
                  "Epic painted fantasy illustration of a majestic jewel-colored dragon spreading its wings over mountains, "
                  "rich saturated colors, dramatic light, picture only, no words, no lettering, no logos")
        Image.open(draw(prompt, 1024, 1024)).convert("RGB").save(art_file)
    Image.open(art_file).save(out / "cover-front.png")
    age = "kids" if kids else "teens"
    tb.draw_all(book, out, types.SimpleNamespace(age=age, theme=book["theme"]), draw, *layout.art_box())

    pages = [out / f"page-{i + 1:02d}.png" for i in range(n)]
    pdf_pages = layout.interior(book, [Image.open(p) for p in pages], age)
    pdf_pages[0].save(out / "interior.pdf", save_all=True, append_images=pdf_pages[1:], resolution=300)
    cover.build(out, "Pip Studio", "4-8" if kids else "13+", len(pdf_pages))
    form = tb.kdp_form(book, types.SimpleNamespace(age=age, author="Pip Studio"), len(pdf_pages))
    form = form.replace("List price (USD): 9.99", "List price (USD): 7.99  (launch price; raise to 9.99 after ~10 reviews)")
    (out / "KDP-FORM.txt").write_text(form)
    launch_kit(out, book, pages)
    print(f"polished {slug}: {form.splitlines()[1]}", flush=True)


if __name__ == "__main__":
    for slug, edit in EDITS.items():
        polish(slug, edit)
