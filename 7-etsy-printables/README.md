# 7 · Etsy printables

The same coloring pages as the KDP books, sold as instant downloads. No printing, no shipping.

- **Automated:** the daily run packs every finished KDP book: `out/<book>/coloring-letter.pdf`, `coloring-a4.pdf`, `preview.jpg`, `listing.txt`.
- **By hand:** `uv run etsy_pack.py ../3-amazon-kdp/out/books/<book>`
- **You:** Etsy → Shop Manager → Listings → Add → Digital → upload the two PDFs and `preview.jpg`, paste from `listing.txt`. Disclose AI-assisted design where Etsy asks.

Tests: `uv run test_etsy_pack.py`.
