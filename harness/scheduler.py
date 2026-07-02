"""A stand-in for cron-style automations that kick loops off on a schedule.

In real setups this is a cron entry, a CI schedule, or the automation feature
of your coding agent. Here it is just a timed repeat, which is enough to show
that nothing about the loop requires a human to press enter.
"""
import time


def run_on_schedule(job, times: int = 1, interval_seconds: float = 0.0):
    """Run ``job`` repeatedly, like a scheduled automation firing."""
    results = []
    for i in range(times):
        if i > 0 and interval_seconds:
            time.sleep(interval_seconds)
        results.append(job())
    return results
