"""Write INDEX.csv for the edit-dialog folders (file, URL, editor, time, names removed on page and per API).

usage: python3 capture/write_index.py API.jsonl OUTDIR   (OUTDIR holds manifest.jsonl from edit_dialogs.py)
"""
import csv, json, sys
from pathlib import Path

A = {(r["url"], r["edited"]): r for r in map(json.loads, open(sys.argv[1]))}
d = Path(sys.argv[2])
fmt = lambda x: "; ".join(f"{k} {v}" for k, v in sorted(x.items()))
with open(d / "INDEX.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "url", "editor", "edited_utc", "names_removed_on_page", "names_removed_per_api", "captured_logged_out"])
    for r in map(json.loads, open(d / "manifest.jsonl")):
        if "error" not in r:
            a = A[(r["url"], r["edited"])]
            w.writerow([r["file"], r["url"], a["editor"], r["edited"], fmt(r["net_removed"]), fmt(a.get("net", {})), "yes"])
