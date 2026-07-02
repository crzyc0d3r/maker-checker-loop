"""The loop itself: checker grades, maker fixes, state persists, exit fires.

The two safety properties argued for here:

* maker and checker are separate objects with separate responsibilities, so
  the model never grades its own work;
* the exit condition (``max_iterations`` plus "no findings") is decided
  before the loop runs, never while it is running.
"""
from dataclasses import dataclass


@dataclass
class LoopResult:
    reason: str
    iterations: int


class LoopRunner:
    def __init__(self, maker, checker, state, max_iterations: int = 6):
        self.maker = maker
        self.checker = checker
        self.state = state
        self.max_iterations = max_iterations

    def run(self) -> LoopResult:
        for turn in range(1, self.max_iterations + 1):
            findings = self.checker.review()

            if not findings:
                self.state.record_turn([], [])
                return LoopResult("all checks clean", turn)

            print(f"[turn {turn}] checker found {len(findings)} issue(s):")
            for finding in findings:
                print(f"  - {finding['id']} ({finding['severity']}): "
                      f"{finding['message']}")

            # The checker's findings become the maker's next instructions.
            fixed = self.maker.work(findings)
            print(f"[turn {turn}] maker fixed: "
                  f"{', '.join(fixed) if fixed else 'nothing'}")

            self.state.record_turn(findings, fixed)

            if not fixed:
                return LoopResult("maker could not act on any finding", turn)

        return LoopResult("iteration budget exhausted (hard exit)",
                          self.max_iterations)
