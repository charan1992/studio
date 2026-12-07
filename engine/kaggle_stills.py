# /// script
# requires-python = ">=3.10"
# dependencies = ["gradio_client", "pillow"]
# ///
"""Overnight pictures on Kaggle's free GPU: no daily limit, but a job waits hours (once ~10 h) for a GPU.

  uv run kaggle_stills.py push <out/slug>    # sends the story's shot prompts; writes <out/slug>/kaggle.json
  uv run kaggle_stills.py pull <out dir>     # a finished job -> still<i>.jpg (1080x1920) in its folder, kaggle.json removed
One job at a time (one kernel, new version per push). The daily run pushes tomorrow's story after today's Short and
pulls before the next one; a job that failed or waited over 2 days is dropped, and Cloudflare/HF draw that story instead.
Needs KAGGLE_USERNAME + KAGGLE_API_TOKEN (daily.sh reads them from the Keychain) and a phone-verified Kaggle account.
"""
import json, os, pathlib, re, subprocess, sys, tempfile, time

from PIL import Image, ImageOps

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from realistic import SIZE, still_prompt  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
MAX_WAIT = 2 * 86400


def kaggle(*args):
    r = subprocess.run(["uvx", "--quiet", "--with", "six", "--from", "kaggle@latest", "kaggle", *args],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip()[-300:])
    return r.stdout


def kernel_id():
    return f"{os.environ['KAGGLE_USERNAME']}/studio-stills"


def job_code(prompts):
    code = (HERE / "kaggle_job.py").read_text()
    return code.replace("PROMPTS = []  # filled in by kaggle_stills.py", f"PROMPTS = {json.dumps(prompts)}")


def push(out):
    story = json.loads((out / "story.json").read_text())
    prompts = [still_prompt(sc, story.get("characters") or {}) for sc in story["scenes"]]
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "stills.py").write_text(job_code(prompts))
        (d / "kernel-metadata.json").write_text(json.dumps({
            "id": kernel_id(), "title": "studio stills", "code_file": "stills.py", "language": "python",
            "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
            "dataset_sources": [], "competition_sources": [], "kernel_sources": []}))
        kaggle("kernels", "push", "-p", str(d), "--accelerator", "NvidiaTeslaT4")
    (out / "kaggle.json").write_text(json.dumps({"kernel": kernel_id(), "pushed": time.time(), "n": len(prompts)}))
    print(f"queued {len(prompts)} pictures on Kaggle for {out.name}")


def status_word(text):
    m = re.search(r"(COMPLETE|ERROR|CANCEL\w*|RUNNING|QUEUED)", text)
    return m.group(1) if m else "UNKNOWN"


def fit_stills(src, out, n):
    """Kaggle's 576x1024 -> the Short's 1080x1920, named as realistic.py expects (it skips stills that exist)."""
    files = [src / f"still{i}.jpg" for i in range(n)]
    if not all(f.exists() for f in files):
        return False
    for i, f in enumerate(files):
        ImageOps.fit(Image.open(f).convert("RGB"), SIZE["short"], Image.LANCZOS).save(out / f"still{i}.jpg", quality=95)
    return True


def pull(root):
    for job in root.glob("*/kaggle.json"):
        out, meta = job.parent, json.loads(job.read_text())
        state = status_word(kaggle("kernels", "status", meta["kernel"]))
        print(f"Kaggle job for {out.name}: {state}")
        if state == "COMPLETE":
            with tempfile.TemporaryDirectory() as d:
                kaggle("kernels", "output", meta["kernel"], "-p", d)
                ok = fit_stills(pathlib.Path(d), out, meta["n"])
            print("  pictures in place" if ok else "  job finished without all pictures; Cloudflare/HF will draw them")
            job.unlink()
        elif state in ("ERROR", "CANCEL", "CANCELED", "CANCELLED") or time.time() - meta["pushed"] > MAX_WAIT:
            print("  dropped; Cloudflare/HF will draw this story")
            job.unlink()


if __name__ == "__main__":
    cmd, path = sys.argv[1], pathlib.Path(sys.argv[2]).resolve()
    push(path) if cmd == "push" else pull(path)
