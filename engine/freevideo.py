# /// script
# requires-python = ">=3.10"
# dependencies = ["gradio_client"]
# ///
"""FREE prompt (or image) -> video clip, via Lightricks' official LTX-Video Space on Hugging Face's free GPUs.

  uv run freevideo.py "Pip, a round orange creature, bounces through a snowy forest" -o clip.mp4
  uv run freevideo.py "Pip waves hello" --image pip.png -o wave.mp4
Optional: export HF_TOKEN=hf_...  (free Hugging Face account => bigger daily free GPU quota than anonymous).
Free Spaces can be busy, rate-limited or down; on failure, wait or use higgsfield.py (paid).
"""
import argparse, os, shutil

from gradio_client import Client, handle_file

SPACE = "Lightricks/ltx-video-distilled"
SIZE = {"9:16": (896, 512), "16:9": (512, 896), "1:1": (704, 704)}  # (height, width): multiples of 32, kept small to save free quota


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("-o", "--out", default="clip.mp4")
    ap.add_argument("--image", help="local image path: animates it (image-to-video)")
    ap.add_argument("--seconds", type=float, default=4)
    ap.add_argument("--aspect", default="9:16", choices=SIZE)
    a = ap.parse_args()
    h, w = SIZE[a.aspect]
    client = Client(SPACE, token=os.environ.get("HF_TOKEN") or None, verbose=False)
    video, seed = client.predict(
        prompt=a.prompt,
        negative_prompt="worst quality, inconsistent motion, blurry, jittery, distorted, text, watermark",
        input_image_filepath=handle_file(a.image) if a.image else None,
        input_video_filepath=None,
        height_ui=h, width_ui=w,
        mode="image-to-video" if a.image else "text-to-video",
        duration_ui=a.seconds, ui_frames_to_use=9, seed_ui=42, randomize_seed=True,
        ui_guidance_scale=1, improve_texture_flag=True,
        api_name="/image_to_video" if a.image else "/text_to_video",
    )
    shutil.copy(video["video"], a.out)
    print(f"saved: {a.out} (seed {seed})")


if __name__ == "__main__":
    main()
