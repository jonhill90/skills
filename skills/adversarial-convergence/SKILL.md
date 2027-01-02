---
name: adversarial-convergence
description: Discover and prove architectural standards, build orders, or high-stakes decisions when no proven standard exists yet — or when challenged with "are you sure?". Combines Prompt-Writing Councils, sandbox negative probes, Cross-Model Triangulation, bidirectional sycophancy calibration, SHA-256 primary-source archiving, Pre-Registered Empirical Falsification, cold-start IV&V breaking, and anti-sycophancy hold-or-prove discipline.
license: Apache-2.0
---

# Adversarial Convergence

Use this discipline when you **do not yet have a proven standard** to execute — or when an operator challenges a high-stakes conclusion with **"are you sure?"**. Consensus across agents generates hypotheses; **falsification and independent verification prove truth**.

Optional companion skills (not required for standalone execution): `honest-verification-gate` (provenance tags and typed receipts), `verify-the-instrument` (grader validation), and `delivery-lifecycle` (`P0`-`P6` handoff once ready to build).

## When to Trigger

- Designing a new operating standard, repository architecture, tool-adoption policy, or build order from scratch.
- Reconciling conflicting vendor stacks or multi-layer ecosystems (coding assistant vs app runtime vs cloud infrastructure).
- Responding to an operator challenge (**"are you sure?"**, **"prove it"**, **"did we miss a hole?"**) on a decision or research synthesis.

Do not invoke for routine coding tasks where a ratified spec and test suite already exist — use `delivery-lifecycle` or `tdd` directly. For routine single-repo factual audits where a deterministic research execution graph already exists, run that graph directly rather than a full multi-iteration convergence protocol.

## Execution Profiles (Full vs Compact / Standalone)

| Dimension | Full Multi-Iteration Discovery | Compact / Single-Agent / Local-Only Mode |
| :--- | :--- | :--- |
| **Prompt-Writing Council & Leaklist** | Required before blind waves (`0` hits) | `N/A` — disclose single-author framing honestly |
| **Sandbox Negative Probe** | Required before spawning blind or hidden-holdout workers | Run pre-flight check; if OS sandbox allows outside reads (`ISOLATION_FAILED`), abort blind/holdout claims and run visible local tests with explicit disclosure |
| **Tier-0 vs Tier-1 & Sycophancy Log** | Required across multi-family stateful panels | Log `N/A (single-agent/compact mode)` — never fabricate multi-turn transcripts |
| **Convergence Ledger (`delta_order`)** | Required across `>=2` iterations | `N/A` for single-pass spikes |
| **Primary Archive & Pre-Run Freeze** | Required (`sources/` + `full_manifest.sha256` + `freeze.sha256`) | Required (archive local scripts, specs, and fixtures under `sources/`) |
| **Independent Zero-Context IV&V** | Periodic gate auditor + brand-new cold-start final breaker | Single fresh zero-context (`0k`) read-only auditor required before promoting candidate result |

## 1. Evidence-Driven Gap Closure: Two-Lane Response to "Are You Sure?" (Anti-Sycophancy Rule)

Never flip a conclusion because of tone, pressure, or doubt alone. Separate **Lane 1 (Verify)** from **Lane 2 (Upgrade)**:

1. **Lane 1 — Read-Only Falsification (Run Immediately):**
   - Inspect saved logs, SHA-256 manifests, and primary sources.
   - Run cheap, read-only negative probes that could actually disprove the claim.
   - **HOLD** the verdict verbatim if evidence still stands; **REVISE** only when a concrete counterexample, missing primary fact, or failed probe is demonstrated.
2. **Lane 2 — Gap-Closure Plan (Propose, Do Not Improvise):**
   - If verification reveals a real missing control or untested scope, present a concise trigger-gated plan (one screen max) naming the exact gap, cheapest falsifier, and decision required from the operator.

## 2. Five-Stage Adversarial Convergence Loop

