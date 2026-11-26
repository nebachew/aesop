"""Record a model call that ran outside this repo (Kaggle/Colab GPU jobs) in runs.jsonl.

  python -m pipeline.log_external --stage music --model ace-step-1.5 --where kaggle-t4 \
      --latency-s 412 --gpu-minutes 7 --seed 42 --note "candidate 2 of 3, chosen"
"""
import argparse

from . import common as c


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--stage", required=True)
    a.add_argument("--model", required=True)
    a.add_argument("--where", required=True)
    a.add_argument("--shot")
    a.add_argument("--latency-s", type=float)
    a.add_argument("--gpu-minutes", type=float)
    a.add_argument("--seed", type=int)
    a.add_argument("--status", default="ok")
    a.add_argument("--note", default="")
    x = a.parse_args()
    c.log_run(x.stage, x.model, x.shot, {"where": x.where}, seed=x.seed, latency_s=x.latency_s,
              cost_usd=0.0, status=x.status, gpu_minutes=x.gpu_minutes, note=x.note)
    print("logged")


if __name__ == "__main__":
    main()
