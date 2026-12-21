"""Compare, edit by edit, the chip names removed as counted in the rendered dialog (edit_dialogs.py manifest)
with the counts from GitHub's API text (api_counts.py). Prints mismatches and totals; exits 1 on any mismatch.

usage: python3 capture/compare.py API.jsonl MANIFEST.jsonl [MANIFEST2.jsonl ...]
"""
import collections, json, sys

api = {(r["url"], r["edited"]): r.get("net") for r in map(json.loads, open(sys.argv[1]))}
bad_total = 0
for f in sys.argv[2:]:
    rows = [json.loads(l) for l in open(f)]
    err = [r for r in rows if "error" in r]
    bad = [r for r in rows if "error" not in r and api.get((r["url"], r["edited"])) != r["net_removed"]]
    tot = collections.Counter()
    for r in rows:
        tot.update(r.get("net_removed", {}))
    print(f"{f}: {len(rows)} edits, {len(err)} capture errors, {len(bad)} mismatches vs API; "
          f"names removed (page) {sum(tot.values())} {dict(tot)}")
    for r in err:
        print("  ERROR", r["url"], r["error"][:120])
    for r in bad:
        print("  MISMATCH", r["file"], "api", api.get((r["url"], r["edited"])), "page", r["net_removed"])
    bad_total += len(err) + len(bad)
sys.exit(1 if bad_total else 0)
