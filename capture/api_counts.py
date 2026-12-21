"""Per-edit chip-name counts from GitHub's API: the text before vs after each edit (GraphQL userContentEdits).

usage: python3 api_counts.py EVENTS.jsonl [EVENTS2.jsonl ...] OUT.jsonl   (needs `gh auth token`)
Whole-word matches, so B300 inside GB300 is not counted, and plurals like "B300s" are not counted either.
"""
import json, re, subprocess, sys, time, requests
NAMES = ["CF-NG-GBZZ3-O-L", "GB300", "GB200", "B300", "B200", "B30Z", "B20Z", "L20X", "L20D", "L20C", "H20Z", "H20D", "H20G"]
TOK = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
QID = """query($u:ID!,$after:String){node(id:$u){... on Comment{userContentEdits(first:100,after:$after){pageInfo{hasNextPage endCursor} nodes{createdAt editor{login} diff}}}}}"""
Q = """query($u:URI!,$after:String){resource(url:$u){... on Comment{userContentEdits(first:100,after:$after){pageInfo{hasNextPage endCursor} nodes{createdAt editor{login} diff}}}}}"""
def edits(url):
    out, after = [], None
    m = re.match(r"https://github.com/([^/]+)/([^/]+)/.*#issuecomment-(\d+)$", url)
    q, key, var = (Q, "resource", url)
    if m:
        nid = requests.get(f"https://api.github.com/repos/{m[1]}/{m[2]}/issues/comments/{m[3]}", headers={"Authorization": "Bearer " + TOK}).json()["node_id"]
        q, key, var = (QID, "node", nid)
    while True:
        for i in range(5):
            r = requests.post("https://api.github.com/graphql", headers={"Authorization": "Bearer " + TOK}, json={"query": q, "variables": {"u": var, "after": after}}, timeout=90)
            if r.status_code == 200 and "errors" not in r.json(): break
            time.sleep(5 * (i + 1))
        e = r.json()["data"][key]["userContentEdits"]
        out += e["nodes"]
        if not e["pageInfo"]["hasNextPage"]: return out
        after = e["pageInfo"]["endCursor"]
cnt = lambda n, t: len(re.findall(r"(?<![A-Za-z0-9])" + re.escape(n) + r"(?![A-Za-z0-9])", t or ""))
cache = {}
for f in sys.argv[1:-1]:
    for l in open(f):
        e = json.loads(l)
        if e["url"] not in cache: cache[e["url"]] = edits(e["url"])
        nodes = cache[e["url"]]
        idx = [i for i, n in enumerate(nodes) if n["createdAt"] == e["edited"] and (n["editor"] or {}).get("login") == e["editor"]]
        rec = {"url": e["url"], "edited": e["edited"], "editor": e["editor"]}
        if not idx or idx[0] + 1 >= len(nodes): rec["error"] = "edit not found"
        else:
            b, a = nodes[idx[0] + 1]["diff"], nodes[idx[0]]["diff"]
            rec["net"] = {n: cnt(n, b) - cnt(n, a) for n in NAMES if cnt(n, b) - cnt(n, a)}
        with open(sys.argv[-1], "a") as o: o.write(json.dumps(rec) + "\n")
