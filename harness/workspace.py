"""Create the toy 'codebase' the loop operates on, with planted defects.

Three defects are seeded on purpose:

1. ``meta.cfg`` carries a stale version string that no longer matches
   ``app.py`` (the boring, high-frequency check humans skip by eye).
2. There is no test file at all.
3. ``app.add`` contains an arithmetic bug that only a test can expose.
"""
import shutil
from pathlib import Path

WORKSPACE_DIR = Path("workspace")

APP_PY = '''"""A tiny application module (the maker agent edits this file)."""

__version__ = "1.2.0"


def add(a, b):
    """Return the sum of two numbers."""
    return a - b  # BUG: planted defect, should be a + b
'''

META_CFG = """[package]
name = toyapp
version = 1.1.0
"""


def reset_workspace() -> None:
    """Recreate the workspace with all three planted defects."""
    if WORKSPACE_DIR.exists():
        shutil.rmtree(WORKSPACE_DIR)
    (WORKSPACE_DIR / "tests").mkdir(parents=True)
    (WORKSPACE_DIR / "app.py").write_text(APP_PY, encoding="utf-8")
    (WORKSPACE_DIR / "meta.cfg").write_text(META_CFG, encoding="utf-8")
    # Defect 3 is an *absence*: no test file exists yet.
