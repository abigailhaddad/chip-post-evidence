#!/bin/sh
# Rebuild screenshots/evidence/ from scratch into OUT (default: capture/out). Takes about an hour.
# Needs: Python with playwright + Pillow + requests, Google Chrome, and `gh` logged in (for API calls).
# Screenshots are taken logged out; only the API calls use the gh token.
set -e
cd "$(dirname "$0")/.."
OUT=${1:-capture/out}
mkdir -p "$OUT"

# 1. Dec 17 edits by people: GitHub's edit-history dialog for each exact edit
python3 capture/make_events.py "$OUT/events"
python3 capture/edit_dialogs.py "$OUT/events/phoenix3334.jsonl" "$OUT/dec17-phoenix3334-edits"
python3 capture/edit_dialogs.py "$OUT/events/other_accounts.jsonl" "$OUT/dec17-other-accounts-edits"

# 2. Second count from GitHub's API text before/after each edit; must match the dialogs edit by edit
python3 capture/api_counts.py "$OUT/events/phoenix3334.jsonl" "$OUT/events/other_accounts.jsonl" "$OUT/api_counts.jsonl"
python3 capture/compare.py "$OUT/api_counts.jsonl" "$OUT/dec17-phoenix3334-edits/manifest.jsonl" "$OUT/dec17-other-accounts-edits/manifest.jsonl"
python3 capture/write_index.py "$OUT/api_counts.jsonl" "$OUT/dec17-phoenix3334-edits"
python3 capture/write_index.py "$OUT/api_counts.jsonl" "$OUT/dec17-other-accounts-edits"

# 3. Boxed pages for the other checks
python3 capture/make_jobs.py "$OUT/S5-Z2-Z5-F1.json"
python3 capture/run_jobs.py "$OUT/S5-Z2-Z5-F1.json" "$OUT"
python3 capture/run_jobs.py capture/jobs/P2-seven-papers.json "$OUT"
python3 capture/run_jobs.py capture/jobs/B-will-and-halops.json "$OUT"
python3 -I capture/render_megatron.py "$OUT/F1-new-gpu-ids/megatron-6471-attachment-16-L20C.png"

# Fallbacks used for the published set (GitHub answered HTTP 403 for these two .patch pages on Dec 21):
python3 capture/boxshot.py https://api.github.com/repos/NVIDIA/cudnn-frontend/commits/a116d23e726cd158c62483f91eb2b4efaa81b0fd \
  "$OUT/Z2-six-zai-emails/cudnn-pr640-commita116d23e72.png" kaiyue.zhou@z.ai || true
python3 capture/boxshot.py https://api.github.com/repos/NVIDIA/cudnn-frontend/pulls/3423/commits \
  "$OUT/Z5-five-antgroup-commits/pr3423-all-five-commits-api.png" shuyan.ycf@antgroup.com --full --wait 3 || true

echo "Done. Check $OUT/*/jobs_result.json for any shot whose text was not found."
