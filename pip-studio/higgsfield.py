#!/usr/bin/env python3
"""Prompt (or image) in, video file out, via Higgsfield's official API (docs.higgsfield.ai).

  export HF_API_KEY_ID=...  HF_API_KEY_SECRET=...      # from open.higgsfield.ai (paid credits, $5 minimum)
  python3 higgsfield.py "Pip, a round orange creature, bounces through a snowy forest" -o clip.mp4
  python3 higgsfield.py "Pip waves hello" --image https://.../pip.png -o wave.mp4

Each run spends API credits. Clips land as .mp4 you can drop into an edit or a make.py episode.
"""
import argparse, json, os, sys, time, urllib.request

API = "https://api.higgsfield.ai"
TEXT_MODEL = "kling-video/v3.0/pro/text-to-video"   # params: prompt, duration 3-15, aspect_ratio 16:9|9:16|1:1
IMAGE_MODEL = "wan/v2.6/image-to-video"             # params: prompt, image_url, duration 5|10|15, resolution
DONE, FAILED = "completed", ("failed", "nsfw", "canceled")


def call(url, body=None):
    auth = f"Key {os.environ['HF_API_KEY_ID']}:{os.environ['HF_API_KEY_SECRET']}"
    req = urllib.request.Request(url, json.dumps(body).encode() if body is not None else None,
                                 {"Authorization": auth, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def generate(model, args, poll=5, timeout=1800):
    job = call(f"{API}/{model}", args)
    print("queued:", job["request_id"], file=sys.stderr)
    end = time.time() + timeout
    while time.time() < end:
        st = call(job["status_url"])
        if st["status"] == DONE:
            return st["video"]["url"]
        if st["status"] in FAILED:
            raise RuntimeError(f"generation {st['status']}: {st}")
        time.sleep(poll)
    raise TimeoutError(f"still running after {timeout}s; request {job['request_id']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("-o", "--out", default="clip.mp4")
    ap.add_argument("--image", help="public image URL: animates it (image-to-video)")
    ap.add_argument("--duration", type=int, default=5)
    ap.add_argument("--aspect", default="9:16", choices=["9:16", "16:9", "1:1"])
    a = ap.parse_args()
    if not (os.environ.get("HF_API_KEY_ID") and os.environ.get("HF_API_KEY_SECRET")):
        sys.exit("set HF_API_KEY_ID and HF_API_KEY_SECRET (create a key at open.higgsfield.ai)")
    if a.image:
        url = generate(IMAGE_MODEL, {"prompt": a.prompt, "image_url": a.image, "duration": a.duration, "resolution": "1080p"})
    else:
        url = generate(TEXT_MODEL, {"prompt": a.prompt, "duration": a.duration, "aspect_ratio": a.aspect})
    urllib.request.urlretrieve(url, a.out)  # Higgsfield deletes outputs after expiry, so keep a local copy
    print("saved:", a.out)


if __name__ == "__main__":
    main()
