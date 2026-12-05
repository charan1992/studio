# How to sell our coloring books on Amazon (KDP)

Amazon only lets the account owner publish, so steps 1–4 are yours. Everything else comes out of `themebook.py`.

## 0. Pick a theme that sells and is legal
- **Original themes only.** No Bluey, Pokémon, Disney, KPop Demon Hunters, Labubu or any brand. Amazon removes these books, and repeat takedowns ban the whole account.
- Themes with demand and room for new books (Dec 2026 research, verify on Amazon first):
  - Kids 4–8: **dinosaurs**, **trucks & construction**, **axolotls**, **capybaras**, **mermaids**, **unicorns**, **kawaii food**
  - Teens: **fantasy dragons**, cozy bold-and-easy scenes, sneakers and streetwear, cute monsters
  - Seasonal (publish 6–8 weeks early): Christmas, Halloween, Easter, Valentine's
- Quick check: search the theme on Amazon. If several of the top 10 have **under 100 ratings** and a Best Sellers Rank **under ~150,000**, there is demand without a wall of competition.

## 1. Make the book
```bash
export HF_TOKEN=hf_...     # free: huggingface.co → Settings → Access Tokens → "Read" token
uv run themebook.py "cute dinosaurs" --age kids --pages 30 --author "Your Pen Name"
```
You get `out/books/<theme>/interior.pdf`, `cover-front.png` and `listing.json` (title, description, 7 keywords). **Flip through every page** before uploading, and delete and re-run any page that's broken. AI sometimes draws extra legs or garbled shapes, and buyers' 1-star reviews kill a listing.

## 2. Open a KDP account (once)
kdp.amazon.com → sign in with an Amazon account → fill in the **tax interview** and **bank details**. You can publish under a pen name.

## 3. Create the paperback
Bookshelf → **+ Create** → **Paperback**:
1. **Details:** title, subtitle, author (pen name), description, all copied from `listing.json`. Primary audience: pick the age range.
2. **Keywords:** the 7 from `listing.json`.
3. **Categories:** Children's Books › Activities, Crafts & Games › Coloring Books (teens: Teen & Young Adult › Art).
4. **AI content:** KDP asks whether the book contains AI-generated content. Answer **yes, images**. It isn't shown to buyers, but lying about it risks the account.
5. **Content:** free KDP ISBN · black & white interior, white paper · trim **8.5 × 11 in** · **no bleed** · matte cover · upload `interior.pdf`.
6. **Cover:** **Cover Creator** → upload `cover-front.png` as the front image → add title and pen name in its layout. It builds the spine and back for you.
7. **Previewer:** check every page.

## 4. Price it
Royalty is a % of list price minus printing cost. Since June 2025 the rate on Amazon.com is **50% below $9.99 and 60% at $9.99 or more**. Printing cost is a fixed fee plus a per-page fee. KDP's pricing page shows the exact figure for your page count; check it there before setting a price.

| List price | Rate | Royalty before printing |
|---|---|---|
| $7.99 | 50% | $4.00 |
| $9.99 | 60% | $5.99 |

The jump to 60% at $9.99 is why many sellers price at **$9.99** with 40–60 pages, which justifies the price to parents. Start there.

## 5. Get it seen
- **Amazon Ads:** Sponsored Products, automatic targeting, about $5/day for 2 weeks, then keep only keywords that sell.
- **A flip-through Short:** run the pages through our video pipeline as a 20-second YouTube Short or TikTok with the Amazon link. That's free traffic.
- **Series:** if a book gets reviews, make volume 2 and a different age group of the same theme. Series sell each other.

## Rules that protect the account
- One theme, one honest listing: the page count and ages in the subtitle must match the book (`themebook.py` writes them from real numbers).
- KDP caps how many new titles you can create per day (it was 3 at last report). Quality beats volume anyway.
- No brand characters, no celebrity faces, no copied art styles of a named artist.
