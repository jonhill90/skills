---
name: prompt-context-compiler
description: Compile raw intent into dependency-checked, context-engineered, verification-gated agent briefs with tiered model routing. Use before delegating work to any subagent, worker thread, or external coding agent harness.
license: Apache-2.0
---

# Prompt & Context Compiler

Never forward raw conversational chat as a worker prompt. Compiling intent into explicit task organization, context pointers, invariants, and external checks avoids serialized parallel work, self-grading bias, and context pollution.

## 1. Pre-Delegation Gate

- **Execute trivial diffs directly.** If a change fits in one sentence with no cross-system risk, skip subagent overhead and do it directly.
- **Check coordination tax before fanning out.** Adding agents only helps across independent dependency branches with zero shared writable files. On sequential, tool-heavy tasks, keep one writer.
- **Explore first, ask second.** Resolve repo-discoverable facts before briefing. Escalate only genuine preference or trade-off decisions with 2 to 4 mutually exclusive options and a recommended default.

## 2. Context Engineering Rules

- **Right altitude.** Load the smallest high-signal token set. State what, why, target interfaces, and boundaries without brittle step-by-step micromanagement.
- **Point, do not paste.** Pass exact repository paths (`path:line`) rather than copying existing code or truncated `head -n 200` snippets. Keep reference links one level deep and add a "read when" cue for optional files.
- **Static-to-volatile ordering.** Place immutable rules, schemas, and standing invariants first, and volatile task state, live output, and timestamps last to protect prefix caching.
- **Compact outputs without losing errors.** Keep full logs on disk on non-zero exits, strip routine CLI boilerplate, preserve unified diffs lossless, and return distilled receipts (1k to 2k tokens).

## 3. Seven-Part Brief Contract

Include every part before delegating a bounded slice:

1. **Objective and why.** One or two sentences naming the concrete engineering outcome and observable completion signal.
2. **Isolated workspace and scoped pointers.** Exact worktree path and branch (one vertical slice and one writer per worktree, zero overlapping files) plus one-hop target paths and pre-verified facts.
3. **Hard invariants.** Code-enforced guardrails: open-source license policy, zero secret printing, untrusted external input handling, public-repo hygiene (no private hostnames, private IPs, or personal paths — use RFC 5737 test IPs and `example.com` / `example.test`), and plain engineering naming.
4. **Explicit non-goals and test integrity.** Subsystems not to touch. Builders must not delete, skip, or weaken acceptance tests in the same step to manufacture a pass.
5. **Loop bounds and escalation stop rule.** Explicit retry cap (for example `max_fix_rounds = 2`), budget ceiling, and blocked stop condition.
6. **External executable done gate.** Deterministic commands (`pytest`, lint, build, validators) that run after the last edit with `set -o pipefail` so piped output never hides non-zero exit codes.
7. **Typed output contract.** Closed disposition enum (`PASS | FAIL | BLOCKED | ESCALATE`), commit SHA, `committed_diff_sha256`, changed file list, post-edit measured check counts, and any untested items.

## 4. Tiered Model Routing

Route work by capability and cost, and pair builders with a different model family for verification to reduce confirmation bias:

| Tier | Typical Engine | Target Workload | Guardrail |
|---|---|---|---|
| **Tier 0** | Local classifier / embedding model | Triage, entity extraction, policy pre-screen, hybrid RAG | Deterministic regex runs before model gates |
| **Tier 1** | Fast, cost-efficient worker model | Heavy reads, research sweeps, refactors, parallel slices | One isolated worktree per concurrent writer |
| **Tier 2** | High-rigor reasoning model | Architecture specs, schema design, primary-source audits | Separate evidence gathering from adoption decisions |
| **Tier 3** | Cross-family read-only judge | Diff review, invariant checks, security review | Pass full untruncated diff path and done-gate receipt |

## 5. Anti-Drift Rules

- **Reconcile, do not replay.** Safe read-only operations may retry. Mutating actions with uncertain outcomes must record the call ID and reconcile fresh state before re-running.
- **Exact-target approvals.** Bind approvals to exact action, arguments, and target. Revoke pre-approval if the target drifts or the runner crashes.
- **Smallest fix first.** Address recurring misses in order: one sentence in standing rules, then a focused skill, then a deterministic validator or hook.
- **Measure reliability across runs.** Judge recurring loops by `pass^k` (all `k` runs pass), not single-run `pass@1`.
