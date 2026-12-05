# Pip Studio — one story engine: Shorts, episodes, picture books

```
idea ─► Ollama (story JSON) ─► Kokoro (voice) ─► Blender (3D animation + captions) ─► ffmpeg (music, mix) ─► final.mp4 ─► YouTube (private)
```

## Make a short
```bash
python3 make.py --idea "Pip finds a door in a tree"
```
Or write a story yourself (see `story-example.json`) and run `python3 make.py story-example.json`.
Other narrators: `--voice am_michael` (male), `--voice bf_emma` (British). All Kokoro voices are free.
Output: `out/<title>/final.mp4` + `metadata.json`. About 15–25 min on an M1 (rendering is most of it).

Requires: `brew install ffmpeg uv`, `brew install --cask blender`, Ollama with `gemma3:4b`, and the voice model (one-time, 354 MB, kept out of git):
```bash
mkdir -p models && for f in kokoro-v1.0.onnx voices-v1.0.bin; do curl -L -o models/$f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; done
```

## Long episodes (animation channel)
```bash
python3 make.py --format long --idea "Pip tries to catch the moon"
```
16:9, 12–16 scenes, about 2–4 minutes.

## Amazon KDP picture book
```bash
uv run book.py out/<title>/story.json --author "Your Pen Name"
```
Writes `out/<title>/book/interior.pdf`: 8.5×8.5 in with bleed, 300 dpi, ≥ 24 pages (needs a long-format story). Make the cover in KDP Cover Creator from any illustration in `book/`. When you upload, KDP asks whether content is AI-generated: answer yes.

## Trending-theme coloring books (Amazon KDP) — best seller path
```bash
export HF_TOKEN=hf_...   # free Hugging Face token: more free GPU
uv run themebook.py "cute dinosaurs" --age kids --pages 30 --author "Your Pen Name"
```
Free AI line art (FLUX.1-schnell, commercial use allowed) → KDP-ready PDF, color front cover, listing text. **How to publish and price it: [SELLING.md](SELLING.md).**

## Pip coloring book (Amazon KDP) and stickers
```bash
uv run coloring.py out/<title>/story.json --author "Your Pen Name"   # 8.5x11 B&W interior, single-sided pages
uv run stickers.py                                                   # 12 die-cut PNGs in out/stickers/
```
KDP prints books only. Stickers go to print-on-demand sticker shops (Redbubble, Etsy printers).

## Free AI video clips (Higgsfield-style, $0)
```bash
uv run freevideo.py "Pip bounces through a snowy forest" -o clip.mp4          # text to video
uv run freevideo.py "Pip waves hello" --image out/<title>/book/s0/0001.png -o wave.mp4   # animate OUR Pip (on-model)
```
Runs Lightricks' official LTX-Video on Hugging Face's free GPUs (about 1 minute per 4 s clip). Optional `export HF_TOKEN=...` from a free Hugging Face account gives more daily quota. Use `--image` with a Pip render to keep the character consistent; text-only invents a new character every time.

Higgsfield's own free credits work on their website only: generate there and drop the downloads into your edit.

## Higgsfield clips (paid, optional)
```bash
export HF_API_KEY_ID=... HF_API_KEY_SECRET=...   # open.higgsfield.ai, pay-as-you-go
python3 higgsfield.py "Pip bounces through a snowy forest" -o clip.mp4
python3 higgsfield.py "Pip waves" --image https://example.com/pip.png -o wave.mp4
```
Uses the official API (docs.higgsfield.ai). The free website credits don't apply to the API. Every run costs credits.

## Upload (one-time setup by the channel owner)
1. console.cloud.google.com → new project → enable **YouTube Data API v3**.
2. OAuth consent screen → External → add your Google account as a test user.
3. Credentials → Create → OAuth client ID → **Desktop app** → download as `client_secret.json` into this folder.
4. `uv run upload.py out/<title>` → sign in once in the browser. The video lands **private** in YouTube Studio; review it and publish.

Unverified Google API projects can only upload private videos until the project passes Google's audit. That matches our review step.

## Files
- `make.py`: the pipeline · `blender_scene.py`: Pip, the set, the camera, the captions · `tts.py`: narration · `upload.py`: YouTube upload
- `book.py`: KDP interior · `freevideo.py`: free AI clips · `higgsfield.py`: paid AI clips
- `themebook.py`: trending-theme coloring books · `coloring.py`: Pip coloring book · `stickers.py`: die-cut sticker art · `SELLING.md`: Amazon guide
- Tests: `python3 test_make.py`, `python3 test_higgsfield.py`, `uv run test_book.py`, `uv run test_print.py`, `uv run test_themebook.py` · `COMPANY.md`: the strategy
- Keep `client_secret.json` and `token.json` private.
