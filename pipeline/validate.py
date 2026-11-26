"""Stage 0: validate storyboard.json against schema/storyboard.schema.json."""
from . import common as c


def main() -> None:
    sb = c.load_storyboard()
    planned = sum(s["duration"] for s in sb["shots"]) + c.END_CARD_SECONDS
    print(f"storyboard OK: {len(sb['shots'])} shots, ~{planned:.0f}s planned incl. end card "
          f"(shots stretch to fit narration)")
    if not 60 <= planned <= 90:
        print("  WARN: planned length is outside the 60-90 s target")


if __name__ == "__main__":
    main()
