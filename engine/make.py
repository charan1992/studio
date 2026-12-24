#!/usr/bin/env python3
"""Idea -> story -> voice -> Blender animation -> captions + music -> vertical short.

  cd 1-youtube-shorts && python3 ../engine/make.py --idea "a shy cloud who learns to rain"   # story by local Ollama
  python3 ../engine/make.py story.json --format long                                    # or bring your own story
Output: ./out/<slug>/final.mp4 and metadata.json (for upload.py), in the folder you run it from.
"""
import argparse, json, pathlib, re, shutil, subprocess, urllib.request

FPS = 24
SIZE = {"short": (1080, 1920), "long": (1920, 1080)}
MOODS = ("dawn", "day", "dusk", "night")
ACTIONS = ("idle", "jump", "walk", "spin")
BLENDER = shutil.which("blender") or "/Applications/Blender.app/Contents/MacOS/Blender"
HERE = pathlib.Path(__file__).resolve().parent
PIP = "a small round fluffy sky-blue creature with huge amber eyes, tiny arms, two little feet and a single curly tuft on top"

PROMPT = """Write an original, warm, funny 40-second story for a YouTube Short about: {idea}
The hero is Pip, a small round creature. Return ONLY JSON:
{{"title": "<= 60 chars, curiosity hook",
  "description": "2 sentences",
  "tags": ["5 to 8 tags"],
  "scenes": [{{"narration": "1-2 short sentences", "mood": "dawn|day|dusk|night", "action": "idle|jump|walk|spin"}}]}}
Use 4 to 6 scenes. {part}"""
# realistic look: no Pip; each person's fixed look is added to every shot they are named in, so the AI keeps them consistent
PROMPT_REAL = """Write an original, gripping 40-second fictional story for a realistic, cinematic YouTube Short about: {idea}
Return ONLY JSON:
{{"title": "<= 60 chars, curiosity hook",
  "description": "2 sentences",
  "tags": ["5 to 8 tags"],
  "characters": {{"First name": "how this character looks: species or age, sex, build, hair, colors, clothing"}},
  "scenes": [{{"narration": "1-2 short sentences", "visual": "one cinematic shot: who (by first name), doing what, where, light, camera angle"}}]}}
Use 5 to 7 scenes. Plan them like a film: open on a wide establishing shot, then mix medium shots and close-ups
(eyes, hands, small details), one clear action per shot, and end on an emotional close-up. {part}"""
# trend explainer: the brief carries the only facts allowed (Wikipedia summary + news headlines from the feed)
PROMPT_FACT = """Write a 35-second YouTube Short that explains why this is a top search today. Brief: {idea}
Return ONLY JSON:
{{"title": "<= 60 chars, honest curiosity hook that names the topic",
  "description": "2 sentences",
  "tags": ["5 to 8 tags"],
  "characters": {{}},
  "scenes": [{{"narration": "1-2 short sentences", "visual": "one cinematic shot of a place, object, crowd seen from behind, or detail; only what a camera sees (no sound, no effects), no recognizable real person, no text on screen"}}]}}
Use 5 to 6 scenes. Open with the question people are asking, then the facts in order of interest, end with one line on what to watch next.
Every sentence must carry a fact from the brief: no filler, no opinions, no 'fans will love it'. Use ONLY the facts in the brief: never add a number, date, score, name, quote or cause that is not there; if unsure, leave it out. {part}"""
PROMPT_SHOTS = """Each numbered line below is narration for one shot of a YouTube Short. For each line write one filmable shot:
a place, object, weather, a crowd seen from behind, or a close detail. Only what a camera sees: no sound, no effects, no
text on screen, no recognizable real person. Return ONLY JSON: {{"shots": ["one shot per line, same order"]}}{part}
{idea}"""
# blader/humanizer (MIT) rules, cut to what a narration needs: AI tells kill retention and read as mass-produced
HUMAN = (" Write like a person telling a friend: plain everyday words, short sentences, vary how sentences start, concrete"
         " details (a name, a sound, a smell). Never use dashes, 'not X but Y', lists of three, or words like delve,"
         " testament, tapestry, vibrant, journey, embark, symphony, whisper of, little did.")
