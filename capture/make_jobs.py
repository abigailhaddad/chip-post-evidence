"""Build the boxed-screenshot jobs for checks S5, Z2, Z5 and F1 (input to run_jobs.py).
Commit emails come from the GitHub API (needs `gh auth token`). The P2 and B jobs are in capture/jobs/
as written: the P2 anchor sentences were picked by hand from each paper's old and new arXiv HTML.

usage: python3 capture/make_jobs.py capture/jobs/S5-Z2-Z5-F1.json
"""
import csv, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "NVIDIA/cudnn-frontend"


def commits(pr):
    out = subprocess.run(["gh", "api", f"repos/{REPO}/pulls/{pr}/commits?per_page=100", "--jq",
                          '.[] | "\\(.sha) \\(.commit.author.email)"'], capture_output=True, text=True, check=True).stdout
    return [l.split() for l in out.splitlines()]


jobs = []
for p in (1717, 1738, 1766, 1767):  # S5: the four PRs, merged in October
    jobs.append(dict(group="S5-merged-october", name=f"cudnn-pr{p}", url=f"https://github.com/{REPO}/pull/{p}", texts=["merged", "tongke6"]))
ELEVEN = (395, 396, 426, 427, 429, 452, 463, 549, 572, 640, 710)
for p in ELEVEN:  # Z2: B200 in each PR, merged by Anerudhan
    jobs.append(dict(group="Z2-eleven-prs-B200", name=f"cudnn-pr{p}", url=f"https://github.com/{REPO}/pull/{p}", texts=["B200", "Anerudhan"]))
for p in ELEVEN:  # Z2: first z.ai-email commit in each PR that has one
    z = [(s, e) for s, e in commits(p) if e.endswith("@z.ai")]
    if z:
        s, e = z[0]
        jobs.append(dict(group="Z2-six-zai-emails", name=f"cudnn-pr{p}-commit{s[:10]}", url=f"https://github.com/{REPO}/commit/{s}.patch", texts=[e]))
for s, e in commits(3423):  # Z5: every commit in PR 3423
    jobs.append(dict(group="Z5-five-antgroup-commits", name=f"cudnn-pr3423-commit{s[:10]}", url=f"https://github.com/{REPO}/commit/{s}.patch", texts=[e]))
for r in csv.DictReader(open(ROOT / "data" / "gpu_evidence_new.csv")):  # F1 (Megatron attachment: render_megatron.py)
    if "Megatron-LM/issues/6471" in r["source"]:
        continue
    jobs.append(dict(group="F1-new-gpu-ids", name=f"{r['uuid'][:12]}-{r['listed as'].replace(';', '-')}", url=r["source"],
                     texts=[r["uuid"], r["name next to the ID in the source"]]))
json.dump(jobs, open(sys.argv[1], "w"), indent=1)
print(len(jobs), "jobs")
