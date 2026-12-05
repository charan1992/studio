# 10 · Audio bedtime stories

Calm narrated Pip stories for YouTube (audio + still image) and podcasts (Spotify for Creators, free hosting).

1. Make an episode: `cd ../2-animation-channel && python3 ../engine/make.py --format long --idea "Pip counts sleepy sheep"`
2. Audio only: `ffmpeg -i out/<title>/final.mp4 -vn -c:a copy ../10-audio-stories/<title>.m4a`
3. Upload to Spotify for Creators as a podcast episode; on YouTube, use a still Pip render as the picture.

Voice: Kokoro (`engine/tts.py`) is commercially licensed; pick a soft voice with `--voice`. Money comes from podcast ads/subscriptions once listeners grow, and from linking the picture books.
