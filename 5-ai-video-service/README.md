# 5 · AI video service for shops (Higgsfield-style)

Sell short product videos and ad packs to e-commerce stores and local businesses. Fastest path to income in `docs/BUSINESS-PLAN.md`.

**Make**
- Product photo → moving shot (free): `uv run ../engine/freevideo.py "slow 360 turn, studio light" --image product.jpg --aspect 9:16 -o ad1.mp4`
- Premium shots (paid credits, the client pays): `python3 ../engine/higgsfield.py "..." --image https://... -o ad2.mp4`
- Voice-over: `engine/tts.py` (Kokoro, commercial use OK). Edit: DaVinci Resolve (free) or ffmpeg.

**Sell**
1. Make 3 sample ads for real-looking but invented products; post them as your portfolio.
2. Pitch 20 shops a week: "4 vertical ads a month, €400–1,000".
3. Deliver in 9:16 and 1:1; get the client's written OK that they own the product photos you animate.

Rules: never animate people's faces without consent; label AI ads where the platform requires it.
