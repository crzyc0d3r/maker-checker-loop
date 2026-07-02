"""The checker agent: grades the workspace against independent signals.

The checker never edits anything. It only produces findings, and those
findings become the maker's next instructions. In a real deployment this role
belongs to a second agent (ideally backed by a different model) scoring
against tests, linters, and other signals the maker cannot game.
"""
import re

from .workspace import WORKSPACE_DIR


class Checker:
    """Runs every check and returns a list of finding dicts."""

    def review(self):
        findings = []
        findings += self._check_version_consistency()
        findings += self._check_tests_exist()
        findings += self._check_tests_pass()
        return findings

    # -- helpers -----------------------------------------------------------

    def _read(self, rel):
        path = WORKSPACE_DIR / rel
        return path.read_text(encoding="utf-8") if path.exists() else None

    def _app_version(self):
        src = self._read("app.py") or ""
        match = re.search(r'__version__\s*=\s*"([^"]+)"', src)
        return match.group(1) if match else None

    def _meta_version(self):
        src = self._read("meta.cfg") or ""
        match = re.search(r"version\s*=\s*(\S+)", src)
        return match.group(1) if match else None

    # -- individual checks -------------------------------------------------

    def _check_version_consistency(self):
        app_v, meta_v = self._app_version(), self._meta_version()
        if app_v and meta_v and app_v != meta_v:
            return [{
                "id": "stale-version",
                "severity": "minor",
                "message": f"meta.cfg says {meta_v} but app.py says {app_v}.",
                "instruction": "Update the version in meta.cfg to match app.py.",
            }]
        return []

    def _check_tests_exist(self):
        if not (WORKSPACE_DIR / "tests" / "test_app.py").exists():
            return [{
                "id": "missing-test",
                "severity": "major",
                "message": "No test file covers app.add().",
                "instruction": "Add tests/test_app.py with cases for add().",
            }]
        return []

    def _check_tests_pass(self):
        test_src = self._read("tests/test_app.py")
        app_src = self._read("app.py")
        if test_src is None or app_src is None:
            return []
        module = {}
        exec(app_src, module)  # toy runner; real loops shell out to pytest
        scope = {"app_add": module["add"]}
        try:
            exec(test_src, scope)
            scope["run_all"]()
        except AssertionError as exc:
            return [{
                "id": "failing-test",
                "severity": "major",
                "message": f"Unit tests fail: {exc}",
                "instruction": "Fix the arithmetic bug in app.add().",
            }]
        return []
