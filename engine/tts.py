# /// script
# requires-python = ">=3.10"
# dependencies = ["kokoro-onnx", "soundfile"]
# ///
"""Narrate scenes with Kokoro (free, local). Called by make.py:  uv run tts.py render.json outdir voice
Writes outdir/v<i>.wav per scene; loads the model once for all scenes."""
import json, pathlib, sys

import soundfile as sf
from kokoro_onnx import Kokoro

models = pathlib.Path(__file__).resolve().parent / "models"
scenes, out, voice = json.loads(pathlib.Path(sys.argv[1]).read_text()), pathlib.Path(sys.argv[2]), sys.argv[3]
k = Kokoro(str(models / "kokoro-v1.0.onnx"), str(models / "voices-v1.0.bin"))
for i, sc in enumerate(scenes):
    audio, rate = k.create(sc["narration"], voice=voice, speed=1.0, lang="en-us")
    sf.write(out / f"v{i}.wav", audio, rate)
