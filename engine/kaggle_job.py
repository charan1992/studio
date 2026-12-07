# Runs ON Kaggle (free T4), not here: kaggle_stills.py fills in PROMPTS and pushes this file as a private script kernel.
# Z-Image Turbo at 576x1024 fits the T4's 15 GB with CPU offload (768x1344 ran out of memory); ~2.5 min a picture.
import subprocess, sys, time, torch

PROMPTS = []  # filled in by kaggle_stills.py
if not torch.cuda.is_available():
    raise SystemExit("NO GPU")
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "git+https://github.com/huggingface/diffusers",
                "transformers", "accelerate", "sentencepiece"], check=True)
from diffusers import ZImagePipeline  # noqa: E402

p = ZImagePipeline.from_pretrained("Tongyi-MAI/Z-Image-Turbo", torch_dtype=torch.bfloat16)
p.enable_model_cpu_offload(); p.vae.enable_tiling()
t = time.time()
for i, pr in enumerate(PROMPTS):
    p(prompt=pr, height=1024, width=576, num_inference_steps=9, guidance_scale=0.0,
      generator=torch.Generator("cuda").manual_seed(42 + i)).images[0].save(f"/kaggle/working/still{i}.jpg", quality=95)
    print("still", i, round(time.time() - t, 1), flush=True)
open("/kaggle/working/done.txt", "w").write(str(len(PROMPTS)))
