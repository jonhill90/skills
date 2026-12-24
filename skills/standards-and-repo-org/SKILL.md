---
name: standards-and-repo-org
description: Organize repositories and write normative standards using three-tier progressive disclosure, BCP 14 key words, version-agnostic living rules, and automated compliance checks. Use when authoring standards, structuring a repository, pruning stale docs, or auditing layout drift.
license: Apache-2.0
---

# Standards & Repository Organization

Keep every repository navigable in one hop from the root and every standing rule version-agnostic, testable, and checked in CI.

## 1. Three-Tier Progressive Disclosure

| Tier | Path | Purpose | Lifecycle |
|---|---|---|---|
| **Tier 0** | `README.md`, `AGENTS.md`, `CLAUDE.md` | Slim 1-hop orientation for humans and agents | Living |
| **Tier 1** | `docs/<kind>/` | Canonical documentation split by document kind | Living or frozen per kind |
| **Tier 2** | `src/`, `services/`, `skills/`, `tests/`, `scripts/`, `.github/` | Tool-native code, tests, scripts, and CI | Living |

Rules:

- Keep `AGENTS.md` as the single source of agent policy. Make `CLAUDE.md` absent, a symlink to `AGENTS.md`, or a file starting with `@AGENTS.md`.
- Create `docs/` subdirectories only when real documents arrive — never commit empty placeholder folders.
- Route humans and agents in one hop from root entrypoints directly to each kind.

## 2. Document-Kind Boundary

Choose the kind before writing. Never duplicate a rule across kinds; link to the owning document.

| Kind | Path | Lifecycle | Answers |
|---|---|---|---|
| Standard | `docs/standards/NNNN-slug.md` | Living | What standing, testable rule is in force and how is it checked? |
| ADR | `docs/decisions/NNNN-slug.md` | Frozen record | Why was one option chosen over alternatives? |
| Spec | `docs/specs/NNNN-slug.md` | Frozen record | How will one bounded change be built and proved done? |
| PRD | `docs/PRD.md` | Living | What problem is solved, for whom, and what are non-goals? |
| Architecture | `docs/architecture.md` | Living | How do components fit today? |
| Runbook | `docs/runbooks/<verb-noun>.md` | Living | What exact steps run one operational job? |
| Reference | `docs/reference/<topic>.md` | Living | How does a subsystem work in detail? |
| Glossary | `docs/glossary.md` | Living | What does each canonical term mean? |
| Postmortem | `docs/postmortems/YYYY-MM-DD-slug.md` | Frozen record | What happened, why, and what changed? |

## 3. Writing Normative Standards (BCP 14)

- Keep titles and rule text **version-agnostic** (describe the durable rule, not a temporary release number).
- Open every new standard with `status: proposed`. Move to `active` only with explicit owner approval recorded in front matter.
- Place the BCP 14 sentence directly below the H1 heading:
  > The key words "MUST", "MUST NOT", "SHOULD" and "MAY" in this document are to be interpreted as described in BCP 14 (RFC 2119, RFC 8174) when, and only when, they appear in all capitals.
- Declare a concrete `check:` field naming the script, CI job, or explicit reviewer step that enforces the rule.
- Use uppercase `MUST`, `MUST NOT`, `SHOULD`, and `MAY` strictly for normative requirements.

## 4. Repository Hygiene Rules

- **One home per fact.** Update the canonical file in place; link instead of copying.
- **Name folders by capability**, not vendor product, so swapping tools avoids tree churn.
- **Separate knowledge from documentation.** Keep research notes and drafts in a dedicated knowledge store, never inside a public code repo's `docs/`.
- **Supersede, never delete records.** Mark replaced ADRs, specs, and postmortems `status: superseded` with `superseded-by`. Prune dead non-record drafts and rely on git history or archive tags.
- **Public-repo cleanliness.** Never commit secrets, private hostnames, private IPs, or personal machine paths.
- **Label generated output.** State the generator command and "do not hand-edit" at the top of generated tables or indexes.

## 5. Pruning Checklist

Before removing stale skills, docs, or scripts:

1. Verify any unique owner-authored content is backed up in its destination repository.
2. Create an annotated archive tag on the current default branch HEAD (for example `archive/pre-prune-YYYY-MM`).
3. Remove superseded items in one focused PR and run all repository validators.
4. Keep automated indexes and README tables regenerated and verified with `--check`.
