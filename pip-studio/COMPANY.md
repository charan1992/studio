# Studio plan — CEO memo to the board (2026-12-03)

## The call: one story engine, four outlets — shipped in order, not at once

Every outlet is fed by the same asset: **an original story with recurring characters (our IP)**.

| # | Outlet | What ships | Status |
|---|--------|-----------|--------|
| 1 | YouTube Shorts channel | 30–60 s animated story shorts | **Pipeline built today** (`make.py`) |
| 2 | Animation channel | 5–10 min episodes, same characters | Same pipeline, longer scripts — after #1 has 30 uploads |
| 3 | Amazon | KDP picture books + merch of the characters | After a character gets traction (proof people care) |
| 4 | Games | Small stylized games (Godot / Unreal, both free) on itch.io / Steam | Last — slowest, most expensive path |

Why this order: #1 costs $0 and tells us within ~60 days which stories and characters people watch. #2–#4 only invest in what #1 proved.

## The stack (all free, all local except upload)

| Job | Tool | Notes |
|-----|------|-------|
| Story + script | Ollama `gemma3:4b` (already on this Mac) | Swap for a bigger model any time |
| 3D animation | Blender 4.x, scripted headless (`blender_scene.py`) | Blender MCP is for interactive work; batch rendering needs plain Python |
| Voice | Kokoro (open-source, runs locally) | Swap narrators with `--voice` |
| Music | Generated pad (ffmpeg), royalty-free by construction | Upgrade: MusicGen local, or YouTube Audio Library |
| Edit / mix / captions | ffmpeg | DaVinci Resolve (installed) for hand-finished hero videos |
| Upload | YouTube Data API v3 (`upload.py`) | Uploads **private**; board flips to public |
| Research / trends | agent-reach, Apify free tier | Read-only |

## Things I will not do, and why

- **Reverse-engineer Higgsfield or any paid service to get it free.** It breaks their terms, gets accounts banned, and puts the channel's income at legal risk. We use free tiers as offered. Unreal Engine needs no tricks: it is free until $1M gross revenue (5% after).
- **Fully autonomous public uploads.** YouTube demonetizes "inauthentic / mass-produced" content and requires disclosure of realistic AI media. A 2-minute human review per video is what keeps the channel monetizable. The pipeline does everything up to "private upload"; a board member clicks Publish.
- **Use Apple's name or look-alike branding.** We take the *standard*: minimal, premium, one idea per frame. Not the brand.

## Honest quality bar

- Pixar / film quality: no. Pixar uses render farms and hundreds of artists per film. This Mac (M1, 8 GB) renders stylized low-poly animation. A **consistent, charming style** beats a failed attempt at realism, and it is what wins on Shorts.
- GTA-scale games: no. Those take ~1,000 people and $200M+. Small, polished games with our characters: yes.

## What the board needs to provide (only the founder can do these)

1. A Google account + YouTube channel, and an OAuth client file (`client_secret.json`) — steps are in `README.md`.
2. Review each private upload and publish the good ones.
3. Later: a KDP account for books (Amazon requires the owner's identity and tax info).

## First spend when revenue arrives

Rendering is the bottleneck. First money goes to cloud GPU hours (≈ $0.30–0.80/hr), not subscriptions.

## 60-day scorecard

- 3 shorts/week → ~25 shorts by day 60.
- Kill or keep each character by views-per-short and retention; double down on the top one.
- Gate to path #2: one character averaging clearly above the channel median.
