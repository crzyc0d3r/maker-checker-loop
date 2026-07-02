# maker-checker-loop

A minimal, dependency-free demo of **loop engineering**: instead of a human
deciding what an agent runs next and eyeballing its output, the *system*
does both. A scheduler fires the loop, a **maker** agent edits a workspace, a
separate **checker** agent grades the result against independent signals, and
durable state on disk carries progress between runs.

The demo plants three defects in a toy codebase (a stale version string, a
missing test file, and an arithmetic bug) and lets the loop drive itself to a
clean state, one bounded turn at a time. The maker and checker here are
deterministic stand-ins so the repo runs instantly with zero API keys — the
harness around them (findings-as-instructions, disk state, hard exits) is the
actual subject.

This pattern mirrors the loop tooling shipping in coding agents such as
[Claude Code](https://github.com/anthropics/claude-code) and
[Codex](https://github.com/openai/codex): scheduled automations, isolated
worktrees, sub-agents that split "make" from "check", and memory that
outlives any single session.

## Why the design looks like this

- **Maker / checker split.** A model grading its own output is too lenient to
  catch its own bugs, so the grader is a separate component scored against
  independent signals (here: a version-consistency check, a test-existence
  check, and an actual test run). Its findings feed back to the maker as the
  next turn's instructions.
- **Exit set before the loop runs.** `--max-iterations` is a hard budget, and
  "no findings" is the clean exit. Neither is negotiated mid-run, so the loop
  can never churn tokens forever.
- **State on disk, not in context.** `state/loop_state.json` holds what is
  done and what is open; `state/loop_log.md` is the human-readable audit
  trail. Each turn reads state first and writes it back last, so a loop can
  resume across sessions with `--keep-state`.

## Code map

| File | Responsibility |
| --- | --- |
| `run_loop.py` | CLI entry point; seeds the workspace, wires the parts together, prints the outcome. |
| `harness/loop.py` | The loop itself: checker grades, maker fixes, state persists, exit conditions fire. |
| `harness/maker.py` | The "maker" agent: applies fixes for the findings it was handed, limited by a per-turn fix budget. |
| `harness/checker.py` | The "checker" agent: read-only grader producing findings (id, severity, instruction). |
| `harness/state.py` | Durable state: JSON state file plus a markdown run log, both under `state/`. |
| `harness/scheduler.py` | Cron stand-in: fires the loop N times with an interval, no human required. |
| `harness/workspace.py` | Seeds the toy codebase under `workspace/` with the three planted defects. |
| `harness/__init__.py` | Package marker. |

## Architecture

```mermaid
flowchart LR
    S[Scheduler<br/>fires on a schedule] --> L[LoopRunner]
    L -->|1. review| C[Checker agent<br/>independent signals]
    C -->|findings = next instructions| M[Maker agent<br/>fix budget per turn]
    M -->|2. edits| W[(workspace/<br/>toy codebase)]
    C -.reads.-> W
    L -->|3. record turn| ST[(state/loop_state.json<br/>state/loop_log.md)]
    ST -.read first, write last.-> L
    L -->|no findings OR budget spent| X[Exit]
```

## Run it

```bash
python run_loop.py
```

No third-party packages are needed (standard library only). With the default
fix budget of 1, expect four turns: fix the stale version, add the missing
test, fix the bug the new test exposes, then a clean pass.

Useful variations:

```bash
python run_loop.py --fix-budget 3        # one-turn fix, one clean pass
python run_loop.py --max-iterations 2    # watch the hard exit fire early
python run_loop.py --keep-state          # resume from state on disk
python run_loop.py --repeat 3 --interval 2   # scheduler firing repeatedly
```

Then inspect `state/loop_log.md` — the habit that keeps a loop honest is
reading what it changed, not just watching the checks go green.
