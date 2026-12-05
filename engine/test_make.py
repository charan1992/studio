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
