# /// script
# requires-python = ">=3.10"
# dependencies = ["gradio_client", "pillow"]
# ///
"""uv run test_realistic.py: captions timing and one realistic scene clip, offline (no AI calls)."""
import pathlib, subprocess, tempfile

from PIL import Image

import realistic as r

parts = r.chunks("A small fox waited all winter for the river to thaw")
assert parts == ["A small fox", "waited all winter", "for the river", "to thaw"]
t = r.caption_times(parts, 4.0)
assert t[0][0] == 0.15 and abs(t[-1][1] - 3.65) < 0.01 and all(a < b for a, b in t)

out = pathlib.Path(tempfile.mkdtemp())
still = out / "still0.jpg"
Image.radial_gradient("L").resize((1080, 1920)).convert("RGB").save(still)
motion = r.Motion("short"); motion.client = False  # AI motion off: Ken Burns path
r.scene_video(0, {"narration": "A small fox waited all winter.", "visual": "a fox", "seconds": 2.5}, still, (1080, 1920), motion, out)
probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height:format=duration", "-of", "csv=p=0",
                        str(out / "s0.mp4")], capture_output=True, text=True).stdout.split()
assert probe[0] == "1080,1920" and abs(float(probe[1]) - 2.5) < 0.1, probe
assert not list(out.glob("cap0_*.png")) and not (out / "m0.mp4").exists()  # temp files cleaned
print("realistic ok")

cast = {"Liam": "a 32-year-old man, short brown hair", "Chloe": "an 8-year-old girl, blond pigtails"}
pr = r.still_prompt({"visual": "Chloe holds up a drawing"}, cast)
assert "Chloe: an 8-year-old girl" in pr and "Liam" not in pr, pr
assert "Liam:" in r.still_prompt({"visual": "a phone glows in the dark"}, cast)  # nobody named: main character
assert "The main character: x" in r.still_prompt({"visual": "a man"}, {"": "x"})  # old single-character stories
print("cast ok")
