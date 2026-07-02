"""Entry point: run the maker-checker loop over the toy workspace."""
import argparse

from harness.checker import Checker
from harness.loop import LoopRunner
from harness.maker import Maker
from harness.scheduler import run_on_schedule
from harness.state import LoopState
from harness.workspace import WORKSPACE_DIR, reset_workspace


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a maker-checker agent loop.")
    parser.add_argument("--max-iterations", type=int, default=6,
                        help="Hard stop for the loop (the exit you set before it runs).")
    parser.add_argument("--fix-budget", type=int, default=1,
                        help="Max findings the maker may fix per turn.")
    parser.add_argument("--repeat", type=int, default=1,
                        help="How many times the scheduler fires the loop.")
    parser.add_argument("--interval", type=float, default=0.0,
                        help="Seconds between scheduled runs.")
    parser.add_argument("--keep-state", action="store_true",
                        help="Resume from state on disk instead of starting fresh.")
    args = parser.parse_args()

    if not args.keep_state:
        reset_workspace()
        LoopState.reset()
        print(f"Seeded a fresh toy workspace at {WORKSPACE_DIR}/ (3 planted defects).")

    state = LoopState.load()
    runner = LoopRunner(
        maker=Maker(fix_budget=args.fix_budget),
        checker=Checker(),
        state=state,
        max_iterations=args.max_iterations,
    )

    results = run_on_schedule(runner.run, times=args.repeat,
                              interval_seconds=args.interval)

    print()
    for i, result in enumerate(results, start=1):
        print(f"Scheduled run {i}: {result.reason} after {result.iterations} iteration(s).")
    print(f"State file: {state.path}")
    print(f"Run log:    {state.log_path}")


if __name__ == "__main__":
    main()
