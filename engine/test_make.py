from make import validate_story, slug

s = validate_story({"title": "T", "scenes": [{"narration": " hi ", "mood": "lava", "action": "fly"},
                                             {"narration": ""}, "junk", {"narration": "*b*", "mood": "night"}]})
assert [x["narration"] for x in s["scenes"]] == ["hi", "b"]  # empty and non-dict scenes dropped
assert s["scenes"][0]["mood"] == "dawn" and s["scenes"][0]["action"] == "idle"  # unknown values replaced
assert s["scenes"][1]["mood"] == "night"
try:
    validate_story({"scenes": []})
    raise AssertionError("empty story accepted")
except ValueError:
    pass
assert slug("Pip & the Shadow!") == "pip-the-shadow"
print("ok")

# clean() keeps only final.mp4, metadata.json, story.json (and book folders)
import pathlib, tempfile
from make import clean
d = pathlib.Path(tempfile.mkdtemp())
for n in ["final.mp4", "metadata.json", "story.json", "c0.mp4", "c12.mp4", "v3.wav", "story.mp4", "list.txt", "render.json"]:
    (d / n).write_text("x")
(d / "s0").mkdir(); (d / "book").mkdir()
clean(d)
assert sorted(p.name for p in d.iterdir()) == ["book", "final.mp4", "metadata.json", "story.json"]
print("clean ok")
