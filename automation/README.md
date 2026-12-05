# Automation: the daily run

`daily.sh` (03:00 every day) does, in order: KDP book queue → Etsy packs → one YouTube Short → (Sundays) one animation episode → a Mac notification of what's ready to upload. Logs: `automation/logs/<date>.log`.

It never publishes anything: KDP, Etsy and YouTube all require the account owner to press Publish.

## Turn it on (once)
```bash
security add-generic-password -s studio-hf-token -a "$USER" -w      # paste your Hugging Face token when asked (kept in Keychain, not in the repo)
security add-generic-password -s studio-cf-account -a "$USER" -w    # Cloudflare Account ID (main free image source, ~150 pages/day)
security add-generic-password -s studio-cf-token -a "$USER" -w      # Cloudflare API token with "Workers AI" permission
cp automation/com.studio.daily.plist ~/Library/LaunchAgents/ && launchctl load ~/Library/LaunchAgents/com.studio.daily.plist
```
Run it now by hand: `zsh automation/daily.sh`. Turn it off: `launchctl unload ~/Library/LaunchAgents/com.studio.daily.plist`.

The Mac must be on (sleeping is fine: it runs at next wake). Free Hugging Face quota allows about 8–11 images a day, so a 25-page book finishes in about 3 days.
