# Cross-Harness Anti-Hallucination & External Done Gate Contract

Read this reference when auditing, syncing, or verifying the Context/Prompt/Harness Engineering and External Done Gate contract across multiple coding-agent clients.

## Core Contract (All Harnesses)

Every harness shares four non-negotiable rules:

1. **Provenance tags on every claim:** `[measured live]`, `[sourced: path]`, `[not tested]`, or `[agent pick]`.
2. **External executable done gate:** Run deterministic checks (`pytest`, linters, validators, `set -o pipefail`) *after* the last edit and *outside* author prose claims.
3. **Cross-family verification:** Pair substantive diffs with a read-only verifier from a different model family supplying the full untruncated diff and exact head SHA.
4. **Honest status reporting:** Never claim diff-only or unit-test-only work is live; never label available wrapper actions blocked without citing the exact error or missing credential.

## Harness Mapping

| Harness | Instruction / Contract Location | Skill Discovery Path | Sync Rule |
|---|---|---|---|
| **Antigravity (`agy`)** | `~/.gemini/config/rules/` or global instructions | `~/.gemini/config/skills/<name>` | Symlink from canonical `~/.agents/skills/<name>` |
| **Claude Code** | `~/.claude/CLAUDE.md` | `~/.claude/skills/<name>` | Symlink from canonical `~/.agents/skills/<name>` |
| **Codex CLI** | `~/.codex/AGENTS.md` | `~/.agents/skills/<name>` | Keep rules concise; verify no drift against canonical contract |
| **T3 Code** | Inherited from underlying ACP/CLI agent | Underlying agent skill path | Do not duplicate rules; audit underlying agent config |
| **Hermes** | Managed runtime profile instructions | Runtime-managed skill directory | Audit read-only if configuration-managed; do not overwrite live state |
| **OpenClaw** | Managed runtime profile instructions | Runtime-managed skill directory | Audit read-only if configuration-managed; do not overwrite live state |

## Public-Repository Hygiene

When publishing shared skills or contracts to a public repository:

- Use RFC 5737 test IP addresses and `example.com` / `example.test` hostnames.
- Exclude private overlay hostnames, private LAN addresses, internal organization names, local home directory contents, and any secrets or tokens.
