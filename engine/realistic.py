# /// script
# requires-python = ">=3.10"
# dependencies = ["gradio_client", "pillow"]
# ///
"""Realistic look for make.py: per scene a photoreal still (free FLUX), moved by free AI video (LTX-Video) while the
daily quota lasts, else by a slow cinematic zoom or pan; big word-by-word captions on top.

  uv run realistic.py out/<slug>/render.json out/<slug> short|long
Writes s<i>.mp4 per scene (silent, exactly the scene's length); make.py adds the voice and music.
"""
import json, os, pathlib, shutil, subprocess, sys

from gradio_client import Client, handle_file
from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from images import AppError, make_draw, providers  # noqa: E402

FPS = 24
SIZE = {"short": (1080, 1920), "long": (1920, 1080)}
LTX_SPACE = "Lightricks/ltx-video-distilled"
LTX_SIZE = {"short": (896, 512), "long": (512, 896)}  # (height, width), as freevideo.py
FONT = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
LOOK = ("photorealistic cinematic film still, natural light, shallow depth of field, 35mm lens, rich detail, "
        "true to life, no text, no letters, no watermark")
ANIMATED = ("3D animated family feature film still, appealing stylized characters with big expressive eyes, soft global "
            "illumination, rich warm color, cinematic composition, no text, no letters, no watermark")
MOVES = ("in", "out", "left", "right")


def run(*cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def still_prompt(scene, characters, look=LOOK):
    """Add the look of each person the shot names (else of the main one), so a daughter never gets her dad's face."""
    v = scene["visual"]
    named = {n: look for n, look in characters.items() if n and n.lower() in v.lower()}
    shown = named or dict(list(characters.items())[:1])
    who = "".join(f" {n or 'The main character'}: {look}." for n, look in shown.items())
    return f"{v}.{who} {look}"


def chunks(text, size=3):
    words = text.split()
    return [" ".join(words[i:i + size]) for i in range(0, len(words), size)]


def caption_times(parts, seconds, lead=0.15, tail=0.35):
    """Split the scene's spoken time over the caption chunks by their length: (start, end) per chunk."""
    span = max(seconds - lead - tail, 0.5)
    weights = [len(p) + 2 for p in parts]
    t, out = lead, []
    for w in weights:
        d = span * w / sum(weights)
        out.append((round(t, 3), round(t + d, 3)))
        t += d
    return out


def caption_png(text, size, path):
    w, h = size
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fs = int(w * (0.085 if h > w else 0.05))
    f = ImageFont.truetype(FONT, fs)
    t = text.upper()
    while d.textlength(t, font=f) > w * 0.86 and fs > 30:
        fs -= 4; f = ImageFont.truetype(FONT, fs)
    y = int(h * (0.70 if h > w else 0.82))  # lower third, clear of YouTube's own buttons
    d.text((w / 2, y), t, font=f, fill="white", anchor="mm", stroke_width=max(4, fs // 10), stroke_fill="black")
    img.save(path)


def kenburns(still, seconds, size, move, out):
    """Slow zoom or pan over the still. Scaled up first: zoompan on a small image jitters."""
    w, h = size
    n = max(1, round(seconds * FPS))
    big = f"scale={w * 3}:{h * 3}:force_original_aspect_ratio=increase,crop={w * 3}:{h * 3}"
    z = {"in": f"z='1+0.12*on/{n}'", "out": f"z='1.12-0.12*on/{n}'", "left": "z='1.12'", "right": "z='1.12'"}[move]
    x = {"left": f"x='(iw-iw/zoom)*(1-on/{n})'", "right": f"x='(iw-iw/zoom)*on/{n}'"}.get(move, "x='iw/2-(iw/zoom/2)'")
    run("ffmpeg", "-y", "-loop", "1", "-i", str(still), "-vf",
        f"{big},zoompan={z}:{x}:y='ih/2-(ih/zoom/2)':d={n}:s={w}x{h}:fps={FPS}",
        "-frames:v", str(n), "-c:v", "libx264", "-pix_fmt", "yuv420p", str(out))


class Motion:
    """Free AI video on Hugging Face (LTX-Video image-to-video). Turns itself off when the daily quota is gone."""
    def __init__(self, fmt):
        self.fmt, self.client = fmt, None

    def clip(self, still, prompt, seconds, out):
        if self.client is False:
            return False
        try:
            self.client = self.client or Client(LTX_SPACE, token=os.environ.get("HF_TOKEN") or None, verbose=False)
            h, w = LTX_SIZE[self.fmt]
            video, _ = self.client.predict(
                prompt=prompt, negative_prompt="worst quality, inconsistent motion, blurry, jittery, distorted, text, watermark",
                input_image_filepath=handle_file(str(still)), input_video_filepath=None, height_ui=h, width_ui=w,
                mode="image-to-video", duration_ui=min(seconds, 8), ui_frames_to_use=9, seed_ui=42, randomize_seed=True,
                ui_guidance_scale=1, improve_texture_flag=True, api_name="/image_to_video")
            shutil.copy(video["video"], out)
            return True
        except Exception as e:  # quota, busy Space, outage: fall back to Ken Burns for this and later scenes
            print(f"  AI motion off for the rest of this video ({str(e)[:90]})")
            self.client = False
            return False


def scene_video(i, sc, still, size, motion, out):
    w, h = size
    base = out / f"m{i}.mp4"
    if motion.clip(still, sc["visual"] + ", subtle natural motion, cinematic", sc["seconds"], base):
        src = ["-i", str(base)]
        fit = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={FPS},tpad=stop_mode=clone:stop_duration={sc['seconds']}"
    else:
        kenburns(still, sc["seconds"], size, MOVES[i % len(MOVES)], base)
        src, fit = ["-i", str(base)], "null"
    parts = chunks(sc["narration"])
    pngs = []
    for k, text in enumerate(parts):
        caption_png(text, size, out / f"cap{i}_{k}.png")
        pngs += ["-i", str(out / f"cap{i}_{k}.png")]
    graph, last = f"[0:v]{fit}[v0]", "v0"
    for k, (a, b) in enumerate(caption_times(parts, sc["seconds"])):
        graph += f";[{last}][{k + 1}:v]overlay=0:0:enable='between(t,{a},{b})'[v{k + 1}]"
        last = f"v{k + 1}"
    run("ffmpeg", "-y", *src, *pngs, "-filter_complex", graph, "-map", f"[{last}]", "-t", str(sc["seconds"]),
        "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p", str(out / f"s{i}.mp4"))
    for f in [base, *out.glob(f"cap{i}_*.png")]:
        f.unlink()


def main():
    scenes_file, out, fmt = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
    story = json.loads(scenes_file.read_text())
    scenes = story["scenes"]
    character = story.get("characters") or ({"": story["character"]} if story.get("character") else {})
    size = SIZE[fmt]
    draw = make_draw(providers(out))
    motion = Motion(fmt)
    for i, sc in enumerate(scenes):
        still = out / f"still{i}.jpg"
        if not still.exists():  # resume
            src = draw(still_prompt(sc, character, ANIMATED if story.get("style") == "animated" else LOOK), *(size if fmt == "long" else (768, 1344)))
            ImageOps.fit(Image.open(src).convert("RGB"), size, Image.LANCZOS).save(still, quality=95)
        scene_video(i, sc, still, size, motion, out)
        print(f"scene {i + 1}/{len(scenes)} done", flush=True)


if __name__ == "__main__":
    try:
        main()
    except AppError as e:
        raise SystemExit(f"no free images left today ({e}); re-run tomorrow to resume")
