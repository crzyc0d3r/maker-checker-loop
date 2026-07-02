"""The maker agent: applies fixes for the findings it was handed.

This is a deterministic stand-in for a coding agent. The maker only ever sees
the checker's findings (its next instructions) and edits the workspace; it
never grades its own work. A ``fix_budget`` limits how much it may change per
turn, which is what makes the loop iterate visibly.
"""
import re

from .workspace import WORKSPACE_DIR

TEST_FILE = '''"""Tests for app.add (written by the maker agent)."""


def run_all():
    assert app_add(2, 3) == 5, "add(2, 3) should be 5"
    assert app_add(-1, 1) == 0, "add(-1, 1) should be 0"
    assert app_add(0, 0) == 0, "add(0, 0) should be 0"
'''


class Maker:
    def __init__(self, fix_budget: int = 1):
        self.fix_budget = fix_budget

    def work(self, findings):
        """Fix at most ``fix_budget`` findings; return the ids it acted on."""
        fixed = []
        for finding in findings[: self.fix_budget]:
            handler = getattr(self, "_fix_" + finding["id"].replace("-", "_"), None)
            if handler is not None:
                handler()
                fixed.append(finding["id"])
        return fixed

    # -- fix handlers, one per finding id -----------------------------------

    def _fix_stale_version(self):
        app_src = (WORKSPACE_DIR / "app.py").read_text(encoding="utf-8")
        version = re.search(r'__version__\s*=\s*"([^"]+)"', app_src).group(1)
        meta = WORKSPACE_DIR / "meta.cfg"
        src = re.sub(r"version = \S+", f"version = {version}",
                     meta.read_text(encoding="utf-8"))
        meta.write_text(src, encoding="utf-8")

    def _fix_missing_test(self):
        (WORKSPACE_DIR / "tests" / "test_app.py").write_text(TEST_FILE,
                                                             encoding="utf-8")

    def _fix_failing_test(self):
        app = WORKSPACE_DIR / "app.py"
        src = app.read_text(encoding="utf-8")
        src = src.replace(
            "return a - b  # BUG: planted defect, should be a + b",
            "return a + b",
        )
        app.write_text(src, encoding="utf-8")
