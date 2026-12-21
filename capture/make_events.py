"""Split the Dec 17 (UTC) removals by people from data/edit_events.jsonl into two inputs for edit_dialogs.py.
Same filter as the notebook's S1 check: drop coderabbitai, github-actions and any *[bot] editor.

usage: python3 capture/make_events.py OUTDIR   -> OUTDIR/phoenix3334.jsonl, OUTDIR/other_accounts.jsonl
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOTS = {"coderabbitai", "github-actions"}
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
ev = [json.loads(l) for l in open(ROOT / "data" / "edit_events.jsonl")]
people = [e for e in ev if e["edited"].startswith("2026-12-17") and e["editor"] not in BOTS and not e["editor"].endswith("[bot]")]
with open(out / "phoenix3334.jsonl", "w") as a, open(out / "other_accounts.jsonl", "w") as b:
    for e in people:
        (a if e["editor"] == "Phoenix3334" else b).write(json.dumps(e) + "\n")
print(len(people), "edits:", sum(e["editor"] == "Phoenix3334" for e in people), "Phoenix3334,",
      sum(e["editor"] != "Phoenix3334" for e in people), "others")
