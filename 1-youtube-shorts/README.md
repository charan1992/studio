# 1 · YouTube Shorts channel

Daily 25–40 s animated Pip stories, vertical 1080×1920, narrated, captioned, with music.

- **Automated:** every day the run follows Google's top searches (`engine/trends.py`, used ideas are logged in `used-ideas.txt`). Mon-Fri: a **fact explainer** on a top search ("why is X trending"), written only from Wikipedia's summary and the feed's news headlines, with shots of places and objects, no real faces; harm, crime, politics and private life are skipped. Sat-Sun: a fictional story seeded by a trend. No usable trend: the top line of `ideas.txt`. Stories follow blader/humanizer's rules (no dashes, stock AI words or "not X but Y") and are re-asked if they slip. The Short goes into `out/` and uploads **private**.
- **You:** add ideas to `ideas.txt`; review in YouTube Studio and press Publish (about 2 min a video). Human review keeps the channel monetizable: YouTube demonetizes mass-produced content.
- **By hand:** `python3 ../engine/make.py --look realistic --idea "a lost elephant calf finds her herd"` (the daily run uses `--look realistic`; drop it for the Pip cartoon)
- **Money:** Shorts ads pay cents per 1,000 views. The channel's job is audience: link the Pip books (business 3) and merch (9) in descriptions.
