---
name: doc-standards
description: Place, name, and check a repository's project documents (PRD, architecture, ADR, spec, reference, runbook, glossary, standard, postmortem) with one path per kind, one front-matter contract, one lifecycle, and a stdlib checker, so the same kind of document looks the same in every repository. Use when creating, reviewing, superseding, or moving any of these nine documents, adopting the standard in a repository, or wiring its docs check into CI. Not for what to write inside a PRD or spec (see prd and spec), and not for placing files that are not documents (see organize-repository).
---

# Doc Standards

Nine kinds of project document cover what a repository needs to say about
itself. Give each kind one path, one front-matter contract, and one
lifecycle, and check them mechanically, so a reader or agent can tell from
the path alone what a file is and whether it may be edited.

## Reach for this when

- Writing a new PRD, architecture page, ADR, spec, reference page,
  runbook, glossary, standard, or postmortem.
- Superseding, retiring, renaming, or moving one of them.
- Reviewing a pull request that adds or changes files under `docs/`.
- Adopting the standard in a repository, or adding its check to CI.

What to write inside a PRD or spec belongs to the `prd` and `spec`
skills; this skill only says where the file goes, what its front matter
holds, and which sections the checker requires. Where non-document files
belong is `organize-repository`'s job. A repository's own `AGENTS.md` or
decision records outrank this skill; record a deliberate deviation as an
ADR so the next agent does not "fix" it.

## The nine kinds

| Kind | `kind:` | Path | Lifecycle | Extra statuses |
|---|---|---|---|---|
| PRD | `prd` | `docs/PRD.md` | living | |
| Architecture | `architecture` | `docs/architecture.md` | living | |
| ADR | `adr` | `docs/decisions/NNNN-slug.md` | record | `rejected`, `deprecated` |
| Spec | `spec` | `docs/specs/NNNN-slug.md` or `docs/specs/YYYY-MM-slug.md` | record | `done`, `dropped` |
| Reference | `reference` | `docs/reference/<topic>.md` | living | |
| Runbook | `runbook` | `docs/runbooks/<verb-noun>.md` | living | `retired` |
| Glossary | `glossary` | `docs/glossary.md` | living | |
| Standard | `standard` | `docs/standards/<topic>.md` or `NNNN-slug.md` | living | `deprecated`, `retired` |
| Postmortem | `postmortem` | `docs/postmortems/YYYY-MM-DD-slug.md` | record | |

What each kind is for:

- **PRD**: the problem, for whom, goals, non-goals, success criteria.
- **Architecture**: how the parts fit today.
- **ADR**: why one option was chosen over others. MADR 4 sections, and a
  generated index in `docs/decisions/README.md`. The folder is
  `decisions/`, never `adr/`.
- **Spec**: how one change will be built. Its acceptance criteria are a
  list, and each item names the test that proves it.
- **Reference**: how a part works or is run, kept true. Free-form body.
- **Runbook**: one job, step by step: prerequisites, copy-paste commands
  with what to expect, what to do when a step fails, and cleanup that runs
  even after a failure.
- **Glossary**: the one definition of each term; other documents link it.
- **Standard**: a rule in force now, why, and how it is checked.
- **Postmortem**: blameless. Timeline, impact, root cause as conditions
  rather than people, action items with owners.

A file becomes a kind only by its path. Names are lowercase and
hyphenated, and a slug after a number or date starts with a letter;
`PRD.md` keeps its conventional capitals. Kind folders are flat: no
subfolders, and only a `README.md` index beside the documents. Do not invent new kind folders (`docs/adr/`,
`docs/plans/`, `docs/how-to/`): a plan for one change is a spec, a how-to
is a runbook, and an explanation is a reference page.

## Front matter

Every document of the nine kinds opens with this block:

```yaml
---
id: ADR-0007            # unique in the repository; numbered kinds use <PREFIX>-NNNN matching the file name
kind: adr               # must match the kind the path gives
title: Use PostgreSQL for the event store
status: accepted        # from the kind's statuses
created: 2026-03-02     # YYYY-MM-DD, never changes
updated: 2026-03-09     # YYYY-MM-DD, on or after created
supersedes: [ADR-0003]  # optional: ids this replaces
superseded-by: null     # optional; required once status is superseded
---
```

A numbered ID's prefix is the repository's choice (`ADR-`, `D-`), but
every numbered ID of one kind uses the same prefix. Keep values flat:
scalars and lists. Write dates unquoted. A repository
may add its own fields; the checker ignores fields it does not know. When
an ID is cited from another repository, prefix it with that repository's
name (`other-repo ADR-0004`), because numbers are only unique per
repository.

## Lifecycle

Every kind accepts `draft`, `proposed`, `accepted`, and `superseded`,
plus the extras in the table.

1. Start at `draft` (still being written) or `proposed` (ready for a
   decision).
2. Move to `accepted` when the owner agrees. Bump `updated` on every
   change of substance.
3. **Living** kinds are edited in place and stay current.
4. **Record** kinds (ADR, spec, postmortem) are frozen once accepted;
   correct only typos and broken links. Change the outcome by writing a
   new record that lists the old one in `supersedes`, then set the old
   one's `status: superseded` and `superseded-by` in the same change.
5. Never delete a record. Retire or supersede it; git history is not a
   substitute for a record that says what replaced it.

## Templates

Copy-paste templates for all nine kinds, with the exact front matter and
required sections, are in [references/templates.md](references/templates.md).
Read it before creating a document of any of these kinds.

## Checking

[`scripts/check_docs.py`](scripts/check_docs.py) needs only the Python
standard library, so a repository can vendor the single file (record the
skills commit it came from) and run it in CI with no install step.

```text
scripts/check_docs.py [root] [--docs-dir docs] [--json] [--report-only] [--write-index]
```

It checks, for each file in a kind's path: front matter present and
readable, required fields, `kind` matching the path, status in the kind's
set, real `YYYY-MM-DD` dates in order, a successor on superseded
documents, numbered IDs matching file names with one prefix per kind, the kind's required `##`
sections, and a non-empty spec acceptance-criteria list. For every
Markdown file under `docs/` it checks that relative links resolve. It
flags a file in a kind folder, at any depth, whose path breaks that kind's
rule (including an impossible date in a postmortem name), and a
missing or stale decisions index. Files outside the nine kinds' paths are
checked for links only.

`--write-index` regenerates the table between the
`doc-standards:index` markers in `docs/decisions/README.md`; run it and
commit the result. `--report-only` prints violations but exits `0`: use it
to adopt the standard in a repository with existing drift, fix the
findings, then switch to the default strict mode. Exit codes: `0` pass,
`1` violations, `2` usage error (such as a missing docs directory).

## Adopting in a repository

1. Run the checker with `--report-only` and read the findings.
2. Move or rename files into the kinds' paths, and add front matter from
   the templates. Keep each record's original dates.
3. Run `--write-index` if there are ADRs.
4. Add the strict check to CI, and the nine paths to the repository's
   `AGENTS.md` or docs index so agents place new documents correctly.
