import higgsfield as h

seq = iter([{"request_id": "r1", "status_url": "S"}, {"status": "queued"}, {"status": "in_progress"},
            {"status": "completed", "video": {"url": "https://cdn/x.mp4"}}])
h.call = lambda url, body=None: next(seq)
assert h.generate("m", {}, poll=0) == "https://cdn/x.mp4"

h.call = lambda url, body=None: {"request_id": "r", "status_url": "S"} if body is not None else {"status": "nsfw"}
try:
    h.generate("m", {}, poll=0); raise AssertionError("nsfw not raised")
except RuntimeError:
    pass
print("ok")
