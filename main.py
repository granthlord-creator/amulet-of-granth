"""Launch The Amulet of Granth.

    python main.py             # title screen (continue / new game)
    python main.py --seed 42   # start a new run with a fixed seed
"""

import argparse
import os

from granth.app import run


def main() -> None:
    parser = argparse.ArgumentParser(description="The Amulet of Granth")
    parser.add_argument("--seed", type=int, default=None, help="start a new run with this map seed")
    parser.add_argument("--smoke-test", metavar="PNG", default=None,
                        help="render 90 frames, save a screenshot and exit (used by CI)")
    args = parser.parse_args()
    if args.smoke_test:
        os.environ.setdefault("GRANTH_SAVE_DIR", os.path.join(os.path.dirname(os.path.abspath(args.smoke_test)), "smoke-save"))
        run(seed=1, max_frames=90, screenshot=args.smoke_test,
            script=[("action", ("wait",)), ("peek", True)])
        print("smoke test OK")
        return
    run(seed=args.seed)


if __name__ == "__main__":
    main()
