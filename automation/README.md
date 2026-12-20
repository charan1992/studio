# Automation: the daily run

`daily.sh` (03:00 every day) does, in order: KDP book queue → Etsy packs → one YouTube Short → (Sundays) one animation episode → a Mac notification of what's ready to upload. Logs: `automation/logs/<date>.log`.

It never publishes anything: KDP, Etsy and YouTube all require the account owner to press Publish.

## Turn it on (once)
```bash
security add-generic-password -s studio-hf-token -a "$USER" -w      # paste your Hugging Face token when asked (kept in Keychain, not in the repo)
security add-generic-password -s studio-cf-account -a "$USER" -w    # Cloudflare Account ID (main free image source, ~150 pages/day)
security add-generic-password -s studio-cf-token -a "$USER" -w      # Cloudflare API token with "Workers AI" permission
security add-generic-password -s studio-kaggle-user -a "$USER" -w  # Kaggle username (optional: overnight pictures on its free GPU)
security add-generic-password -s studio-kaggle-key -a "$USER" -w   # Kaggle API token (account must be phone-verified)
cp automation/com.studio.daily.plist ~/Library/LaunchAgents/ && launchctl load ~/Library/LaunchAgents/com.studio.daily.plist
```
Run it now by hand: `zsh automation/daily.sh`. Turn it off: `launchctl unload ~/Library/LaunchAgents/com.studio.daily.plist`.

The Mac must be on (sleeping is fine: it runs at next wake). Free Hugging Face quota allows about 8–11 images a day, so a 25-page book finishes in about 3 days.

## Overnight pictures on Kaggle (optional)
With the Kaggle keys stored, each run also writes the *next* Short's story (top line of `ideas.txt`) and sends its shot
prompts to Kaggle's free T4 (`engine/kaggle_stills.py`, Z-Image Turbo, ~2.5 min a picture, no daily limit). Kaggle can
hold the job ~10 hours before a GPU frees up, so a later run collects the pictures and finishes that Short. A job that
fails or waits over 2 days is dropped and Cloudflare/HF draw that story instead. One job at a time.

## Pause videos
Put a date in `automation/pause-video-until` (`echo 2026-12-27 > automation/pause-video-until`): no Short or episode is made up to and including that day. Books and Etsy packs still run. Delete the file to resume.
