"""Judge generated validation answers with the oracles that judged the teacher (pilot._score)."""
import copy
import json
import sys
from collections import Counter
from pathlib import Path

from qcagent.config import settings
from qcagent.distill.families import PRODUCTION_FAMILIES
from qcagent.distill.pilot import _latest_records, _score
from qcagent.distill.rejudge import VERDICT_FIELDS
from qcagent.validators.sandbox import WorkerPool

src = Path(sys.argv[1])
out = src.with_suffix(".judged.jsonl")
records = {r["statement_id"]: r for r in _latest_records(Path("results/distill/train-v2/records.jsonl")).values()}
families = {f.name: f for f in PRODUCTION_FAMILIES}
variations = {n: {v.key: v for v in f.variations(700)} for n, f in families.items()}
ok, total, reasons = Counter(), Counter(), Counter()
with WorkerPool(size=settings.worker_pool_size, recycle_after=50) as pool, out.open("w", encoding="utf-8", newline="\n") as sink:
    for g in map(json.loads, src.read_text("utf-8").splitlines()):
        record = records[g["id"]]
        family = families[record["family"]]
        again = {k: copy.deepcopy(x) for k, x in record.items() if k not in VERDICT_FIELDS}
        again.update(label=None, reject_reason=None, provenance={"derived": {"finish_reason": g["finish"]}})
        _score(again, g["text"], family, variations[family.name][record["variation_key"]], pool)
        total[family.name] += 1
        ok[family.name] += bool(again.get("label"))
        if not again.get("label"):
            reasons[str(again.get("reject_reason"))] += 1
        sink.write(json.dumps({**g, "label": again.get("label"), "reject_reason": again.get("reject_reason")}) + "\n")
print(f"{sum(ok.values())}/{sum(total.values())}", {f: f"{ok[f]}/{total[f]}" for f in total})
print("rejected:", dict(reasons.most_common()))
