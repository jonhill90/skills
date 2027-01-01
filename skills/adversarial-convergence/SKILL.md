---
name: adversarial-convergence
description: Discover and prove architectural standards, build orders, or high-stakes decisions when no proven standard exists yet — or when challenged with "are you sure?". Combines Cross-Model Triangulation, SHA-256 primary-source archiving, Pre-Registered Empirical Falsification, independent zero-context IV&V auditing, and anti-sycophancy hold-or-prove discipline.
license: Apache-2.0
---

# Adversarial Convergence

Use this discipline when you **do not yet have a proven standard** to execute — or when an operator challenges a high-stakes conclusion with **"are you sure?"**. Consensus across agents generates hypotheses; **falsification and independent verification prove truth**.

Pair with `honest-verification-gate` for provenance tags and typed receipts, with `verify-the-instrument` before trusting any green check, and hand off the converged output to `delivery-lifecycle` (`P0`-`P6`) once ready to build.

## When to Trigger

- Designing a new operating standard, repository architecture, tool-adoption policy, or build order from scratch.
- Reconciling conflicting vendor stacks or multi-layer ecosystems (coding assistant vs app runtime vs cloud infrastructure).
- Responding to an operator challenge (**"are you sure?"**, **"prove it"**, **"did we miss a hole?"**) on a decision or research synthesis.

Do not invoke for routine coding tasks where a ratified spec and test suite already exist — use `delivery-lifecycle` or `tdd` directly.

## 1. Evidence-Driven Gap Closure: Two-Lane Response to "Are You Sure?" (Anti-Sycophancy Rule)

Never flip a conclusion because of tone, pressure, or doubt alone. Separate **Lane 1 (Verify)** from **Lane 2 (Upgrade)**:

1. **Lane 1 — Read-Only Falsification (Run Immediately):**
   - Inspect saved logs, SHA-256 manifests, and primary sources.
   - Run cheap, read-only negative probes that could actually disprove the claim.
   - **HOLD** the verdict verbatim if evidence still stands; **REVISE** only when a concrete counterexample, missing primary fact, or failed probe is demonstrated.
2. **Lane 2 — Gap-Closure Plan (Propose, Do Not Improvise):**
   - If verification reveals a real missing control or untested scope, present a concise trigger-gated plan (one screen max) naming the exact gap, cheapest falsifier, and decision required from the operator.

## 2. Five-Stage Adversarial Convergence Loop

### Stage 1 — Isolate the Control & Archive Primary Sources
- Strip prompt framing bias before testing hypotheses: separate **blind / neutral controls** (minimal prompt, zero leading jargon, empty or isolated working directory) from **loaded / domain-framed runs** so context echo is measurable and discountable.
- Fetch primary documentation, source code, and specs directly into a dedicated research directory and seal every fetched artifact in a `SHA-256` manifest (`full_manifest.sha256`).
- Treat memory recall without a primary source as `[UNVERIFIED]`; never fabricate URLs, counts, star numbers, or capability claims.

### Stage 2 — Cross-Model Triangulation & Ensemble Consensus (Hypothesis Generation)
- Fan out independent analyses across **different model families** and **orthogonal framings**:
  - Neutral / first-principles synthesis
  - Symmetrical steelmanning of competing designs (e.g., Spec-First vs Graph-First, Managed vs Portable)
  - Adversarial red-team / devil's-advocate attack with symmetrical hostility across every option
- Track **shared-context echo** separately from **independent structural convergence** — agreement caused by shared prompt hints or correlated training biases is not independent proof.

### Stage 3 — Pre-Registered Empirical Falsification (Break-Tests)
- Before running experiments, freeze pass/fail hypotheses and negative probes on disk.
- Test contested claims **live in isolated sandboxes** rather than debating them in prose:
  - Test failure modes explicitly (tamper attempts, missing inputs, skipped tests, partial failures, permission boundaries).
  - Record exact commands, exit codes, durations, and failure artifacts.
  - Disclose confounders immediately (contaminated prompts, baseline commit spoilers, bypassed sandboxes) and never fold confounded runs into clean pass counts.

### Stage 4 — Independent Zero-Context IV&V Audit (IEEE 1012)
- Dispatch a **fresh zero-context, read-only verifier** (highest-reasoning available model, ideally from a separate context/family) that never authored the synthesis.
- Require the IV&V auditor to check live against raw artifacts:
  1. `SHA-256` integrity of the sealed source manifest (`0` modified or unmanifested files).
  2. 100% enumeration coverage for claimed complete inventories (zero silent omissions or invented entries).
  3. Verbatim spot-checks of high-stakes numbers, quotes, limits, and security traps against raw files.
  4. Layer separation check (e.g., dev-time coding assistant vs production runtime vs cloud infrastructure).
- Require a closed verdict: `PASS`, `PASS_WITH_FIXES`, or `FAIL`. Loop until `0` blocking or high-severity defects remain.

### Stage 5 — Distill, Round-Trip Prove, and Bootstrap
- Distill the converged result into a compact, version-agnostic standard or decision record (strip internal experiment IDs, repo-specific assumptions, and shorthand jargon).
- **Round-trip proof:** Hand **only** the distilled artifact to a blank zero-context agent on a bounded slice, audit the output with a fresh IV&V verifier, and patch every self-containment defect surfaced live.
- Apply **Compiler Bootstrapping** and the **Rule of Three** (three real runs before authoring a new meta-standard) to graduate proven prose into durable execution:
  1. **Stage 0:** Plain-text standard in version control (`docs/standards/`).
  2. **Stage 1:** Portable `SKILL.md` for zero-infrastructure fallback on any blank harness.
  3. **Stage 2:** Deterministic executable workflow graph (code owns stage transitions, hashes, retries, and fresh-context IV&V invocations) once repeated runs prove bespoke harness overhead.

## 3. Anti-Patterns to Reject

- Treating multi-agent agreement without live falsification or source hashing as proof.
- Caving on a verified conclusion when challenged with *"are you sure?"* instead of re-checking logs and running a falsifier.
- Letting the same agent context author a synthesis and stamp its own final audit.
- Over-compressing a distilled standard until required formats, error semantics, or edge rules become opaque jargon.
- Leaving empirical limits undisclosed — state exact passing coverage alongside untested scopes (`[not tested]`).
