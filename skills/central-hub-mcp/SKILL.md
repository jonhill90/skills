---
name: central-hub-mcp
description: Orient on Central Hub through its hub-mcp server (29 tools, 18 read and 11 admin-gated control) — call hub_orient first, then only the targeted tool the answer still needs — and connect an AI harness to hub-mcp. Use when a session needs live Central Hub state (c1 cluster apps, the agent notebook, the bi-temporal fact graph, open PRs and CI), when hub-mcp tools appear in the tool list, or when configuring Claude Code, Codex CLI, Claude Desktop, Copilot, Antigravity, Pi, OpenClaw, Hermes, Paperclip, Rex, or another MCP client to reach hub-mcp.
---

# Central Hub MCP

`hub-mcp` is Central Hub's MCP server
([jonhill90/central-hub-app](https://github.com/jonhill90/central-hub-app),
`services/mcp`). It exposes 29 tools: 18 read-only and 11 admin-gated
control tools. Use it to read the hub's state instead of guessing from
memory or from stale notes.

The control tools never write to a database from hub-mcp. Each is one HTTP
call to `loop-engine serve`. They are **off by default**: with
`HUB_MCP_LOOP_API_URL` unset they answer `available: false` and call
nothing. When on, they need a `lab-admins` caller (`HUB_MCP_ADMIN_GROUPS`);
otherwise they answer `forbidden_admin_required`. Never call one unless the
user asked for that change.

| Group | Read-only | Admin-gated control |
|---|---|---|
| Orientation and fact graph (3) | `hub_orient`, `graph_stats`, `graph_query` | — |
| Notebook, cluster, GitHub (4) | `notebook_search`, `notebook_read`, `c1_read`, `github_read` | — |
| Knowledge graph and RAG (7) | `ontology_read`, `facts_neighbors`, `facts_path`, `facts_blast_radius`, `facts_contradictions`, `rag_search` | `facts_assert` |
| Loop engine (7) | `loop_runs`, `loop_run_detail`, `loop_graphs` | `loop_start`, `loop_steer`, `loop_approve`, `loop_resume` |
| Work board (8) | `work_list`, `work_get` | `work_create`, `work_claim`, `work_update`, `work_handoff`, `work_release`, `work_comment` |

`hub_orient` is the one tool that reports which mode the server is in
(`read-only` or `read+loop-control`).

## Boot sequence: `hub_orient` first

1. In every fresh session, make `hub_orient` (no arguments) the **first**
   hub-mcp call. Its answer is capped at 6,000 bytes and covers, in one read:
   - `c1`: Argo CD applications with sync, health and revision (up to 20);
   - `notebook`: the notebook checkout's `head_sha`, and its authoritative,
     frozen and searchable roots;
   - `graph`: fact-graph counts, entities per kind, and the newest active facts;
   - `working_contract` and a one-line map of every tool.
2. Keep that answer in context and answer from it whenever it already holds
   the fact. Call another tool **only** for what it did not answer.
3. Treat a section with `available: false` as a fact to report with its
   reason code (`not_configured`, `graph_unavailable`, `c1_unavailable`,
   `jumpbox_mode_skipped`, `cut_to_budget`, …), not as an error to retry or
   hide. `trimmed: true` means facts, then apps, then kinds were cut to fit
   the budget — query for the rest rather than assuming none exist.

## Targeted reads

| Need | Tool | Notes |
|---|---|---|
| Fact counts, per trust grade | `graph_stats` | Entities, evidence, facts. |
| Specific facts | `graph_query` | Filter by `subject`, `predicate`, world time `valid_at`, system time `recorded_at`, `min_trust`; `limit` 1–200. Each fact carries its evidence row (`source_ref`, `content_sha256`, `observed_at`). |
| Find notes | `notebook_search` | Searchable roots only; at most 25 hits. |
| Read a note | `notebook_read` | By `rel_path`, a line window (default 1–120). |
| Live cluster state | `c1_read` | Read-only `get` on allowlisted kinds; never Secrets. |
| PRs, issues, commits, CI | `github_read` | Allowlisted repositories only. |
| Ontology, links, impact | `ontology_read`, `facts_neighbors`, `facts_path`, `facts_blast_radius`, `facts_contradictions` | Notebook and runtime facts merged, each labelled with its source. |
| Retrieval chunks | `rag_search` | `top_k` 1–20, with `source_ref` and `content_sha256`. |
| Loop runs and graphs | `loop_runs`, `loop_run_detail`, `loop_graphs` | Read-only. |
| Task board | `work_list`, `work_get` | Read-only. |

Trust grades rank `measured_live > sourced > inferred > not_tested`. Pass
`min_trust` when a decision rests on the answer, and quote the grade with the
fact.

Notebook roots:

- **Authoritative:** `01-notes/01a-atomic/`, `01-notes/01r-research/`,
  `01-notes/01h-handbook/`, `02-projects/`, `03-areas/`,
  `04-resources/04r-repos/`.
- **Frozen — history, never a live queue:** `01-notes/01t-tasks/`,
  `01-notes/01w-worklogs/`, `01-notes/01i-incidents/`. Do not pick work up
  from them or cite them as current state; check live state with `c1_read`,
  `github_read` or `graph_query` instead.

`hub_orient` returns the roots and the tool map itself; prefer its live
answer if it differs from this page.

## Sourcing and safety contract

The same contract `hub_orient` returns as `working_contract`:

- Tag every claim about the hub: `[measured live]` (read this session from a
  tool), `[sourced: <path or ref>]` (from a note, doc or fact's evidence), or
  `[not tested]`. Never present an inferred value as measured.
- Quote values exactly (SHAs, counts, app names); do not round or recall them.
- Pure FOSS only (STD-0006).
- Never read, request, print or paste secrets or tokens — not in prompts,
  config committed to git, or command lines.
- c1 prod is `sandbox: false`: these tools read it; any change goes through
  the platform repository's reviewed path, never improvised from a session.
- WIP = 1.

## Connecting a harness

The endpoint is MCP streamable HTTP at `https://mcp.<zone>/mcp`, reachable
from the tailnet only. `<zone>` (and the Keycloak realm, `<realm>`) are
placeholders; never write the real values into shared files.

- Health: `GET https://mcp.<zone>/healthz`.
- OAuth discovery: `GET /.well-known/oauth-protected-resource` (and
  `…/oauth-protected-resource/mcp`); every `401` names it as
  `resource_metadata` in `WWW-Authenticate`.
- Sign-in is fail-closed Keycloak OIDC at `https://sso.<zone>/realms/<realm>`
  with authorization code + PKCE `S256`, public client ID `hub-mcp`. The
  account must be in `lab-admins` or `lab-viewers`, otherwise every call is
  `403`. The realm refuses dynamic client registration: give `hub-mcp` as the
  client ID where the client asks, or use a bearer header read from
  `HUB_MCP_TOKEN` at run time.

Per-harness configuration — Claude Code, Codex CLI, Claude Desktop, Copilot
CLI and VS Code, Antigravity, and the generic contract for Pi, OpenClaw,
Hermes, Paperclip, Rex and others — is in
[references/harness-setup.md](references/harness-setup.md). Read it only when
setting up or debugging a connection.

Cloud web clients (claude.ai, Claude Projects) **cannot connect yet**: their
connectors call from Anthropic's cloud, which is not on the tailnet. They need
a public HTTPS edge for hub-mcp that does not exist yet. Do not expose
hub-mcp any other way.

## Prove the harness is not blind

A harness can list the tools and still answer from memory. After connecting:

1. Run the smoke client from a `central-hub-app` checkout, in `services/mcp`:
   `uv run python -m hub_mcp.smoke --url https://mcp.<zone>` (add
   `--token-env HUB_MCP_TOKEN` to also check the tools). Expect
   `verdict: PASS`.
2. Run FE-READ-PROOF in a fresh session of the harness: ask it to call only
   `hub_orient`, then report `head_sha`, `facts`/`active_facts`, the newest
   fact's subject and predicate, the c1 app count with one app's sync and
   health, every `available: false` with its reason, and the tool count.
3. Pass only when all hold: exactly the 29 tools are listed; `hub_orient`
   was visibly called once with no arguments; values match the smoke run or
   another harness's read at the same time; every `available: false` is
   reported; the exchange stayed under about 4,000 tokens.

The full checklist and failure table are in the upstream runbook, linked from
[references/harness-setup.md](references/harness-setup.md).
