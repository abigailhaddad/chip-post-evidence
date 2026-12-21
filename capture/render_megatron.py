"""F1: render the 16 Megatron-LM #6471 GPU IDs from the issue's attached archive (a browser cannot display it).
Downloads the tar.gz into a new temp dir, reads only the nvidia-smi-q.txt files, and screenshots a table of
Product Name / GPU UUID / memory for each ID listed in data/gpu_evidence_new.csv.

usage: python3 -I capture/render_megatron.py OUT.png
"""
import csv, datetime as dt, html, io, re, sys, tarfile, tempfile, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = "https://github.com/user-attachments/files/31135018/mfsdp-3b-4196e1b-evidence-20260817.tar.gz"
tf = tarfile.open(fileobj=io.BytesIO(urllib.request.urlopen(URL, timeout=120).read()))
want = [r["uuid"] for r in csv.DictReader(open(ROOT / "data" / "gpu_evidence_new.csv")) if "6471" in r["source"]]
blocks = {}
for m in tf.getmembers():
    if not (m.isfile() and m.name.endswith("nvidia-smi-q.txt")):
        continue
    t = tf.extractfile(m).read().decode("utf8", "replace")
    for g in re.split(r"\n(?=GPU [0-9A-F]{8}:)", t):
        u = re.search(r"GPU UUID\s*:\s*(\S+)", g)
        if not u or u.group(1).lower() in blocks:
            continue
        mem = re.search(r"FB Memory Usage\s*\n\s*Total\s*:\s*(.+)", g)
        blocks[u.group(1).lower()] = (m.name, re.search(r"Product Name\s*:\s*(.+)", g).group(1).strip(), u.group(1),
                                      mem.group(1).strip() if mem else "?")
missing = [w for w in want if w.lower() not in blocks]
if missing:
    sys.exit(f"not in archive: {missing}")
rows = "".join(f"<tr><td>{html.escape(f)}</td><td><b class=bx>{html.escape(p)}</b></td><td><span class=bx>{html.escape(u)}</span></td>"
               f"<td>{html.escape(mm)}</td></tr>" for f, p, u, mm in (blocks[w.lower()] for w in want))
cap = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
page = f"""<html><body style="font:15px -apple-system,Helvetica;margin:20px;width:1500px">
<div style="background:#f0f0f0;padding:12px;font-size:18px">Source: {URL}<br>
(attached to https://github.com/NVIDIA/Megatron-LM/issues/6471). Rendered from the archive's nvidia-smi-q.txt files, downloaded {cap}.<br>
The {len(want)} GPU IDs counted in the post's new candidates: Product Name and GPU UUID as printed in the file (first file each ID appears in).</div>
<table style="border-collapse:collapse;margin-top:14px;font-family:Menlo,monospace;font-size:13px" border=1 cellpadding=6>
<tr><th>file in archive</th><th>Product Name</th><th>GPU UUID</th><th>FB Memory Total</th></tr>{rows}</table>
<style>.bx{{outline:2px solid #e00;outline-offset:1px}}</style></body></html>"""
with tempfile.TemporaryDirectory() as d:
    f = Path(d) / "page.html"; f.write_text(page)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1560, "height": 800}, device_scale_factor=1.5)
        pg.goto(f.as_uri()); pg.screenshot(path=sys.argv[1], full_page=True); b.close()
print(len(want), "IDs rendered;", "product names:", sorted({blocks[w.lower()][1] for w in want}))
