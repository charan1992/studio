#!/bin/zsh
# Daily studio run: KDP book queue -> Etsy packs -> one YouTube Short (+ an animation episode on Sundays).
# Stops at what Amazon/Etsy/YouTube require a human for: it never publishes; it tells you what is ready to upload.
# Run by hand:  zsh automation/daily.sh      Scheduled: see automation/README.md
set -u
ROOT=${0:A:h:h}
cd "$ROOT"
export PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin
mkdir -p automation/logs
exec >> "automation/logs/$(date +%F).log" 2>&1
echo "=== $(date) ==="

# HF token lives in the macOS Keychain, never in the repo (store once: see automation/README.md)
export HF_TOKEN=$(security find-generic-password -s studio-hf-token -w 2>/dev/null || true)
[[ -z $HF_TOKEN ]] && echo "note: no HF token in Keychain; using the small anonymous quota"
export CF_ACCOUNT_ID=$(security find-generic-password -s studio-cf-account -w 2>/dev/null || true)
export CF_API_TOKEN=$(security find-generic-password -s studio-cf-token -w 2>/dev/null || true)
[[ -z $CF_API_TOKEN ]] && echo "note: no Cloudflare keys in Keychain; images come from Hugging Face only"
export KAGGLE_USERNAME=$(security find-generic-password -s studio-kaggle-user -w 2>/dev/null || true)
export KAGGLE_API_TOKEN=$(security find-generic-password -s studio-kaggle-key -w 2>/dev/null || true)

curl -s localhost:11434/api/version >/dev/null || { ollama serve >/dev/null 2>&1 & sleep 5; }

make_video() {  # $1 business folder, $2 extra make.py args, $3 optional idea; else pops the first line of ideas.txt
  local dir=$1 idea=${3:-}; [[ -z $idea ]] && idea=$(grep -v '^\s*#' "$dir/ideas.txt" | grep -m1 .)
  [[ -z $idea ]] && { echo "$dir: ideas.txt is empty"; return; }
  echo "idea: $idea"
  (cd "$dir" && python3 ../engine/make.py --idea "$idea" ${=2}) || { echo "$dir: video failed"; return; }
  grep -vxF "$idea" "$dir/ideas.txt" > "$dir/ideas.tmp" && mv "$dir/ideas.tmp" "$dir/ideas.txt"
  upload_latest "$dir"
}
upload_latest() {
  if [[ -f engine/token.json ]]; then  # YouTube connected once by hand (first upload opens a browser)
    (cd engine && uv run --quiet upload.py "$(ls -td "$ROOT/$1"/out/*/ | head -1)") || echo "$1: upload failed"
  fi
}
trend_idea() {  # Mon-Fri: a fact explainer on a top Google search; weekends (or no explainable search): a story seeded by a trend
  (( $(date +%u) < 6 )) && python3 engine/trends.py --explainer 1-youtube-shorts/used-ideas.txt 2>/dev/null && return
  python3 engine/trends.py 1-youtube-shorts/used-ideas.txt 2>/dev/null
}
# automation/pause-video-until holds a date (YYYY-MM-DD): no video pictures or rendering up to and including it
pause=""; [[ -f automation/pause-video-until ]] && pause=$(<automation/pause-video-until)
if [[ -n $pause && ! $(date +%F) > $pause ]]; then
  echo "--- videos paused until $pause (delete automation/pause-video-until to resume)"
else
echo "--- 1 YouTube Shorts (realistic)"
# pictures Kaggle's free GPU finished overnight land in their story's folder, which then counts as pending below
[[ -n $KAGGLE_API_TOKEN ]] && { (cd engine && uv run --quiet kaggle_stills.py pull "$ROOT/1-youtube-shorts/out") || echo "Kaggle pull failed"; }
# every day: today's Google trends (explainer on weekdays, story on weekends); no trend idea: your own ideas.txt
# a Short stopped by the free image quota (story + voice saved, no final.mp4) is finished first, newest first
pending=""; for d in $(ls -td 1-youtube-shorts/out/*/ 2>/dev/null); do
  [[ -f $d/story.json && ! -f $d/final.mp4 && ! -f $d/kaggle.json ]] && { pending=$d; break; }; done  # kaggle.json: still on Kaggle
if [[ -n $pending ]]; then
  echo "resuming ${${pending%/}:t}"
  (cd 1-youtube-shorts && python3 ../engine/make.py "$ROOT/${pending}story.json" --look realistic) && upload_latest 1-youtube-shorts \
    || echo "resume failed: ${${pending%/}:t}"
else
  trend=$(trend_idea)
  make_video 1-youtube-shorts "--look realistic" "$trend"
fi
# queue the next story's pictures on Kaggle (no daily limit, but a GPU can take ~10 h to free up): a later run makes it
waiting=(1-youtube-shorts/out/*/kaggle.json(N))
if [[ -n $KAGGLE_API_TOKEN && ${#waiting} == 0 ]]; then
  idea=$(trend_idea); [[ -z $idea ]] && idea=$(grep -v '^\s*#' 1-youtube-shorts/ideas.txt | grep -m1 .)
  next=""; [[ -n $idea ]] && next=$(cd 1-youtube-shorts && python3 ../engine/make.py --idea "$idea" --look realistic --story-only | sed -n 's/^story only: //p')
  if [[ -n $next ]]; then  # story written: the idea is used even if the push fails (the story then waits for Cloudflare/HF)
    grep -vxF "$idea" 1-youtube-shorts/ideas.txt > 1-youtube-shorts/ideas.tmp && mv 1-youtube-shorts/ideas.tmp 1-youtube-shorts/ideas.txt
    (cd engine && uv run --quiet kaggle_stills.py push "$next") || echo "Kaggle push failed; ${next:t} will be drawn by Cloudflare/HF"
  else
    echo "Kaggle: no story to queue"
  fi
fi
[[ $(date +%u) == 7 ]] && { echo "--- 2 Animation channel (Sunday)"; make_video 2-animation-channel "--format long"; }
fi  # videos not paused

# books after the videos: they use most of the free image quota, and a Short needs only ~6 images
echo "--- 3 Amazon KDP: book queue"
(cd 3-amazon-kdp && uv run --quiet themebook.py --queue queue.txt) || echo "KDP step failed"

echo "--- 7 Etsy: pack finished books"
for form in 3-amazon-kdp/out/books/*/KDP-FORM.txt(N); do
  book=${form:h}
  [[ -d 7-etsy-printables/out/${book:t} ]] || (cd 7-etsy-printables && uv run --quiet etsy_pack.py "$ROOT/$book") || echo "Etsy pack failed: ${book:t}"
done


forms=(3-amazon-kdp/out/books/*/KDP-FORM.txt(N)); packs=(7-etsy-printables/out/*(/N))  # globs, not ls: ls with no match lists cwd
ready=${#forms}; packs=${#packs}
echo "--- ready for you: $ready KDP books (open each KDP-FORM.txt), $packs Etsy packs, private videos in YouTube Studio"
osascript -e "display notification \"$ready KDP books and $packs Etsy packs ready to upload\" with title \"Studio daily run\"" 2>/dev/null
echo "=== done $(date) ==="
