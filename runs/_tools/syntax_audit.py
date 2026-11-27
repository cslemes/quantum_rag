import json, collections, re
c = collections.Counter()
for l in open("results/a4949d939492f7f5/runs.jsonl", encoding="utf-8"):
    r = json.loads(l)
    for e in r["error_history"]:
        if e.get("iteration") == 1 and e["error_type"] == "SyntaxError":
            m = str(e["message"]).strip().splitlines()[0]
            lvl = 0 if re.search(r"\(<unknown>, line \d+\)\s*$", str(e["message"])) else 1
            c[(lvl, re.sub(r"line \d+", "line N", m)[:70])] += 1
for (lvl, m), n in sorted(c.items(), key=lambda x: (x[0][0], -x[1])):
    print(lvl, n, m)
print("total", sum(c.values()))
