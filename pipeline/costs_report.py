"""Summarise runs.jsonl per stage/model: calls, errors, total + mean latency, GPU minutes. Paste into COSTS.md."""
import json
from collections import defaultdict

from . import common as c


def main() -> None:
    rows = [json.loads(x) for x in c.RUNS.read_text().splitlines() if x.strip()]
    agg = defaultdict(lambda: {"n": 0, "err": 0, "lat": 0.0, "gpu": 0.0})
    for r in rows:
        a = agg[(r["stage"], r["model"])]
        a["n"] += 1
        a["err"] += r["status"] != "ok"
        a["lat"] += r.get("latency_s") or 0
        a["gpu"] += r.get("gpu_minutes") or 0
    print("| stage | model | calls | errors | total latency s | mean s | GPU min |")
    print("|---|---|---|---|---|---|---|")
    for (stage, model), a in sorted(agg.items()):
        print(f"| {stage} | {model} | {a['n']} | {a['err']} | {a['lat']:.1f} | {a['lat'] / a['n']:.1f} | {a['gpu']:.1f} |")


if __name__ == "__main__":
    main()
