---
name: honest-verification-gate
description: Enforce external executable done gates, cross-family read-only review, and explicit provenance tags on every engineering claim. Use before declaring any task done, opening a PR, merging a branch, or summarizing measured results.
license: Apache-2.0
---

# Honest Verification Gate

Never declare work complete from prose assertions or a builder's self-grade. Require external executable proof run after the last edit, independent cross-family verification, and explicit provenance on every claim.

## 1. Provenance Tags

Tag every factual or status claim with one of four markers:

| Tag | Meaning | Required Evidence |
|---|---|---|
| `[measured live]` | Verified by executing a command or live check now | Exact command, exit code, and summarized output |
| `[sourced: path]` | Quoted or derived from a canonical file, ADR, or primary doc | Exact repository path, line range, or URL |
| `[not tested]` | Designed, written, or reasoned about but not executed | Explicit reason and what remains to run |
| `[agent pick]` | Engineering judgment where no primary source dictates the choice | Brief rationale and trade-off |

Never label diff-only or unit-test-only work as live. Never accept unverified ceiling scores (for example 100% pass rates without negative test cases) as proof a gate works.

## 2. External Executable Done Gate

Run every check **after** the last file edit and **outside** author prose claims:

1. Use `set -o pipefail` whenever piping test or validator output into `head`, `tail`, or `grep` so non-zero exit codes are never masked.
2. Run repository validators, linters, type checks, and unit tests directly. Record exact pass/fail counts.
3. Verify negative cases for new validators: prove the check fails on known-bad input before trusting a clean run.
4. Keep acceptance tests immutable during the implementation step; changes to tests belong in a clearly called-out diff section.

## 3. Cross-Family Review Protocol

Pair every substantive diff with a read-only verifier from a different model family when available:

- Supply the **full untruncated diff** (or committed diff path and `sha256`), the done-gate output, and 3 to 5 explicit correctness invariants.
- Never pass truncated `head -n 200` slices that hide trailing regressions.
- Require a closed verdict enum: `PASS`, `FAIL`, `BLOCKED`, or `ESCALATE`.
- Resolve every `FAIL` finding and re-run the done gate before requesting re-review.

## 4. Merge Discipline

Merge only when all three conditions hold:

1. Continuous integration checks are green on the current head SHA.
2. An independent reviewer has stamped `PASS` for that exact head SHA.
3. No unresolved safety, secret, or public-repository leak findings remain.

Never bypass checks with admin overrides or silent auto-merge flags.

## 5. Typed Receipt Format

Close every verified slice with a compact receipt:

```text
Disposition: PASS | FAIL | BLOCKED | ESCALATE
Base SHA:    <sha>
Commit SHA:  <sha>
Diff SHA256: <hex>
Checks:      <command> -> exit <code> (<summary>) [measured live]
Untested:    <none | list> [not tested]
```

## 6. Anti-Patterns to Reject

- Piping test runs through `| tail` without `set -o pipefail`.
- Reporting "tests pass" without running them after the final edit.
- Labeling a command or environment step "blocked on owner" without checking available tooling and citing the exact error message.
- Treating a validator that matched zero files as a clean pass.
