# 0004 Multi-plugin marketplace and cross-harness skills

- Status: Accepted
- Date: 2026-12-24
- Supersedes: [0003](0003-claude-code-plugin.md)

## Context

[Decision 0003](0003-claude-code-plugin.md) shipped the collection as one
Claude Code plugin, so installing it loaded every skill. Later changes
(#323, #324) pruned retired skills, added distilled skills, and grouped the
remainder into domain plugins. The collection is also consumed by several
coding-agent harnesses through `agent-dotfiles`.

## Decision

### Marketplace structure

- `skills/<name>/` stays flat. Grouping lives only in
  `.claude-plugin/marketplace.json`, never in paths, so regrouping never
  moves a skill.
- One marketplace, `jonhill90`, with four plugins, all sourced from the
  repository root:
  - `jonhill90-skills`: every skill, no `skills` list, follows `main`;
  - `agent-engineering`: briefing, verification gates, TDD, spec-driven
    delivery, and loop discipline;
  - `azure-cloud`: Azure naming and management-group isolation;
  - `repo-standards`: repository organization, documentation standards, and
    skill authoring.
- The domain plugins list skills as `./skills/<name>` paths. No `version` is
  pinned, so installs follow the latest commit.
- The skill inventory is the generated table in the root `README.md`; this
  record does not repeat a count.

### Upstream-first, no duplication

Before adding a skill, check whether a maintained upstream skill already
covers the need. Prefer consuming or referencing it. A skill is added here
only when it is not covered upstream or is a distilled, clean-room original;
skills that duplicate upstream content are pruned (#323).

### Cross-harness sync

This repository publishes skills; it does not install them. `agent-dotfiles`
syncs the skills Jon uses into these harnesses:

- Antigravity
- Claude Code
- Codex
- Hermes
- OpenCode and Pi

Shared behavior across harnesses is described in
`skills/give-me-confidence/references/cross-harness-contract.md`. Managed
runtime profiles such as Hermes are audited read-only, not overwritten.

### `skills-private` boundary

Anything employer-owned, environment-specific, or tied to private hosts
belongs in the separate `skills-private` collection, never here. This
repository stays public and portable: no private addresses, hostnames, local
home paths, or secrets (`scripts/validate_repository.py` enforces a denylist).

## Consequences

- Users choose between the whole collection, one domain plugin, or
  `npx skills add ... --skill <name>`.
- Adding a skill to a domain plugin is a deliberate edit to
  `marketplace.json`.
- Decision 0003 stays as history with its status updated.