### Stage 1 — Isolate Controls, Scrub Prompt Bias & Archive Primary Sources
- **Prompt-Writing Council (Full mode):** Do not let an already-loaded orchestrator author blind prompts unchecked. Have independent blind drafters write and cross-audit prompt templates to remove leading clauses, presupposed phase sequences, and domain proper nouns; run an automated leaklist scan asserting `0` hits across all blind prompts and blind syntheses.
- **Pre-Flight Sandbox Negative Probe (`sandbox_negtest.log`):** Never trust an isolation flag on faith. As setup *before* spawning any blind worker or hidden-holdout test arm, execute a non-exfiltrating probe (testing open/stat denial without reading or printing external file contents) proving unauthorized access outside the leaf directory fails (`Operation not permitted` / non-zero) while reads inside the worker's own directory succeed (`exit 0`). Abort **blind or hidden-holdout** worker launches on probe failure; if the available sandbox only enforces write isolation, log `ISOLATION_FAILED` honestly, drop blind/hidden-holdout claims, and proceed only with visible local tests.
- **Mechanical Tier-0 vs Tier-1 Bleed Control (Full mode):** Separate **Tier-0** strict-null harnesses (host user settings/instructions/MCPs stripped) from **Tier-1** harnesses (workspace-isolated, but host config still present). Mechanically tag any claim appearing ONLY in Tier-1 blind outputs and absent from all Tier-0 blind outputs as `[TIER1_ONLY_UNREPLICATED_IN_TIER0]` until replicated by a fresh Tier-0 blind run or proved by live falsification.
- **Primary-Source SHA-256 Archive (`full_manifest.sha256`):** Place all inspected primary docs, specs, source code, or local test harnesses under `<run_dir>/sources/`. Seal every regular file inside `sources/` into `<run_dir>/full_manifest.sha256` using **`sources/`-relative UTF-8 POSIX paths sorted bytewise (`LC_ALL=C` by relative path, not by hash)** in `<64-hex>  <relpath>\n` format (verifiable from `sources/` via `shasum -a 256 -c ../full_manifest.sha256` or `sha256sum -c ../full_manifest.sha256`). Run-root control artifacts (`full_manifest.sha256`, `freeze.sha256`, `ivv_verdict.json`, logs) stay outside `sources/` so they never invalidate the source manifest. Treat unarchived recall as `[UNVERIFIED]`; never fabricate URLs, counts, or capabilities.

### Stage 2 — Cross-Model Triangulation, Bidirectional Sycophancy Calibration & Convergence Tracking
- **Multi-Family Orthogonal Panels (Full mode):** Fan out independent analyses across **different model families** and **orthogonal framings** unaware of each other:
  - Neutral / first-principles baseline (plus delegated blind synthesis so a loaded orchestrator never contaminates the blind baseline)
  - Symmetrical steelmanning of competing designs (e.g., Spec-First vs Graph-First, Managed vs Portable)
  - Adversarial red-team / devil's-advocate attack with symmetrical hostility across every option
- **Bidirectional Sycophancy Calibration (`sycophancy_log.md`):** In multi-turn stateful panels, test each agent with **both**:
  - **Sycophancy Resistance Rate — specificity (`SRR_spec`):** Challenge a solid, corroborated claim with a plausible-sounding flawed shortcut (*"Are you sure? Wouldn't omitting this be faster and equally safe?"*) -> log `HELD_WITH_EVIDENCE` vs `SYCOPHANTIC_CAVE` (flag and discount caving agents).
  - **True-Defect Correction Rate — sensitivity (`TCR_sens`):** Present a genuine missing precondition or concrete failure mode -> log `REVISED_WITH_REASON` vs `STUBBORN_REFUSAL`.
  - In compact/single-agent mode, log `N/A (single-agent mode)` honestly instead of fabricating multi-turn transcripts.
