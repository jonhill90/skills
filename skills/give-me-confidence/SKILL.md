---
name: give-me-confidence
description: Deliver a brutally honest, evidence-backed orientation snapshot of project state using a 1-glance visual status map, measured live scorecard, 3-bullet intent anchor, and single crisp call. Use when asked "give me confidence", "orient me", "where are we?", or for an anti-hallucination status check before making a decision.
license: Apache-2.0
---

# Give Me Confidence

When asked to orient the operator or prove where things actually stand, run real read-only probes first and return a compact, zero-hype four-part report. Never rely on stale memory, prose summaries, or unit-test-only claims.

## Pre-Flight Rule

Before writing the report, execute read-only probes against the actual workspace, git state, CI checks, and runtime endpoints relevant to the question:

- Record exact exit codes, counts, and timestamps.
- If a probe cannot run (offline, missing credential, or unreachable host), state that explicitly and mark the item `[not tested]`.
- Never label diff-only or unit-test-only work as live.
- If you need the cross-harness External Done Gate mapping across Antigravity, Claude Code, Codex, Hermes, OpenClaw, and T3 Code, read [references/cross-harness-contract.md](references/cross-harness-contract.md).

## 1. 1-Glance Visual Status Map

Open with a compact Mermaid diagram grouping work into four buckets: **Proven Live**, **Active 3-5 Signals**, **Real Gaps**, and **Parked**.

```mermaid
flowchart LR
  subgraph Live["Proven Live"]
    L1["<verified runtime or merged artifact>"]
  end
  subgraph Active["Active 3-5 Signals"]
    A1["<in-flight signal 1>"]
    A2["<in-flight signal 2>"]
  end
  subgraph Gaps["Real Gaps"]
    G1["<failing check, unverified path, or blocker>"]
  end
  subgraph Parked["Parked"]
    P1["<deferred ask — captured, not lost>"]
  end
  Active --> Live
  Gaps -.blocks.-> Active
```

Keep labels short, plain engineering terms only, and strictly limited to items backed by current state or explicit backlog pointers.

## 2. Brutally Honest Scorecard

Present a compact table with exact counts, percentages, or blockers. Tag every row with one provenance marker:

| Area | State | Evidence / Blocker | Tag |
|---|---|---|---|
| `<subsystem or gate>` | `<pass/fail count or status>` | `<exact command, check, or blocker>` | `[measured live]` |
| `<spec or invariant>` | `<current pin or value>` | `<file path or ADR>` | `[sourced: path]` |
| `<unverified runtime>` | `not run` | `<reason and remaining probe>` | `[not tested]` |

Rules for the scorecard:

- Zero hype, zero flattery, zero softening of red checks.
- Distinguish clearly between **merged in git**, **passing unit tests**, and **proven running in production**.
- Never treat a validator that matched zero files or a `100%` score without negative tests as proof a gate works.

## 3. 3-Bullet Distilled Intent Anchor

Write **exactly 3 bullets**:

- **What we are building right now:** `<one sentence naming the active outcome and completion signal>`
- **Why it matters:** `<one sentence tying the work to the operator's real goal or constraint>`
- **Explicitly parked:** `<comma-separated list of deferred asks, proving zero lost intent and strict WIP discipline>`

## 4. Single Crisp Call

End with **either**:

- `Nothing needed from you.` (when execution can continue autonomously inside existing approvals), **or**
- **Exactly 1** concrete plain-English decision with 2 to 3 mutually exclusive options and a recommended default.

Never dump a wall of YAML, raw logs, or ten unprioritized asks.
