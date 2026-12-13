#!/usr/bin/env python3
"""Today's trends -> one original, realistic Short idea that no earlier video used.

  python3 trends.py ../1-youtube-shorts/used-ideas.txt      # prints one story idea, logs it as used; exit 1 if none
  python3 trends.py --explainer ../1-youtube-shorts/used-ideas.txt   # a fact explainer on a top search, facts from public sources
Trends come from Google Trends' public daily feed (US, UK, India). Story mode: only a seed, the local model writes a new
fictional story around the mood or topic. Explainer mode: the search itself is the subject, and the Short may only use
facts taken from Wikipedia's summary and the feed's own news headlines (nothing the model remembers), never about a
real person's life, crime, death, disaster or politics.
"""
import difflib, json, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request, xml.etree.ElementTree as ET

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


def fetch_items():
    """[(search, [news headlines])] from the three feeds, biggest searches first, repeats dropped."""
    items = {}
    for geo in GEOS:
        try:
            req = urllib.request.Request(f"https://trends.google.com/trending/rss?geo={geo}", headers={"User-Agent": "studio-trends/1.0"})
            root = ET.fromstring(urllib.request.urlopen(req, timeout=20).read())
            for i in root.iter("item"):
                t = (i.findtext("title") or "").strip()
                if t:
                    items.setdefault(t, []).extend(e.text.strip() for e in i.iter() if e.tag.endswith("news_item_title") and e.text)
        except Exception as e:  # one feed down is fine; all down -> no trend idea today
            print(f"trends {geo}: {e}", file=sys.stderr)
    return list(items.items())[:40]


def fetch_trends():
    return [t for t, _ in fetch_items()]


def wiki(title):
    """Wikipedia's first two sentences on a topic, or '' when there is no plain page for it."""
    try:
        url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(title.title().replace(" ", "_"))  # titles are case-sensitive
        d = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "studio-trends/1.0"}), timeout=20).read())
    except Exception:
        return ""
    return " ".join(re.split(r"(?<=[.!?])\s+", d["extract"])[:2]) if d.get("type") == "standard" and d.get("extract") else ""


# a real person may be explained from sources, but never through harm or private life
PRIVATE = re.compile(r"\b(arrest|charged|lawsuit|sued|trial|divorce|affair|scandal|rumou?r|leak|assault|abuse|rehab|"
                     r"feud|cheat|pregnan|breakup|split|fired|injur|surgery|illness|hospital)\w*\b", re.I)


def explainer_idea(items, used, wiki_fn=wiki):
    """First top search we can explain from sources alone (a Wikipedia summary and/or 2+ news headlines): safe, no harm
    or private life, not covered before. -> a one-line brief holding the only facts the Short may use."""
    for title, heads in items:
        heads = list(dict.fromkeys(heads))[:3]
        blob = " ".join([title] + heads)
        if not title.isascii() or UNSAFE.search(blob) or PRIVATE.search(blob) or any(title.lower() in u.lower() for u in used):
            continue
        facts = ([s] if (s := wiki_fn(title)) else []) + heads
        if len(facts) >= 2:
            return f"FACTS about '{title}', a top Google search today. Use ONLY these facts: " + " | ".join(facts)
    return None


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
    explain = "--explainer" in sys.argv
    log = pathlib.Path(sys.argv[-1])
    used = log.read_text().splitlines() if log.exists() else []
    if explain:
        idea = explainer_idea(fetch_items(), used)
        if not idea:
            raise SystemExit(1)
        with log.open("a") as f:
            f.write(idea + "\n")
        print(idea)
        return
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
