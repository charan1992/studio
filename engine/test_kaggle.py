# /// script
# requires-python = ">=3.10"
# dependencies = ["gradio_client", "pillow"]
# ///
"""uv run test_kaggle.py: Kaggle job building and picture fitting, offline (no Kaggle calls)."""
import pathlib, tempfile

from PIL import Image

import kaggle_stills as k

code = k.job_code(["a fox at dawn", 'she said "hi"'])
assert 'PROMPTS = ["a fox at dawn", "she said \\"hi\\""]' in code, code[:400]
compile(code, "stills.py", "exec")
assert k.status_word('x has status "KernelWorkerStatus.COMPLETE"') == "COMPLETE"
assert k.status_word('has status "KernelWorkerStatus.QUEUED"') == "QUEUED"
src, out = pathlib.Path(tempfile.mkdtemp()), pathlib.Path(tempfile.mkdtemp())
for i in range(2):
    Image.new("RGB", (576, 1024), "red").save(src / f"still{i}.jpg")
assert not k.fit_stills(src, out, 3)  # one missing: nothing half-done is used
assert k.fit_stills(src, out, 2) and Image.open(out / "still1.jpg").size == (1080, 1920)
print("kaggle ok")
