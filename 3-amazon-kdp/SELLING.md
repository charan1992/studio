# How to sell our coloring books on Amazon (KDP)

Amazon only lets the account owner publish, and KDP has no upload API (bots on seller accounts break Amazon's rules), so steps 2–3 are yours. Everything else comes out of `themebook.py` and the daily run.

## 0. Pick a theme that sells and is legal
- **Original themes only.** No Bluey, Pokémon, Disney, KPop Demon Hunters, Labubu or any brand. Amazon removes these books, and repeat takedowns ban the whole account.
- Themes with demand and room for new books (Dec 2026 research, verify on Amazon first):
  - Kids 4–8: **dinosaurs**, **trucks & construction**, **axolotls**, **capybaras**, **mermaids**, **unicorns**, **kawaii food**
  - Teens: **fantasy dragons**, cozy bold-and-easy scenes, sneakers and streetwear, cute monsters
  - Seasonal (publish 6–8 weeks early): Christmas, Halloween, Easter, Valentine's
- Quick check: search the theme on Amazon. If several of the top 10 have **under 100 ratings** and a Best Sellers Rank **under ~150,000**, there is demand without a wall of competition.

## 1. Make the book
```bash
uv run themebook.py "cute dinosaurs" --age kids --pages 30 --author "Your Pen Name"   # or let the daily run work through queue.txt
```
Output in `out/books/<theme>/`: `interior.pdf`, `cover-front.png` and **`KDP-FORM.txt`** (every form field, already checked). **Flip through every page** first and delete and re-run any broken one: AI sometimes draws extra legs or garbled shapes, and early 1-star reviews kill a listing.

## 2. Set up your KDP account (once, about 30 minutes)
1. **Account:** kdp.amazon.com → sign in with your Amazon account (or create one) → turn on two-step verification.
2. **Author/publisher info:** your legal name and address (the pen name goes on each book, not here).
3. **Tax interview:** Account → Tax information. As an individual outside the US you fill in **W-8BEN** inside the interview. Enter your country's tax ID; if your country has a tax treaty with the US (most EU countries do), the interview applies it, which usually lowers or removes the 30% US withholding on US sales.
4. **Getting paid:** add your bank account (IBAN). Amazon pays each marketplace about 60 days after the end of the month in which the sales happened.
5. **At home:** income from KDP is taxable where you live. Register the side business with your local tax office from the first sale.

## 3. Upload a book (about 5 minutes, with KDP-FORM.txt open beside you)
Bookshelf → **+ Create** → **Paperback**, then copy the fields in order:
1. **Details:** title, subtitle, author, description, reading age, categories, 7 keywords → *Save and Continue*.
2. **Content:** free KDP ISBN · black & white, white paper · 8.5 × 11 in · no bleed · matte · upload `interior.pdf` · cover: *Upload a cover you already have* → `cover.pdf` (full wrap, made for you) · AI content: **yes** · *Launch Previewer* and check every page.
3. **Rights & pricing:** all territories · price from the form (check the printing cost KDP shows) → **Publish**.

Amazon reviews each book, usually within 72 hours, then it goes live worldwide.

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
