import json, subprocess, sys
from pathlib import Path
jobs = json.load(open(sys.argv[1])); out = Path(sys.argv[2])
BOX = str(Path(__file__).with_name('boxshot.py'))
res = []
for j in jobs:
    d = out / j['group']; d.mkdir(parents=True, exist_ok=True)
    f = d / (j['name'] + '.png')
    urls = [j['url']]
    if '/blob/' in j['url']:
        urls.append(j['url'].replace('github.com', 'raw.githubusercontent.com').replace('/blob/', '/'))
    for u in urls:
        p = subprocess.run([sys.executable, BOX, u, str(f), *j['texts'], '--wait', '4'], capture_output=True, text=True, timeout=240)
        try: meta = json.loads(p.stdout.strip().splitlines()[-1])
        except Exception: meta = {'found': [], 'err': p.stderr[-300:]}
        if meta.get('found') and all(meta['found']): break
    r = dict(j, used_url=u, found=meta.get('found'), err=meta.get('err'))
    res.append(r); print(j['group'], j['name'], meta.get('found'), u != j['url'] and 'RAW' or '', flush=True)
json.dump(res, open(out / 'jobs_result.json', 'w'), indent=1)
