# /// script
# requires-python = ">=3.9"
# dependencies = ["google-api-python-client", "google-auth-oauthlib"]
# ///
"""Upload a finished short to YouTube as PRIVATE. A human reviews and publishes it in YouTube Studio.

  uv run upload.py out/<slug> [channel]      # channel: any short name, e.g. pip | motivation | marketing
Needs client_secret.json (see README). The first run opens a browser for the channel owner to sign in.
"""
import json, pathlib, sys

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

HERE = pathlib.Path(__file__).resolve().parent
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def creds(channel=""):
    token = HERE / (f"token-{channel}.json" if channel else "token.json")  # one sign-in per channel; secret, never commit
    c = Credentials.from_authorized_user_file(str(token), SCOPES) if token.exists() else None
    if c and c.expired and c.refresh_token:
        c.refresh(Request())
    if not c or not c.valid:
        c = InstalledAppFlow.from_client_secrets_file(str(HERE / "client_secret.json"), SCOPES).run_local_server(port=0)
    token.write_text(c.to_json())
    return c


def main(folder, channel=""):
    folder = pathlib.Path(folder)
    meta = json.loads((folder / "metadata.json").read_text())
    body = {
        "snippet": {"title": meta["title"][:100], "description": meta["description"][:5000],
                    "tags": meta["tags"], "categoryId": "1"},  # 1 = Film & Animation
        "status": {"privacyStatus": "private",  # deliberate: publishing stays a human decision
                   "selfDeclaredMadeForKids": meta["madeForKids"],
                   "containsSyntheticMedia": True},
    }
    yt = build("youtube", "v3", credentials=creds(channel))
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(str(folder / "final.mp4"), resumable=True))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    print("uploaded (private): https://studio.youtube.com/video/%s/edit" % resp["id"])


if __name__ == "__main__":
    main(*sys.argv[1:3])