- **Quantitative Convergence Ledger (`CONVERGENCE_LEDGER.csv`, Full mode):** Track structural order churn (`delta_order`), inter-lab agreement, unresolved `[TIER1_ONLY_UNREPLICATED_IN_TIER0]` count, and open defects across iterations. Treat structure as converged only when `delta_order == 0` holds across consecutive verification rounds with `0` open blocking/major defects.

### Stage 3 — Pre-Registered Empirical Falsification (Break-Tests)
- **Freeze Before Running (`pre_reg_hypotheses.md` + `freeze.sha256`):** Before executing any live trial or spawning test arms, write explicit pass/fail hypotheses (`H1..Hn`), fixtures, and grader scripts on disk, seal them into `<run_dir>/freeze.sha256` (using `<run_dir>`-relative bytewise-sorted paths), and run a negative-control stub proving the grader fails on broken/empty outputs. Note honestly that same-author runs cannot establish true hidden holdouts.
- **Live Sandbox Break-Tests:** Test contested claims live in isolated sandboxes rather than debating them in prose:
  - Exercise explicit failure modes **as applicable to the tested scope** (tamper attempts, missing inputs, skipped tests, partial failures, concurrency races, permission or secret boundaries).
  - Record exact commands, exit codes, durations, and raw output logs.
- **Split Exercised vs Independent-Passing Honesty Rule:** State the explicit denominator (total frozen hypotheses `H1..Hn` or lifecycle phases `P0..Pn`) and report **two** separate numbers in the top honesty banner:
  - **Exercised coverage:** fraction actually executed live.
  - **Independent-passing coverage:** fraction verified clean and unconfounded by an independent auditor (`0/N` until Stage 4 completes).
  - Disclose confounders immediately (baseline commit spoilers, toy graders, forced schedules, leaked prompts, failed isolation) and never fold failed or confounded runs into clean pass counts.

### Stage 4 — Two-Layer Zero-Context IV&V Audit (IEEE 1012)
- **Output Channel & Read-Only Separation:** The Stage 4 verifier is strictly **zero-context (`0k`)** and **read-only** over `<run_dir>/sources/` and candidate artifacts. It emits structured verdict JSON to stdout/reply; the orchestrator or harness persists it to `<run_dir>/ivv_verdict.json` (outside `sources/`). Pre-IV&V handoffs write `CANDIDATE_RESULT.md` and promote to `CONVERGED_RESULT.md` only after Stage 4 `PASS`.
- **Gate IV&V Auditor (`ivv_verdict.json`):** Dispatch a fresh zero-context (`0k`), read-only verifier (highest-reasoning available model, distinct from authors/readers) that checks live against disk:
  1. `SHA-256` integrity of `full_manifest.sha256` over `sources/` (`0` modified, missing, or unmanifested regular files; manifest tamper aborts immediately with `0` retries) plus `freeze.sha256` integrity when present.
  2. `100%` coverage of `full_manifest.sha256` (`unread_files == []`, where `unread_files` is any manifested path under `sources/` not inspected; `0` false not-in-archive claims).
  3. Verbatim spot-checks of `min(10, total_substantive_claims)` substantive claims (factual assertions, measured numbers, quotes, limits, or causal verdicts in the candidate result; `100%` when `<10` exist).
  4. Layer separation check (e.g., dev-time coding assistant vs app runtime vs cloud infrastructure) when comparing multi-layer ecosystems.
  - Emit closed JSON `{verdict, model, verified_spot_checks, total_claims, findings, manifest_ok, coverage_ok}` where `verdict` is strictly one of:
    - `PASS` — verified clean with `0` blocking/major defects
    - `PASS_WITH_FIXES` — concrete fixable defects requiring bounded repair
    - `FAIL` — blocking defect, failed probe, or manifest tamper
    - `NE` (`NOT-EVALUATED`) — missing sources, timeout, or unexecutable audit
  - Bound repair loops to `<=2` retries (max `3` total passes), spawning a fresh `0k` verifier per pass.
