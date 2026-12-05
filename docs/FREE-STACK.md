# Free replacements for a paid video-production stack

What each paid tool is replaced with, and **whether you may sell what it makes**. The license column matters: a "free" model with a non-commercial license can get your channel or books taken down. Licenses change: re-check a project's LICENSE file before building a business on it.

✅ commercial use OK · ⚠️ conditions · ❌ non-commercial (don't sell output) · ★ already in this repo (`engine/`, `3-amazon-kdp/`)

## Free LLM APIs (scripts, stories, titles, listings)
| Repo / service | What it is |
|---|---|
| [cheahjs/free-llm-api-resources](https://github.com/cheahjs/free-llm-api-resources) | The main curated list: providers with ongoing free tiers vs one-time trial credits |
| [mnfst/awesome-free-llm-apis](https://github.com/mnfst/awesome-free-llm-apis) | Permanent free tiers only |
| [open-free-llm-api/awesome-freellm-apis](https://github.com/open-free-llm-api/awesome-freellm-apis) | Large list refreshed from freellm.net |
| [tashfeenahmed/freellmapi](https://github.com/tashfeenahmed/freellmapi) | Gateway: many free providers behind **one OpenAI-compatible endpoint** |
| Ollama ★ | Runs models on your Mac, no limits, no internet (`gemma3:4b` today) |

Free tiers have rate limits and can log your prompts. Never send customer data or secrets through them.

## Video, image, voice, music
| Paid tool | Free replacement | License |
|---|---|---|
| Premiere / Final Cut | **DaVinci Resolve** (free edition, installed), Kdenlive, Shotcut | ✅ |
| After Effects / programmatic edits | **ffmpeg** ★, MoviePy (MIT), Remotion (React video) | ✅ · ⚠️ Remotion free only for individuals/small teams |
| Silence cutting / jump cuts | auto-editor | ✅ |
| 3D animation | **Blender** ★ (GPL: your renders are yours) | ✅ |
| Higgsfield / Runway / Kling | **LTX-Video** ★ (`freevideo.py`), **Wan 2.x** (Apache-2.0), ComfyUI (node UI for all of these) | ✅ Wan · ⚠️ LTX: check its open-weights license terms · ⚠️ HunyuanVideo: license excludes the **EU**, UK, South Korea |
| Midjourney | **FLUX.1-schnell** ★ (`themebook.py`), SDXL | ✅ · ❌ FLUX.1-**dev** is non-commercial |
| ElevenLabs voice | **Kokoro** ★ | ✅ Apache-2.0 · ❌ XTTS-v2 and F5-TTS weights are non-commercial · ⚠️ Edge-TTS is an unofficial use of Microsoft's service: avoid for business |
| Suno / Udio music | **ACE-Step** (full songs with vocals) | ✅ permissive · ❌ MusicGen weights non-commercial |
| Captions / transcripts | Whisper, whisper.cpp | ✅ MIT |
| Upscaling, background removal | Real-ESRGAN, rembg | ✅ |
| Automation (Zapier) | n8n self-hosted | ⚠️ fair-code: free for your own business use |

## Ready-made pipelines worth studying
| Repo | Use it for |
|---|---|
| MoneyPrinterTurbo | Topic → narrated stock-footage Short. Very popular; short-form only |
| [mutonby/openshorts](https://github.com/mutonby/openshorts) | MIT. Long video → clips, AI UGC-style ads from a product URL, thumbnails/titles |
| AI-Youtube-Shorts-Generator, ClippedAI | Free OpusClip alternatives: long video → 9:16 highlights with Whisper |
| gyoridavid/short-video-maker | Template Shorts from your B-roll · ⚠️ Elastic-2.0, not fully open source |

## What this machine can and can't run
This Mac (M1, 8 GB) runs Blender, ffmpeg, Kokoro, Whisper and small LLMs well. It **cannot** run Wan/LTX/FLUX locally at usable speed. Those run on Hugging Face's free GPUs (daily quota, free token gives more) or on rented GPUs (about €0.30–0.80/hour) once there is revenue.
