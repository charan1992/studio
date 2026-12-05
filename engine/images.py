# /// script
# requires-python = ">=3.10"
# dependencies = ["gradio_client"]
# ///
"""Free AI image sources shared by the books and the videos, tried in order with automatic fallback.

  Freefield on Modal (only when deployed) -> Cloudflare Workers AI free tier -> Hugging Face FLUX.1-schnell Space.
Keys come from the environment: CF_ACCOUNT_ID, CF_API_TOKEN, HF_TOKEN (automation/daily.sh reads them from the Keychain).
"""
import base64, json, os, pathlib, re, subprocess, urllib.error, urllib.request

from gradio_client import Client
from gradio_client.exceptions import AppError

SPACE = "black-forest-labs/FLUX.1-schnell"
CF_MODEL = "@cf/black-forest-labs/flux-1-schnell"  # same Apache-2.0 model as the HF Space, ~15x more free images a day


def cloudflare(tmp):
    """Cloudflare Workers AI free tier (10,000 neurons/day). Needs CF_ACCOUNT_ID + CF_API_TOKEN (Workers AI permission)."""
    url = f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CF_ACCOUNT_ID']}/ai/run/{CF_MODEL}"

    def draw(prompt, w, h):  # returns 1024x1024; to_line_art / the cover fit it to the page
        req = urllib.request.Request(url, json.dumps({"prompt": prompt[:2048], "steps": 4}).encode(),
                                     {"Authorization": f"Bearer {os.environ['CF_API_TOKEN']}", "Content-Type": "application/json"})
        try:
            r = json.loads(urllib.request.urlopen(req, timeout=120).read())
        except urllib.error.HTTPError as e:  # 429 = daily free allowance used; anything else: let the next provider try
            body = e.read().decode(errors="replace")[:300]
            if e.code == 400 and "prompt" in body.lower():  # Cloudflare's own prompt check: treat like a filter block
                raise AppError(f"content filter (cloudflare): {body}")
            raise AppError(f"cloudflare {e.code}: {body}")
        path = tmp / f"cf-{len(list(tmp.glob('cf-*.jpg')))}.jpg"  # own file per image: callers may keep several
        path.write_bytes(base64.b64decode(r["result"]["image"]))
        return str(path)
    return draw


FREEFIELD = pathlib.Path(os.environ.get("FREEFIELD_DIR", pathlib.Path.home() / "freefield"))


def freefield_ready():
    env = FREEFIELD / ".env"
    return env.exists() and re.search(r"^COMFY_BASE_URL=https://(?!YOUR-WORKSPACE)\S+", env.read_text(), re.M) is not None


def freefield(tmp, app="z-image"):
    """Freefield (github.com/neuregex/freefield) on your Modal GPU: Z-Image Turbo (Apache-2.0), more realistic than
    FLUX-schnell. Paid from Modal's free monthly credits; the backend sleeps when idle."""
    def draw(prompt, w, h):  # z-image takes 768/1024/1280/1536 per side
        cmd = ["node", "--env-file-if-exists=.env", "--experimental-strip-types", "--disable-warning=ExperimentalWarning",
               "server/cli.ts", "app", app, "--set", f"prompt={prompt}", "--set", "width=1024",
               "--set", f"height={1280 if h > w else 1024}", "--out", str(tmp / "freefield")]
        r = subprocess.run(cmd, cwd=FREEFIELD, capture_output=True, text=True, timeout=1200)
        saved = re.findall(r"^saved (.+)$", r.stdout, re.M)
        if r.returncode or not saved:
            raise AppError(f"freefield: {(r.stderr or r.stdout).strip()[-300:]}")
        return saved[-1]
    return draw


def hf_space():
    client = Client(SPACE, token=os.environ.get("HF_TOKEN") or None, verbose=False)

    def draw(prompt, w, h):
        img, _ = client.predict(prompt=prompt, seed=0, randomize_seed=True, width=w, height=h,
                                num_inference_steps=4, api_name="/infer")
        return img
    return draw


def providers(tmp):
    cf = [cloudflare(tmp)] if os.environ.get("CF_ACCOUNT_ID") and os.environ.get("CF_API_TOKEN") else []
    ff = [freefield(tmp)] if freefield_ready() else []
    return ff + cf + [hf_space()]


def make_draw(chain):
    """Try image providers in order; one that runs out of quota or fails is dropped for the rest of the run.
    Content-filter blocks are re-raised: draw_all swaps in a gentler subject instead."""
    chain = list(chain)

    def draw(prompt, w, h):
        while True:
            try:
                return chain[0](prompt, w, h)
            except AppError as e:
                if "content filter" in str(e).lower() or len(chain) == 1:
                    raise
                print(f"  image provider stopped ({str(e)[:80]}), switching to the next one")
                chain.pop(0)
    return draw
