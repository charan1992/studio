#!/usr/bin/env python3
"""Today's trends -> one original, realistic Short idea that no earlier video used.

  python3 trends.py ../1-youtube-shorts/used-ideas.txt      # prints one idea, logs it as used; exit 1 if none
Trends come from Google Trends' public daily feed (US, UK, India). They are only a seed: the local model writes a
new fictional story around the mood or topic of a trend, never about a real person, brand, game or news event.
"""
import difflib, json, pathlib, re, sys, urllib.request, xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from make import ask  # noqa: E402

GEOS = ("US", "GB", "IN")
PROMPT = """Today's top Google searches: {idea}
Pick the 3 searches whose topic or mood (a season, weather, a sport, a place, a feeling, an animal) can inspire an
original, believable, emotional 40-second fictional story about an animal, nature, or an ordinary made-up person.
Never use a real person, brand, team, game, film, politics, crime, war, death or disaster. Invent the story; do not
retell news. Return ONLY JSON: {{"ideas": [{{"trend": "the search it came from", "idea": "one line story premise"}}]}}{part}"""
UNSAFE = re.compile(r"\b(kill|killed|dead|death|died|shooting|shot|war|crash|murder|election|president|attack|"
                    r"suicide|cancer|abuse|terror|bomb|police)\w*\b", re.I)


def fetch_trends():
    titles = []
    for geo in GEOS:
        try:
            req = urllib.request.Request(f"https://trends.google.com/trending/rss?geo={geo}", headers={"User-Agent": "studio-trends/1.0"})
            root = ET.fromstring(urllib.request.urlopen(req, timeout=20).read())
            titles += [i.findtext("title").strip() for i in root.iter("item") if i.findtext("title")]
        except Exception as e:  # one feed down is fine; all down -> no trend idea today
            print(f"trends {geo}: {e}", file=sys.stderr)
    return list(dict.fromkeys(titles))[:40]


def pick(ideas, trends, used):
    """First idea that is safe, names no trend verbatim (real names/brands) and is not a near-copy of an old one."""
    for row in ideas:
        idea = str(row.get("idea", "") if isinstance(row, dict) else row).strip().strip('"')
        low = idea.lower()
        if not 15 <= len(idea) <= 200 or UNSAFE.search(idea):
            continue
        if any(len(t.split()) > 1 and t.lower() in low for t in trends):
            continue
        if any(difflib.SequenceMatcher(None, low, u.lower()).ratio() > 0.6 for u in used):
            continue
        return idea
    return None


def main():
    log = pathlib.Path(sys.argv[1])
    used = log.read_text().splitlines() if log.exists() else []
    trends = fetch_trends()
    if not trends:
        raise SystemExit(1)
    for _ in range(3):
        try:
            recent = ("\nAlready made, pick something different: " + " | ".join(used[-15:])) if used else ""
            idea = pick(ask("; ".join(trends), recent, template=PROMPT).get("ideas") or [], trends, used)
        except (json.JSONDecodeError, OSError, AttributeError):
            idea = None
        if idea:
            with log.open("a") as f:
                f.write(idea + "\n")
            print(idea)
            return
    raise SystemExit(1)


if __name__ == "__main__":
    main()
