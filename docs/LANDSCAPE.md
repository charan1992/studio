# Landscape: what similar repos do, what they skip, and where Studio is ahead

Checked 2026-12-08 from search results and, for the handbook, its CLAUDE.md and README. The other repos were **not
opened or run**: facts about them are from search snippets and can be out of date. Star counts disagree between sources.

## The three kinds of repo

| Kind | Examples | What it gives you | What it lacks |
|---|---|---|---|
| Idea handbooks | [XiaomingX/ai-money-maker-handbook](https://github.com/XiaomingX/ai-money-maker-handbook), [garylab/MakeMoneyWithAI](https://github.com/garylab/MakeMoneyWithAI), [BlockRunAI/awesome-OpenClaw-Money-Maker](https://github.com/BlockRunAI/awesome-OpenClaw-Money-Maker) | Lists of side-hustle ideas | No working code, no measured numbers; some ideas (account resale, re-uploaded videos, scraped contact lists) break platform or provider rules |
| Faceless-Shorts pipelines | [SaarD00/AI-Youtube-Shorts-Generator](https://github.com/SaarD00/AI-Youtube-Shorts-Generator), [igennova/ZeroCost-Shorts](https://github.com/igennova/ZeroCost-Shorts), [rushindrasinha/youtube-shorts-pipeline](https://github.com/rushindrasinha/youtube-shorts-pipeline), [hassancs91/claude-faceless-shorts-creator](https://github.com/hassancs91/claude-faceless-shorts-creator) | Topic → script → voice → captions → upload | One product only; nothing for books or Etsy; as described, no fix for the same person looking different shot to shot |
| Coloring-book tools | [lyven81/ai-project](https://github.com/lyven81/ai-project) coloring generator; paid web tools | Page generation | No KDP cover wrap, no listing form, no Etsy pack, no check of the book's own facts |

No repo found covers books + Etsy + video on a free stack with a manual publish step.

## What Studio already does that they don't

- **Ten products, one engine.** Shorts, long episodes, KDP books, Etsy packs and more share one story/voice/image toolkit (`engine/`).
- **Follows Google's top searches.** `engine/trends.py`: weekday fact explainers built only from Wikipedia and the feed's headlines (nothing from the model's memory), weekend stories seeded by a trend; harm, crime, politics and private life skipped.
- **Writing that avoids AI tells.** Humanizer rules in the story prompts plus a retry when a tell slips through.
- **People look the same in every shot.** Per-character looks are added to every shot that names them.
- **Free pictures that don't run dry.** Cloudflare, then Hugging Face, then Kaggle overnight on a free GPU (`engine/kaggle_stills.py`).
- **Books are checked, not trusted.** The KDP form has a `CHECKS` line and the cover is built to KDP's exact size.
- **Publishing stays with you.** Nothing auto-publishes; YouTube uploads are private.

## Real numbers from our runs (not claims)

- Short: ~31 s final video from one story; 7 pictures per Short.
- Kaggle T4, Z-Image Turbo 576x1024: ~2.5 min a picture; a job waited ~10 h in the queue once. 768x1344 ran out of memory.
- Cloudflare free picture quota resets 00:00 UTC; Hugging Face ZeroGPU quota ran out in a day.
- Revenue to date: **none recorded.** Nothing is uploaded to YouTube yet and no book is live.

## Gaps they point at, ranked

1. **Connect YouTube** (token never created): until then nothing is measured. Cheapest, highest value.
2. **Close the feedback loop:** pull each Short's views/retention after 48 h and let the idea list favour what held viewers. None of the repos found does this well either.
3. **Cost + income ledger** per product (`docs/` CSV): the handbook promises this and shows none.
4. **Thumbnails / cover variants** for long episodes and KDP A/B (clipping repos have thumbnail tools).
5. **A picture-book version of the best Short** (KDP + Kindle): the one idea in the handbook that fits our rules and our tools.

## Rules we keep, and the repos' ideas we refuse

Mass-produced or re-uploaded video, account or API resale, scraped personal data and ghostwritten schoolwork risk
channel removal, provider bans or legal trouble. Check each platform's current policy before scaling anything.
