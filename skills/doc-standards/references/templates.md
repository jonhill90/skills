# Templates for the nine document kinds

Copy the block for the kind you need to the path shown. Replace every
`<...>` placeholder and the example dates. Each block passes
`scripts/check_docs.py` as written; keep the `##` section names exactly,
because the checker looks for them. Add sections freely; do not drop the
required ones.

Every block carries the shared front matter. `supersedes` and
`superseded-by` are optional, so add them only when a document replaces
another one.

## Contents

- [PRD](#prd)
- [Architecture](#architecture)
- [ADR](#adr)
- [Spec](#spec)
- [Reference](#reference)
- [Runbook](#runbook)
- [Glossary](#glossary)
- [Standard](#standard)
- [Postmortem](#postmortem)

## PRD

Path: `docs/PRD.md`

````markdown
---
id: PRD
kind: prd
title: <Product or system name>
status: draft
created: 2026-01-15
updated: 2026-01-15
---

# <Product or system name>

## Problem

<What is broken, missing, or costly today, for whom. Evidence, not assertion.>

## Goals

- <An outcome that changes for the user or the business, not a feature.>

## Non-goals

- <What this explicitly does not attempt.>

## Success criteria

- <An observable condition a stakeholder can check without reading code.>

## Audience

<Who this is for, and who it is not for when that changes what gets built.>
````

## Architecture

Path: `docs/architecture.md`

````markdown
---
id: ARCH
kind: architecture
title: <System> architecture
status: draft
created: 2026-01-15
updated: 2026-01-15
---

# <System> architecture

## Overview

<One paragraph and one diagram of how the parts fit today: a Mermaid block, or a generated plate (see diagrams.md).>

## Components

| Component | Responsibility | Lives in |
|---|---|---|
| <name> | <what it owns> | `<path>` |

## Data flow

<How a request or record moves through the components, in order.>

## Not covered

<What is deliberately outside this document, and where it is described.>
````

## ADR

Path: `docs/decisions/NNNN-slug.md` (four-digit number, never reused).
Run `scripts/check_docs.py --write-index` after adding or changing one;
it regenerates the table in `docs/decisions/README.md`.

````markdown
---
id: ADR-0001
kind: adr
title: <Short decision, verb first>
status: proposed
created: 2026-01-15
updated: 2026-01-15
supersedes: []
superseded-by: null
---

# <Short decision, verb first>

## Context and Problem Statement

<The situation and the question this record answers, in two or three sentences.>

## Decision Drivers

- <A force or constraint that shapes the choice.>

## Considered Options

1. <Option one>
2. <Option two>

## Decision Outcome

Chosen option: **<option>**, because <reason tied to the drivers>.

### Consequences

- Good: <what gets easier>
- Bad: <what gets harder, and what it costs>

### Confirmation

<How anyone can check the decision is being followed: a test, a check, a review step.>

### Exit path

<How the decision is reversed if it turns out wrong, and what that costs.>

## More Information

<Sources, related records, and when to revisit.>
````

## Spec

Path: `docs/specs/NNNN-slug.md` (four-digit number, never reused), with
`id: SPEC-NNNN` matching it. `docs/specs/README.md` may index them and is
not numbered. The checker still accepts an older `YYYY-MM-slug.md` spec
with a warning; give new specs the next number.

````markdown
---
id: SPEC-0001
kind: spec
title: <Change being specified>
status: draft
created: 2026-01-15
updated: 2026-01-15
---

# <Change being specified>

## Context

<What this satisfies: link the PRD or decision, or state the requirement inline.>

## Approach

<Components, interfaces, and data flow, concrete enough that another engineer would build something comparable.>

## Alternatives considered

- <Option> — rejected because <reason>.

## Trade-offs and risks

- <What this costs or does not handle.>

## Acceptance criteria

- [ ] <Observable behaviour> — proved by `<tests/path::test_name>`.
- [ ] <Observable behaviour> — proved by `<tests/path::test_name>`.
````

## Reference

Path: `docs/reference/<topic>.md`. Free-form below the front matter: a
reference page explains how something works and stays true.

````markdown
---
id: REF-<topic>
kind: reference
title: <Topic>
status: draft
created: 2026-01-15
updated: 2026-01-15
---

# <Topic>

## How it works

<The explanation a maintainer needs, kept current.>

## Sources

- <Primary source the explanation rests on.>
````

## Runbook

Path: `docs/runbooks/<verb-noun>.md`, named for the job (`rotate-keys.md`,
`restore-backup.md`).

````markdown
---
id: RB-<verb-noun>
kind: runbook
title: <Verb noun>
status: draft
created: 2026-01-15
updated: 2026-01-15
---

# <Verb noun>

**Trigger:** <alert, schedule, event, or "on request">. **Outcome:** <what is true when done>.

## Prerequisites

- <Tool and version, access, or permission needed.>
- <State to confirm first; stop if it is not what this runbook expects.>

## Steps

1. <Why this step.>

   ```sh
   <copy-paste command>
   ```

   Expect: <what the output shows when it worked>.

## If it fails

- <Symptom>: <cause and what to do; when to stop and escalate>.

## Cleanup

- <Temporary files, sessions, or access to remove afterwards, even on failure.>
````

## Glossary

Path: `docs/glossary.md`, `id: GLOSSARY`. One source per term; other
documents link here.

The `## Terms` table follows ISO 10241-1 term entries: one row per term,
with its status:

- `preferred`: the term to use.
- `admitted`: an accepted synonym; fine to read, prefer the preferred term
  when writing.
- `deprecated`: do not use; its row's **Meaning** names the preferred
  term instead.

Each term appears once. **Instead of** lists the loose words the term
replaces, so a reviewer can search for them. A glossary may define terms
as `### Term` headings or `**Term**:` lines instead of a table, but any
table under `## Terms` must have exactly these five columns and a `|---|`
separator row. A `###` heading directly above a table groups it and is
not itself a term. The older
four-column table (no Status) still passes with a warning.

````markdown
---
id: GLOSSARY
kind: glossary
title: Glossary
status: draft
created: 2026-01-15
updated: 2026-01-15
---

# Glossary

## Terms

| Term | Status | Meaning | Source | Instead of |
|---|---|---|---|---|
| <term> | preferred | <one-sentence definition> | <standard or document it comes from> | <words not to use> |
| <synonym> | admitted | Same as <term>. | <source> | |
| <old term> | deprecated | Use <term>. | <source> | |
````

## Standard

Path: `docs/standards/NNNN-slug.md` (four-digit number, never reused),
with `id: STD-NNNN` matching it. `docs/standards/README.md` may index them
and is not numbered. The checker still accepts an older unnumbered
`<topic>.md` standard with a warning; give new standards the next number.

````markdown
---
id: STD-0001
kind: standard
title: <The rule, stated briefly>
status: proposed
created: 2026-01-15
updated: 2026-01-15
---

# <The rule, stated briefly>

## Rule

<The rule in force, in imperative sentences. Scope: what it applies to.>

## Rationale

<Why the rule exists; the failure it prevents.>

## How it is checked

<The script, CI job, or review step that enforces it; "by review" if nothing automatic.>
````

## Postmortem

Path: `docs/postmortems/YYYY-MM-DD-slug.md`, dated the day the incident
started. Blameless: name systems and decisions, never people at fault.

````markdown
---
id: PM-2026-01-15-<slug>
kind: postmortem
title: <What failed, in plain words>
status: draft
created: 2026-01-15
updated: 2026-01-15
---

# <What failed, in plain words>

## Summary

<Two or three sentences: what happened, how long, how it ended.>

## Impact

<Who or what was affected, and how much: measured where possible.>

## Timeline

All times UTC.

- 2026-01-15 09:00 — <first signal>
- 2026-01-15 09:20 — <detection, response, recovery>

## Root cause

<The conditions that made the failure possible, not the person who triggered it.>

## Action items

- [ ] <Change that prevents recurrence> — owner: <role>, tracked in <issue>.
````
