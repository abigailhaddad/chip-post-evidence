# chip-post-evidence

Evidence for a blog post about Chinese organizations showing export-controlled NVIDIA chips, sometimes under cover names, in public GitHub posts, Hugging Face model pages and arXiv papers.

- `screenshots/`: the images in the post, numbered in the order they appear.
- `checks.ipynb`: one cell per factual claim. Each quotes the post's sentence, fetches the public source it rests on, and prints what the source says today. The saved outputs are from the last run.
- `data/`: the edit records, paper lists and GPU IDs the notebook reads.

To rerun the notebook, install `requests` and `jupyter`, install `pdftotext` (poppler) for the arXiv PDFs, and set `GITHUB_TOKEN`, since GitHub's edit-history API needs a token.