TELLS = re.compile(r"\u2014|\u2013| -- |\b(delve|delves|testament|tapestry|vibrant|embark|embarked|symphony|"
                   r"little did|whisper of|in a world where|unbreakable bond|heartwarming|unwavering)\b|\bnot (just|only) [\w' ]{1,30}?,? but\b", re.I)
SHORT_PART = "First line must hook in 2 seconds. End with a twist or a laugh." + HUMAN
REAL_PART = "First line must hook in 2 seconds. Keep it believable; end with an emotional or surprising payoff, no jokes." + HUMAN
# a 4B model ignores "write 15 scenes" but reliably writes 4-6, so long episodes are written as 3 chained acts
ACTS = ("This is act 1 of 3 of a longer episode: hook in the first line, then set up what the hero wants.",
        "This is act 2 of 3: the hero tries to get it and fails in funny ways. Continue from: {so_far}",
        "This is act 3 of 3: a warm twist resolves it, end with a laugh. Continue from: {so_far}")


def run(*cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def ask(idea, part, model="gemma3:4b", template=PROMPT):
    body = json.dumps({"model": model, "prompt": template.format(idea=idea, part=part), "format": "json", "stream": False})
    req = urllib.request.Request("http://localhost:11434/api/generate", body.encode(), {"Content-Type": "application/json"})
    return json.loads(json.loads(urllib.request.urlopen(req, timeout=300).read())["response"])


def ai_tells(story):
    return TELLS.findall(" ".join([story["title"]] + [sc["narration"] for sc in story["scenes"]]))


def ask_valid(idea, part, tries=3, template=PROMPT):
    best = None
    for k in range(tries):  # a small model sometimes returns JSON with no usable scenes, or AI-sounding lines; ask again
        try:
            story = validate_story(ask(idea, part, template=template))
        except (ValueError, json.JSONDecodeError):
            if k == tries - 1 and best is None:
                raise
            continue
        if not ai_tells(story):
            return story
        best = best or story
    return best


def ungrounded(story, brief):
    """Names and numbers in the narration that the brief never mentioned (not counting a sentence's first word)."""
    low, bad = brief.lower(), []
    for sc in story["scenes"]:
        for sentence in re.split(r"(?<=[.!?])\s+", sc["narration"]):
            bad += [w for w in re.findall(r"\b[A-Z][\w'-]+|\d[\d,.]*", sentence)[(0 if sentence[:1].isdigit() else 1):]
                    if w.lower().rstrip(".,") not in low]
    return bad


def write_story(idea, fmt="short", look="cartoon"):
    if idea.startswith("FACTS about"):
        part = REAL_PART.replace("Keep it believable; end with an emotional or surprising payoff, no jokes.", "Calm, clear and factual.")
        best = None
        for _ in range(3):  # a small model sometimes skips the shots or invents names and numbers: ask again
            story = ask_valid(idea, part + " Keep a question from the brief a question; do not turn it into a claim.", template=PROMPT_FACT)
            if any(sc["visual"] == sc["narration"] for sc in story["scenes"]):  # the model skipped the shots: ask for just those
                try:
                    shots = ask("\n".join(f"{i + 1}. {sc['narration']}" for i, sc in enumerate(story["scenes"])), "", template=PROMPT_SHOTS).get("shots") or []
                    if len(shots) == len(story["scenes"]):
                        for sc, shot in zip(story["scenes"], shots):
                            sc["visual"] = re.sub(r"[*_#`]", "", str(shot)).strip()
                except (json.JSONDecodeError, OSError, AttributeError):
                    pass
            bad = [sc for sc in story["scenes"] if sc["visual"] == sc["narration"]] or ungrounded(story, idea)
            best = best or story
            if not bad:
                return dict(story, kind="explainer")
        return dict(best, kind="explainer")
    template = PROMPT_REAL if look != "cartoon" else PROMPT
    if fmt == "short":
        return ask_valid(idea, REAL_PART if look != "cartoon" else SHORT_PART, template=template)
    story = None
    for act in ACTS:
        so_far = " ".join(sc["narration"] for sc in story["scenes"]) if story else ""
        part = ask_valid(idea, act.format(so_far=so_far), template=template)
        story = part if story is None else dict(story, scenes=story["scenes"] + part["scenes"])
    return story


def characters(s):
    """{name: look} for every recurring person; an old single "character" line counts as the main one."""
    c = s.get("characters")
    out = {str(k).strip()[:40]: str(v).strip()[:300] for k, v in c.items() if str(k).strip() and str(v).strip()} if isinstance(c, dict) else {}
    if not out and str(s.get("character") or "").strip():
        out = {"": str(s["character"]).strip()[:300]}
    return dict(list(out.items())[:4])


def validate_story(s):
    """LLM output is untrusted: coerce it into a shape the renderer can't choke on."""
    scenes = [sc for sc in s.get("scenes") or [] if isinstance(sc, dict) and str(sc.get("narration", "")).strip()]
    if not scenes:
        raise ValueError("story has no scenes with narration")
    return {
        "title": str(s.get("title") or "Pip's little adventure")[:95],
        "description": str(s.get("description") or ""),
        "tags": [str(t) for t in (s.get("tags") or [])][:10],
        "characters": characters(s),
        "kind": "explainer" if s.get("kind") == "explainer" else "story",
        "scenes": [{
            "narration": re.sub(r"[*_#`]", "", str(sc["narration"])).strip(),  # LLM markdown would be spoken
            "mood": sc.get("mood") if sc.get("mood") in MOODS else MOODS[i % 4],
            "action": sc.get("action") if sc.get("action") in ACTIONS else ACTIONS[i % 4],
            "visual": re.sub(r"[*_#`]", "", str(sc.get("visual") or sc["narration"])).strip(),
        } for i, sc in enumerate(scenes[:16])],
    }


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:40] or "short"


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         check=True, capture_output=True, text=True).stdout
    return float(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story", nargs="?", help="story.json (skip to have Ollama write one)")
    ap.add_argument("--format", default="short", choices=["short", "long"], help="long = 16:9 episode for the animation channel")
    ap.add_argument("--idea", default="a tiny creature who is afraid of its own shadow")
    ap.add_argument("--voice", default="af_heart", help="Kokoro voice, e.g. af_heart, am_michael, bf_emma")
    ap.add_argument("--look", default="cartoon", choices=["cartoon", "realistic", "animated"],
                    help="cartoon = Pip in Blender; realistic/animated = free AI stills + motion (engine/realistic.py); animated = 3D film style")
    ap.add_argument("--story-only", action="store_true", help="write out/<slug>/story.json and stop (pictures made later)")
    a = ap.parse_args()

    story = validate_story(json.loads(pathlib.Path(a.story).read_text()) if a.story else write_story(a.idea, a.format, a.look))
    W, H = SIZE[a.format]
    out = pathlib.Path.cwd() / "out" / slug(story["title"])  # run from 1-youtube-shorts/ or 2-animation-channel/: output lands there
    if "Pip" in story["characters"]:
        story["characters"]["Pip"] = PIP  # the channel's hero looks the same in every episode
    out.mkdir(parents=True, exist_ok=True)
    (out / "story.json").write_text(json.dumps(story, indent=2))
    print("story:", story["title"])
    if a.story_only:
        print("story only:", out)
        return

    # 1. voice — Kokoro runs under uv (needs Python >= 3.10; this script stays on the system 3.9)
    (out / "render.json").write_text(json.dumps(story["scenes"]))
    subprocess.run(["uv", "run", "--quiet", str(HERE / "tts.py"), str(out / "render.json"), str(out), a.voice], check=True)
    for i, sc in enumerate(story["scenes"]):
        sc["seconds"] = duration(out / f"v{i}.wav") + 0.6
    (out / "render.json").write_text(json.dumps(story["scenes"]))
    print("voice done:", round(sum(s["seconds"] for s in story["scenes"]), 1), "s")

    # 2. pictures: Pip in headless Blender (PNG frames), or realistic AI shots (s<i>.mp4 with captions)
    if a.look != "cartoon":
        (out / "real.json").write_text(json.dumps({"style": a.look, "characters": story["characters"], "scenes": story["scenes"]}))
        subprocess.run(["uv", "run", "--quiet", str(HERE / "realistic.py"), str(out / "real.json"), str(out), a.format], check=True)
    else:
        subprocess.run([BLENDER, "-b", "--factory-startup", "-P", str(HERE / "blender_scene.py"), "--",
                        str(out / "render.json"), str(out), a.format], check=True, stdout=subprocess.DEVNULL)
    print("render done")

    # 3. per-scene clip: frames (caption already rendered in 3D) + voice
    clips = []
    for i, sc in enumerate(story["scenes"]):
        clip = out / f"c{i}.mp4"
        frames = ["-i", str(out / f"s{i}.mp4")] if a.look != "cartoon" else ["-framerate", str(FPS), "-i", str(out / f"s{i}" / "%04d.png")]
        run("ffmpeg", "-y", *frames, "-i", str(out / f"v{i}.wav"),
            "-vf", f"scale={W}:{H}:flags=lanczos", "-af", "apad", "-shortest",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-ar", "48000", str(clip))
        clips.append(clip)
    (out / "list.txt").write_text("".join(f"file '{c}'\n" for c in clips))
    run("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(out / "list.txt"), "-c", "copy", str(out / "story.mp4"))

    # 4. music bed — shortcut: a synthesized A-major pad (royalty-free by construction); upgrade to MusicGen.
    total = duration(out / "story.mp4")
    pad = ("0.06*sin(2*PI*220*t)*(0.7+0.3*sin(2*PI*0.25*t))+0.04*sin(2*PI*277.18*t)"
           "+0.04*sin(2*PI*329.63*t)*(0.7+0.3*sin(2*PI*0.17*t))+0.03*sin(2*PI*110*t)")
    run("ffmpeg", "-y", "-i", str(out / "story.mp4"), "-f", "lavfi", "-i", f"aevalsrc='{pad}':s=48000:d={total}",
        "-filter_complex", f"[1]afade=t=in:d=1,afade=t=out:st={max(total - 2, 0)}:d=2[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        str(out / "final.mp4"))

    meta = {
        "title": story["title"] + (" #shorts" if a.format == "short" else ""),
        "description": story["description"] + (("\n\nSummarised from public sources (Wikipedia and news headlines). Visuals are AI-made, not real footage."
                                                if story["kind"] == "explainer" else "\n\nA fictional story. Visuals made with AI.") if a.look != "cartoon" else
                                               "\n\nAnimated with AI-assisted tools. #animation") + (" #shorts" if a.format == "short" else ""),
        "tags": story["tags"],
        "madeForKids": False,  # board decides per channel; this is a legal (COPPA) declaration, not a style choice
    }
    (out / "metadata.json").write_text(json.dumps(meta, indent=2))
    clean(out)
    print("done:", out / "final.mp4", f"({total:.1f}s)")


def clean(out):
    """Keep only what people and later steps use: final.mp4, metadata.json, story.json (books are made from it)."""
    for f in out.iterdir():
        if f.is_dir() and re.fullmatch(r"s\d+", f.name):
            shutil.rmtree(f)  # rendered PNG frames
        elif re.fullmatch(r"c\d+\.mp4|s\d+\.mp4|still\d+\.jpg|cf-\d+\.jpg|v\d+\.(wav|aiff)|story\.mp4|list\.txt|render\.json|real\.json", f.name):
            f.unlink()


if __name__ == "__main__":
    main()