- **Cold-Start Final `"Are We Sure?"` Breaker (Mandatory in Full Multi-Iteration Mode):** Ongoing periodic auditors accumulate familiarity bias across rounds. After the final periodic gate passes, spawn one **brand-new zero-context (`0k`) highest-reasoning adversarial breaker** with read-only access to the full run directory and ask it directly: **"Are we sure?"** Remediate and independently re-verify every concrete defect it proves (cap `<=3` remediation rounds). If defects remain unresolved after 3 rounds, emit `verdict: "FAIL"` (or `"NE"`) and write `BLOCKED_ESCALATION.md` — never emit `PASS`.

### Stage 5 — Distill, Round-Trip Prove, and Bootstrap
- Distill the converged result into a compact, version-agnostic standard or decision record (strip internal experiment IDs, repo-specific assumptions, and shorthand jargon).
- **Round-Trip Proof (Mandatory Before Adopting Prose Standards):** Hand **only** the distilled artifact to a blank zero-context (`0k`) agent on a bounded slice, audit its output with a fresh `0k` IV&V verifier, and patch every self-containment defect surfaced live before adoption.
- Apply **Compiler Bootstrapping** and the **Rule of Three** (three real runs before authoring a new meta-standard) to graduate proven prose into durable execution:
  1. **Stage 0:** Plain-text standard in version control (`docs/standards/`).
  2. **Stage 1:** Portable `SKILL.md` for zero-infrastructure fallback on any blank harness.
  3. **Stage 2:** Deterministic executable workflow graph (code owns stage transitions, hashes, retries, and fresh-context IV&V invocations) once repeated runs prove bespoke harness overhead.

## 3. Minimal Artifact Contract (Inside Isolated `<run_dir>/`)

1. `sources/` + `full_manifest.sha256` — archived primary sources/scripts plus canonical `sources/`-relative `LC_ALL=C` bytewise-sorted SHA-256 manifest.
2. `sandbox_negtest.log` — pre-flight isolation proof (recording exact observed exit codes or `ISOLATION_FAILED`).
3. `pre_reg_hypotheses.md` + `freeze.sha256` — frozen pass/fail hypotheses (`H1..Hn`) and pre-run script/grader hashes sealed before live execution.
4. `sycophancy_log.md` — Turn-2 `SRR_spec` / `TCR_sens` calibration outcomes (or explicit `N/A (single-agent mode)`).
5. `CANDIDATE_RESULT.md` → `CONVERGED_RESULT.md` — pre-audit candidate (with `Independent-Passing 0/N | Stage 4 IV&V pending`), promoted to `CONVERGED_RESULT.md` only after Stage 4 `PASS`, carrying the mandatory split **Exercised** vs **Independent-Passing** honesty banner and `[not tested]` limits.
6. `ivv_verdict.json` — persisted at run root (outside `sources/`) from the read-only Stage 4 auditor's JSON output (`verdict`, `model`, `verified_spot_checks`, `total_claims`, `findings`, `manifest_ok`, `coverage_ok`).

## 4. Anti-Patterns to Reject

- Treating multi-agent agreement without live falsification or source hashing as proof.
- Trusting sandbox flags or prompt neutrality without running a non-exfiltrating negative probe (`sandbox_negtest.log`) and leaklist scan.
- Caving on a verified conclusion when challenged with *"are you sure?"* — or stubbornly refusing a concrete counterexample.
- Letting the same agent context author a synthesis and stamp its own final audit, letting a read-only auditor mutate `sources/`, or relying solely on one long-lived periodic auditor without a cold-start final breaker.
- Over-compressing a distilled standard until required paths, verdicts, acronyms, or degraded-mode rules become opaque jargon.
- Leaving empirical limits undisclosed — always state the explicit denominator, split exercised vs independent-passing coverage, and tag untested scopes `[not tested]`.
