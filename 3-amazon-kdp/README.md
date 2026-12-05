# 3 · Amazon KDP books

| Product | Command | Output |
|---|---|---|
| **Trending-theme coloring book** (main earner) | `uv run themebook.py "cute dinosaurs" --age kids --pages 25` | `out/books/<theme>/`: `interior.pdf`, `cover-front.png`, **`KDP-FORM.txt`** |
| Book queue (used by the daily run) | `uv run themebook.py --queue queue.txt` | every unfinished book in `queue.txt`, resumes tomorrow when the free quota runs out |
| Pip picture book (8.5×8.5) | `uv run book.py ../2-animation-channel/out/<title>/story.json` | `book/interior.pdf` |
| Pip coloring book | `uv run coloring.py ../2-animation-channel/out/<title>/story.json` | `coloring/interior.pdf` |

`KDP-FORM.txt` holds every Amazon form field in order, already checked against KDP limits and a brand-name blocklist. Upload takes about 5 minutes a book: **[SELLING.md](SELLING.md)**.

Add themes to `queue.txt` (`theme | kids|teens | designs`). Tests: `uv run test_themebook.py`, `uv run test_book.py`, `uv run test_print.py`.
