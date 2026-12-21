# chip-post-evidence

Evidence for a blog post about Chinese organizations showing export-controlled NVIDIA chips, sometimes under cover names, in public GitHub posts, Hugging Face model pages and arXiv papers.

- `screenshots/`: the images in the post, numbered in the order they appear.
- `screenshots/evidence/`: one screenshot per item behind each count in the post, taken logged out in headless Chrome, with the text being counted boxed in red. Each folder has an `INDEX.csv` mapping files to source URLs.
  - `dec17-*-edits/`: every Dec 17 (UTC) edit by a person in the scan, shown in GitHub's own edit-history dialog for that exact edit (matched by timestamp). `INDEX.csv` lists the chip names removed as counted from the dialog and, separately, from GitHub's API text before and after the edit. Both counts match whole words only, so a removed plural such as "B300s" shows as a blank count; the screenshot still shows the edit.
  - The other folders are named for the notebook check they support. `F1-new-gpu-ids/megatron-6471-attachment-16-L20C.png` is a table rendered from the issue's attached archive, since a browser cannot display it.
- `capture/`: the scripts that made `screenshots/evidence/`. `capture/run_all.sh` rebuilds the whole set into `capture/out/` (needs Chrome, Python with `playwright`, `Pillow` and `requests`, and `gh` logged in for the API calls; about an hour). Its `compare.py` step fails if any edit's names-removed count from the screenshot differs from the count from GitHub's API. The P2 anchor sentences in `capture/jobs/P2-seven-papers.json` were picked by hand. Pages change, so a rerun shows the sources as of the day it runs.
- `checks.ipynb`: one cell per factual claim. Each quotes the post's sentence, fetches the public source it rests on, and prints what the source says today. The saved outputs are from the last run.
- `data/`: the edit records, paper lists and GPU IDs the notebook reads.

To rerun the notebook, install `requests` and `jupyter`, install `pdftotext` (poppler) for the arXiv PDFs, and set `GITHUB_TOKEN`, since GitHub's edit-history API needs a token.
