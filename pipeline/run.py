"""Run the whole pipeline: validate -> narration -> keyframes -> music -> shots -> assemble.

  python -m pipeline.run            full film (both aspect ratios)
  python -m pipeline.run --radio    narration-only radio cut (user test 1)
  python -m pipeline.run --only shots,assemble
"""
import sys
import time

from . import assemble, keyframes, music, narration, shots, validate

STAGES = {"validate": validate, "narration": narration, "keyframes": keyframes, "music": music,
          "shots": shots, "assemble": assemble}


def main() -> None:
    args = sys.argv[1:]
    radio = "--radio" in args
    if "--only" in args:
        order = args[args.index("--only") + 1].split(",")
    elif radio:
        order = ["validate", "narration", "music", "assemble"]
    else:
        order = ["validate", "narration", "keyframes", "music", "shots", "assemble"]
    for name in order:
        print(f"\n=== {name} ===")
        t = time.time()
        if name == "assemble" and radio:
            assemble.main(radio=True)
        else:
            STAGES[name].main()
        print(f"=== {name} done in {time.time() - t:.1f}s ===")


if __name__ == "__main__":
    main()
