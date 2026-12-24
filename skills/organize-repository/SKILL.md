---
name: organize-repository
description: Decide where code, tests, docs, scripts, config, generated files, and knowledge (notes, research, captured sources) belong, so placement and names stay predictable across projects instead of being re-decided each time. Use when starting a repository or knowledge store, saving something whose home is not obvious, adding a documentation site such as Mintlify, moving, retiring, or reorganizing files, auditing a layout for drift, or writing layout rules into AGENTS.md. Not for choosing application architecture or dependency boundaries.
---

# Organize a Repository

Every "where does this go?" answered from scratch is friction, and every
answer that differs from the last one is drift. Give each kind of file one
predictable home, follow the tools' own rules where they have them, and
write down the exceptions so they are not mistaken for drift later.

## Reach for this when

- Starting a repository, or adding its first test, doc, script, or config.
- Adding a file and more than one location looks plausible.
- Adding, replacing, or removing a documentation site.
- Saving a note, research, or a captured page or repository into a
  knowledge store, or setting one up.
- Moving, renaming, or retiring files other things might point at.
- Asked to audit, tidy, standardize, or reorganize a repository or store.

Do not reach for this to design module boundaries, layering, or dependency
rules inside the code — that is architecture, not placement. Do not reach
for it when the repository's own `AGENTS.md` already names the home for the
thing at hand; follow that.

## Routine

1. **Read before placing.** Read the root `AGENTS.md`, the docs index, and
   any decision records about layout. A documented decision outranks every
   default below, including one that looks inconsistent with other repos.
2. **Pick the store.** Is the file about this repository's own system:
   why it is so, what it is, how to run or change it? Then it is
   documentation, placed by the rules below, and that includes the
   polished version of a finding about the system once it is measured or
   sourced. Anything else, or still working material (research,
   measurements, notes, captured pages, outside repositories), is
   knowledge: place and name it with the wizard in
   [references/knowledge-store.md](references/knowledge-store.md), in a
   knowledge store of its own. A code repository keeps no knowledge store
   inside it, and its pages never link into a private one.
3. **Identify the profile and the tools.** Match the repository to a profile
   in [references/profiles.md](references/profiles.md). Note every tool with
   path rules of its own: language build/test tools, docs renderers,
   deployment tools. Tool-native layout outranks these defaults.
4. **Classify the thing.** Code, test, doc (which audience), script,
   config, generated output, or knowledge. Most placement confusion is two
   of these being treated as one.
5. **Search before creating.** If an item on the same subject exists,
   add to it or link to it. A copy is never a new item.
6. **Place it by the rules below.** If two homes still fit, pick the one a
   stranger would look in first, then record why.
7. **Record exceptions.** A deliberate deviation goes in a decision record
   with its reason. An unrecorded deviation is drift, and will be "fixed"
   by the next agent.
8. **Verify.** Run `scripts/check_layout.py`, and
   `scripts/check_knowledge_store.py` on any knowledge store. Confirm
   tests are still discovered by the runner, links resolve, and anything
   moved still has its consumers updated (see
   [references/moving-files.md](references/moving-files.md)).

## Day one

A new repository starts with one commit of real files and no empty
directories:

1. `README.md`, with a short "where new things go" table.
2. `AGENTS.md` (plus the `CLAUDE.md` alias only if that harness is used).
3. `docs/decisions/0001-adopt-repo-standard.md`, referencing the
   version-agnostic standard (`central-hub STD-0009`) rather than a pinned
   draft version number.
4. A CI workflow that runs the shared checks (a leak scan for public
   repositories, and `scripts/check_layout.py`) from a separate
   repository, pinned by commit, so a pull request cannot edit its own
   checker.

