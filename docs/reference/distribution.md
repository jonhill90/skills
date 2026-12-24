# Distribution and what "shipped" means

Moved from `AGENTS.md` on 2026-09-30 so the agent instructions stay short; content unchanged.

Merging a skill here does not install it anywhere. This repository has no
install gate of its own — a merged, CI-green skill is published and
installable (`npx skills add`, or as an Agent Plugin), and that is the whole
of what this repository controls.

Whether a harness loads it automatically is a **separate, later decision**
made in a different repository: Jon's `agent-dotfiles` consumes this
collection and syncs the skills it uses into each of his harnesses with its
own stdlib sync tooling. A new skill does not reach any harness by arriving
here; the sync side decides. See
[decision 0004](../decisions/0004-multi-plugin-marketplace-and-cross-harness-skills.md)
for the harness list and the boundary with `skills-private`.

Concretely, for a skill authored here: merged and not yet synced anywhere is
the normal resting state for a brand-new skill, not a bug — but merged and
unaccounted for by the consumer is the failure jonhill90/skills#162 measured
(eleven skills, 2026-08-11, installed on no harness, with no record either
repository could point to). `scripts/check_orphan_skills.py` (see "Orphan
skill check" below) is this repository's own advisory view into that
question; it cannot sync or bench anything itself.

## Orphan skill check

`scripts/check_orphan_skills.py` reports skills present here that
the consumer's published roster file neither rosters nor benches. It is **advisory, not
authoritative** — this repository is not where the roster lives, and it may
not be the only consumer — so it never fails CI (the `orphan-check` job runs
with `continue-on-error: true`) and its verdict is not a gate.

It degrades honestly: "the roster was not reachable" and "checked, no
orphans" are different exit codes (2 vs. 0) and different printed lines, on
purpose — reporting the former as the latter would be the same blind spot
`agent-dotfiles#145` fixed for the skill description budget, one layer over.
Run it locally with `python3 scripts/check_orphan_skills.py`; point it at a
local `agent-dotfiles` checkout with `--roster-path
<path-to-roster-file>` if you have a local copy, rather
than relying on the network fetch CI uses.

## Distribution

- `npx skills add jonhill90/skills --list` browses the collection.
- `npx skills add jonhill90/skills --skill <name>` installs one skill
  into the current project.
- `plugin.json` declares the whole repository as an Agent Plugins 1.0.0
  plugin, so any conformant client can consume it without bespoke
  tooling (#159). **It replaces nothing today.** `npx skills` stays the
  per-skill install path and is a different granularity — one skill,
  content-hash pinned — which no whole-plugin install offers. A
  consumer's `apm.yml` pinning is that consumer's concern, not this
  repository's.
- **Claude Code reads its own manifests, not this one.** Since
  [decision 0003](../decisions/0003-claude-code-plugin.md), extended by
  [decision 0004](../decisions/0004-multi-plugin-marketplace-and-cross-harness-skills.md),
  `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` make the
  repository a Claude Code marketplace named `jonhill90` with four plugins,
  all sourced from the repository root over the flat `skills/<name>/`:
  `jonhill90-skills` (every skill, no `skills` list),
  `agent-engineering`, `azure-cloud`, and `repo-standards` (each an explicit
  `skills` list of `./skills/<name>` paths). `jonhill90-skills` is also the
  name in the Agent Plugins `plugin.json`; `tests/test_plugin_manifest.py`
  keeps the manifests in step and checks the marketplace entries, and the
  `claude-plugin-conformance` CI job runs `claude plugin validate .`.
  Install with `claude plugin marketplace add jonhill90/skills`, then
  `claude plugin install <plugin>@jonhill90`.
  The `skills` lists are hand-maintained: a skill added to `skills/` appears
  in `jonhill90-skills` automatically but joins a domain plugin only when its
  path is added to `marketplace.json`.
- Do not hand-maintain a growing matrix of harness-specific copies of
  this repository; harness projection is that consumer's job, not this
  repository's.
- Do not add `mcp.json`. It is optional, this repository ships no MCP
  servers, and a missing fixed component location is explicitly not an
  error for a client.
