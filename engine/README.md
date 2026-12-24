# Engine: shared tools every business uses

```
idea ─► Ollama (story) ─► Kokoro (voice) ─► Blender (animation + captions) ─► ffmpeg (music, mix) ─► final.mp4 ─► YouTube (private)
```

## One-time setup
```bash
brew install ffmpeg uv && brew install --cask blender     # Ollama with: ollama pull gemma3:4b
cd engine && mkdir -p models && for f in kokoro-v1.0.onnx voices-v1.0.bin; do curl -L -o models/$f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; done
```

| Tool | Command (run from a business folder) |
|---|---|
| `make.py` video pipeline | `python3 ../engine/make.py --idea "Pip finds a door"` (`--format long` = 16:9 episode; `--voice am_michael` male, `bf_emma` British). Output lands in `./out/` |
| Realistic look | `--look realistic`: no Pip; a photoreal still per scene (`images.py`: Cloudflare, then Hugging Face), moved by free LTX-Video while its daily quota lasts, else a slow cinematic zoom or pan; big 3-word captions (`realistic.py`) |
| `freevideo.py` free AI clips (LTX-Video on free Hugging Face GPUs) | `uv run ../engine/freevideo.py "prompt" -o clip.mp4` · `--image pip.png` animates a picture |
| `higgsfield.py` paid AI clips (official API) | `HF_API_KEY_ID=... HF_API_KEY_SECRET=... python3 ../engine/higgsfield.py "prompt" -o clip.mp4` |
| `upload.py` YouTube upload, always **private** | `uv run ../engine/upload.py out/<title>` |

## Connect YouTube (once)
1. console.cloud.google.com → new project → enable **YouTube Data API v3**.
2. OAuth consent screen → External → add your Google account as a test user.
3. Credentials → OAuth client ID → **Desktop app** → save as `engine/client_secret.json`.
4. Once per channel, upload any finished video by hand and pick that channel in the browser:
   `uv run upload.py ../1-youtube-shorts/out/<title> motivation`, then `... ../2-animation-channel/out/<title> pip`, then `marketing`.
   This creates `engine/token-<channel>.json`; from then on the daily run uploads Shorts to `motivation` and episodes to `pip`.
   YouTube keeps uploads from a new, unaudited API project locked **private**: to publish them, request the API audit, or
   upload by hand in YouTube Studio.

Keep `client_secret.json` and `token.json` private (git ignores them). Tests: `python3 test_make.py`, `python3 test_higgsfield.py`, `uv run test_realistic.py`.
