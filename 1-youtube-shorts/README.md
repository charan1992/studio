# 1 · YouTube Shorts channel

Daily 25–40 s animated Pip stories, vertical 1080×1920, narrated, captioned, with music.

- **Automated:** on odd days the run writes a new story seeded by today's Google trends (`engine/trends.py`: never real people, brands or news; ideas used before are skipped and logged in `used-ideas.txt`); on even days it takes the top line of `ideas.txt`. Stories are written to blader/humanizer's rules (no dashes, stock AI words or "not X but Y") and re-asked if they slip. It makes the Short into `out/`, uploads it **private**.
- **You:** add ideas to `ideas.txt`; review in YouTube Studio and press Publish (about 2 min a video). Human review keeps the channel monetizable: YouTube demonetizes mass-produced content.
- **By hand:** `python3 ../engine/make.py --look realistic --idea "a lost elephant calf finds her herd"` (the daily run uses `--look realistic`; drop it for the Pip cartoon)
- **Money:** Shorts ads pay cents per 1,000 views. The channel's job is audience: link the Pip books (business 3) and merch (9) in descriptions.