Repositories whose root a tool owns (a Stow dotfiles tree, a plugin or
skill collection) keep only the entry points. A repository that agents
also write knowledge about adds the docs-or-knowledge rule to `AGENTS.md`
from [references/knowledge-store.md](references/knowledge-store.md#adopting-the-standard);
the knowledge store itself is a separate repository or folder.

## Rules

Common to every repository:

- **Entry points.** `README.md` at the root for humans. `AGENTS.md` at the
  root for agents, as the real file; `CLAUDE.md` is absent, a symlink to
  it, or starts with `@AGENTS.md`. State in `AGENTS.md` only the rules an
  agent would get wrong from the tree alone — a tour of the directories
  does not help agents.
- **One home per fact.** A rule or explanation lives in one maintained
  place; everything else links to it. A README that restates the docs is
  how the docs go stale.
- **Tests mirror source.** `tests/<same path as src>/test_<name>.py`, with
  `--import-mode=importlib` set for pytest. Go, Rust, and JS/TS frameworks
  with a native convention for tests keep that convention.
- **Maintainer docs never move for a renderer.** Docs about building,
  running, and deciding live directly under `docs/` using the taxonomy the
  repository declares (defaulting to document kind per `central-hub
  STD-0009`). Omit `docs/README.md` when root `README.md` and `AGENTS.md`
  already route in one hop directly to each kind. A published site gets
  its own root beside them (see
  [references/documentation-sites.md](references/documentation-sites.md)),
  so adding, swapping, or removing a renderer touches only that root.
- **Knowledge is not documentation.** Research, notes, and captured
  material go in a knowledge store, never loose in `docs/` and never in a
  `docs/knowledge/` folder of a code repository. The polished version of a
  measured finding about the repository's system is documentation and goes
  in `docs/reference/` by pull request, carrying its own sources. The
  evidence behind a decision is cited inline in that ADR's `More
  Information` section (never a separate `docs/evidence/` folder and never
  a link into a private knowledge store).
- **Frozen records and standards are superseded or retired, not deleted.**
  Mark an old ADR, spec, postmortem, or standard with what replaced it
  (see `doc-standards` and `central-hub STD-0008`). A repository that
  records it corrects records in place while it is new follows that record
  instead. Other retired documents (non-record drafts, dead scripts,
  obsolete archives) are deleted; git history is the archive. Leave a
  pointer only when something outside the repository still reads the old
  path. History logs keep the paths they recorded; only current text is
  rewritten after a move.
- **Name folders by capability, never by vendor product.** A folder says
  what the thing is for (`private-network/`, `dns/`, `backup/`), so
  replacing the vendor product behind it moves no folders. A vendor
  product may own one subfolder below a capability folder, in its native
  layout (`hosts/ansible/`). A platform the whole repository is built on
  (`kubernetes/` in a cluster repo) is a recorded exception.
- **Name environments and clusters by role** (`main`, `home`), never by the
  machine or provider they run on today.
- **Every process has one runbook.** `docs/runbooks/<name>.md` names its
  trigger, its runner, and its files. The trigger lives where its runner
  reads it (`.github/workflows/`, a GitOps entry point); a manual process
  has no trigger file and its runbook names the command.
- **Public repositories commit no private values.** No secret, hostname,
  address, email, or private network name, including in generated files.
  Write placeholders and fill them at apply time; a generated file that
  would hold such values is produced at apply time, not committed.
- **Scripts are for repeated operations.** Repository-wide scripts in
  `scripts/`; scripts owned by one component live with that component.
- **Generated output is labelled.** Either gitignored, or committed under a
  directory whose README (or the docs index) names the generator and says
  not to hand-edit.
- **A part leaves for its own repository** when it gets its own release
  cadence, its own access boundary, or a consumer outside this repository.
  It carries the same day-one files, and its readers are updated in the
  same change.
- **Directories are created when needed.** No placeholders. A topic starts
  as one file (`docs/development.md`) and becomes a directory when a second
  document arrives.
- **Lowercase, hyphenated names** for directories you create. Tool-required
  names (`SKILL.md`, `Dockerfile`, `ROOT`) keep their required form. In a
  knowledge store every name follows its naming rule: a note is named by
  its id, every other file by a slug of its title with no dates or
  versions, and nothing is renamed after saving.

Varies by profile or tool — decide from
[references/profiles.md](references/profiles.md) and the tool's docs, not
from another repository's tree:

- whether code lives in `src/`, `services/`, or tool-defined directories;
- the docs taxonomy the repository declares in `docs/README.md` or root
  `AGENTS.md`;
- manifest names and locations;
- test location in ecosystems with a native convention.

## Checking

`scripts/check_layout.py [root] [--json]` reports what a script can decide:
missing entry points, an inverted or drifting `CLAUDE.md`/`AGENTS.md`
pair, placeholder directories, test file names pytest cannot collect, and
Mintlify pages that are published by URL without being in navigation.
Exit `0` means no errors, `1` errors, `2` could not check. It does not judge
whether something is in the right home; that stays with the routine above.

`scripts/check_knowledge_store.py <store>` checks a knowledge store: root
folders, names (id-named notes, batch hubs, day logs), flat folders, dead
links, orphans, byte-identical copies, hub lists, map links, research
batch links, map shape, task front matter, project links, the files-we-made home
(`04-resources/04a-assets/`), and tags. `--path` checks one
proposed name before saving; `--since <ref>` fails only on new faults, for
CI; `--maps-write` puts maps in their template's shape. Details in
[references/knowledge-store.md](references/knowledge-store.md#checks).

## When the answer is still unclear

Do not invent a new top-level directory to avoid choosing. Put the file in
the nearest existing home, note the ambiguity in the pull request, and
propose a rule for the repository's `AGENTS.md` so the question is answered
once.
