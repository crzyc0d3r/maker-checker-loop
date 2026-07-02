"""Durable loop state: lives on disk, not in any model's context window.

The agents forget everything between runs; these files do not. Every turn
reads the state first and writes back to it last, which is what lets a loop
pick up across days instead of resetting every session.
"""
import json
import time
from pathlib import Path

STATE_DIR = Path("state")


class LoopState:
    path = STATE_DIR / "loop_state.json"
    log_path = STATE_DIR / "loop_log.md"

    def __init__(self, data):
        self.data = data

    @staticmethod
    def _fresh():
        return {"iteration": 0, "open": [], "resolved": [], "history": []}

    @classmethod
    def reset(cls):
        STATE_DIR.mkdir(exist_ok=True)
        cls.path.write_text(json.dumps(cls._fresh(), indent=2), encoding="utf-8")
        cls.log_path.write_text("# Loop run log\n\n", encoding="utf-8")

    @classmethod
    def load(cls):
        STATE_DIR.mkdir(exist_ok=True)
        if cls.path.exists():
            return cls(json.loads(cls.path.read_text(encoding="utf-8")))
        return cls(cls._fresh())

    def save(self):
        self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")

    def record_turn(self, findings, fixed):
        """Persist what happened this turn to both the JSON state and the log."""
        self.data["iteration"] += 1
        self.data["open"] = [f["id"] for f in findings if f["id"] not in fixed]
        self.data["resolved"] += fixed
        self.data["history"].append({
            "iteration": self.data["iteration"],
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "findings": [f["id"] for f in findings],
            "fixed": fixed,
        })
        self.save()
        with self.log_path.open("a", encoding="utf-8") as fh:
            fh.write(f"## Iteration {self.data['iteration']}\n\n")
            if not findings:
                fh.write("- clean pass, no findings\n")
            for finding in findings:
                mark = "x" if finding["id"] in fixed else " "
                fh.write(f"- [{mark}] `{finding['id']}` ({finding['severity']}): "
                         f"{finding['message']}\n")
            fh.write("\n")
