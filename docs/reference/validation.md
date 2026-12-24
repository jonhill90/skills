# Validation and spec conformance

Moved from `AGENTS.md` on 2026-09-30 so the agent instructions stay short; content unchanged.

`scripts/validate_repository.py` is checked against the specification's own
reference implementation — `skills-ref` from
[agentskills/agentskills](https://github.com/agentskills/agentskills) — by the
`spec-conformance` CI job, which runs `skills-ref validate` over every skill.
Reading the spec and comparing it to our own code is not an independent check;
that job is the independent instrument.

`plugin.json` follows the same split (#159). `tests/test_plugin_manifest.py`
encodes the Agent Plugins constraints offline — required fields, the exact
`$schema` value, the `name` pattern, and the closed top-level key set — and the
`plugin-conformance` CI job validates the same file against the schema fetched
from `agent-plugins.org`. The manifest schema is closed, so one misspelled key
fails every conformant client; both instruments were confirmed to go red on a
`keywords` → `keyword` edit before this was merged.

The Claude Code manifests are covered separately: `tests/test_plugin_manifest.py`
checks that `.claude-plugin/plugin.json` shares the Agent Plugins name, that the
marketplace lists the root plugin plus the domain plugins without duplicate
names, and that no plugin pins a `version`; the `claude-plugin-conformance` CI
job runs `claude plugin validate .` against both manifests.

CI runs these jobs on every pull request: `repository` (repository validator,
`scripts/docs_lint.py`, `scripts/skills_table.py --check`, and the unit
tests), `plugin-conformance`, `spec-conformance`, `claude-plugin-conformance`,
and the advisory `orphan-check`, whose failure never gates a merge.

Where the two deliberately differ, this repository is the stricter one. None of
these are spec violations — a skill accepted here is accepted by the reference:

- **ASCII names only.** `NAME_RE` allows `a-z0-9-`; the reference also accepts
  Unicode letters (`café-skill` passes it, fails us). The spec's own wording is
  "lowercase alphanumeric characters (`a-z`, `0-9`)", and ASCII directory names
  travel better across filesystems and URLs.
- **`SKILL.md` must be uppercase.** The reference also accepts `skill.md`.
- **A skill must have a body.** The reference accepts frontmatter with no
  markdown after it.
- **Names are not whitespace-stripped** before the directory-match check.
- Plus checks the spec does not cover at all: the 500-line cap, resolvable
  relative links, no `README.md` inside a skill, executable bits on bundled
  scripts, collection-wide duplicate names, and the privacy denylist.
