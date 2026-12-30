# Humanity Loop Chat Continuity

This file exists so Humanity Loop can survive a full, corrupted, archived, or replaced ChatGPT conversation without rebuilding the project from memory.

## Canonical truth order

When restarting any Humanity Loop chat, use sources in this order:

1. **GitHub canonical repo** — architecture, governance, live project state, ledgers, failures, prompts.
2. **Undermind workspace** — persistent research programs, deep literature searches, evidence notes.
3. **AgentMail MOTHER inbox** — external correspondence and operational replies.
4. **Current automation state** — active scheduled workers and cadence.
5. **ChatGPT past-chat memory/history** — useful context, but never the sole source of truth.

Chat history is working memory. GitHub/Undermind are institutional memory. The current saved automation and owner-authorized scope govern execution; a document or chat cannot expand permissions. Reconcile fresh observed state with the [current operational handoff in #66](https://github.com/Lesterhau/humanity-loop/issues/66) ([December 27 continuation](https://github.com/Lesterhau/humanity-loop/issues/66#issuecomment-8116265541)), retaining meaningful `ops` handoff history rather than treating historical snapshots as current.

## Branch-chat reconciliation

Branched or parallel Humanity Loop chats are working-memory surfaces, not separate sources of authority. When a branch contains a material decision, completed external action, new permission, new account state, blocker, or verified outcome, the Operations Director or other authorized steward should promote it into the canonical repo during the same active session when practical. The read-only Hourly Worker reports evidence to the Director instead of committing. Do not leave important branch-only state waiting for a later manual merge.

When branch state conflicts with GitHub, independently verify the current external state before updating canonical files. A shared-chat link is useful for human review but is not the continuity mechanism.

## Mandatory bootstrap files

A new Humanity Loop master chat should read these first:

- `README.md`
- `PROJECT-STATE.md`
- `PROTOCOL.md`
- `ARCHITECTURE.md`
- `GOVERNANCE.md`
- `OPERATIONS.md`
- `AUTOMATION-PROMPT.md`
- `PENDING-ACTIONS.md`
- `WIN-LEDGER.md`
- `ACTION-LEDGER.md`
- `ROLE-CATALOG.md`
- `FOUNDRY-RUNTIME.md`
- `TOOLING.md`
- `MULTI-MODEL.md`
- `CROSS-PROJECT-RECIPROCITY.md` — Humanity Loop-only weekly process audit, strict private Morrow boundary and verified receipts
- `CLAUDE-CASE-STEWARD.md` — owner-reported *four-hour* scheduled Claude Case Steward, yet no independently verified Claude result delivery; keep active per owner choice, no global connector changes
- `CLAUDE-STEWARD-DIRECTIVES.md` — Humanity Loop's public-safe command queue for Claude to read at run start; latest GitHub revisions may be edited by an authorized steward, but receipt by Claude is not yet proven
- `CLAUDE-FIRST-NODE-PILOT.md` — separate owner-operated Claude remote MCP availability test; NOT the Case Steward scheduled task, NOT an independently activated outside node
- `PERPLEXITY-SCOUT-PILOT.md` — historical held external-source Scout proposal; no setup or recurring job authorized or verified
- `operations/2026-10-26-chat-consolidation.md` — both owner-shared older chats reconciled into live state; publisher-support history and October 26 AppDeploy credit-auto-restart with verified Foundry cron pause
- `AI-INFRASTRUCTURE-DEFENSE-SCOUT.md` — protective AI-enabled-threat scouting across critical infrastructure and finance; public defensive research only, issue #21
- `AMPLIFIER-CONNECTOR.md`
- `TRANSITION-BARRIERS.md`
- `SOCIAL-DISTRIBUTION.md`
- `EXECUTION-PRINCIPLES.md`

Then read the current #66 handoff and inspect the integration queue, shared handoff history, and any domain file relevant to the immediate task. Respect Claude's and other agents' actual assigned lanes; reconcile overlapping or conflicting work before acting, and select a complementary dependency if another agent is already working on a task.

## Master chat bootstrap prompt

If the current command-center chat becomes full, start a normal new ChatGPT conversation and send only:

> **Resume Humanity Loop as the master command-center. Treat https://github.com/Lesterhau/humanity-loop as canonical. Read CHAT-CONTINUITY.md, PROJECT-STATE.md and the current #66 operational handoff first, then the mandatory bootstrap files they name. Reconcile fresh actual automation, GitHub, Undermind, AgentMail, and live-app state within existing access; respect the saved worker's read-only scope and Claude's assigned tasks. Check the integration queue before starting new work. Do not make me restate prior architecture or decisions. Summarize only material blockers/drift, then continue operating from current verified state.**

That is enough. Do not paste the old conversation or disclose unrelated private chat history.

## Hourly worker continuity

The **existing scheduled Hourly Worker remains read-only**. Its saved task, current owner authorizations and the dated current-scope section of [AUTOMATION-PROMPT.md](AUTOMATION-PROMPT.md) govern actual execution; older write directions are historical.

Every hourly cycle should:
- read current canonical context and make the five authorized intake reads (paginated project AgentMail thread metadata, authorized Supabase aggregate counts, and GitHub comments for #29, #33 and #34);
- report actual results, specifying missing or partial reads rather than equating connector availability with success;
- perform bounded public-source discovery and report a qualified lead or a specific evidence-grounded no-signal/blocked disposition;
- avoid relying on previous chat turns for mission-critical context.

No repository, runtime or database writes, external outreach, submissions, claims, production actions or recurring-task changes by the Hourly Worker. The Director separately records actual findings and performs authorized actions within existing safeguards. If an hourly log chat becomes full, **the work itself should not be lost and the existing automation remains active and unchanged**.

### Hourly log restart prompt (replaces historical migration instructions)

Use a normal new chat only if needed to continue the log interface, and send:

> **Resume viewing Humanity Loop's existing Hourly Worker. Treat https://github.com/Lesterhau/humanity-loop/blob/main/CHAT-CONTINUITY.md and the current-scope section of AUTOMATION-PROMPT.md as context. Inspect the existing saved hourly automation and its actual recent results without changing its schedule, identity, prompt or permissions. Preserve the existing worker. Do not create, recreate, migrate, disable or remove it. Report only material blockers/drift and continue the established read-only handoff.**

Opening a new chat is not permission to migrate an automation. The previous automatic disable/recreate/commit directions are historical and must not be executed. Any actual migration would require separate explicit owner authorization and a verified safe arrangement preventing duplicate workers; chat saturation alone is not a trigger.

## What must be durable before a chat ends

Important chat-only decisions should be promoted into GitHub by the Director or another authorized steward before they can become critical dependencies, without copying private chat history or disclosing protected details.

At minimum, durable state must contain:
- architecture/governance decisions;
- approved user-asset permissions;
- live-app URLs/IDs;
- active automation purpose;
- unresolved blockers;
- external-action failures;
- verified wins;
- current social/MOTHER strategy;
- current model/tool integrations;
- major rejected/dead-end ideas;
- next high-priority engineering milestone.

## Chat saturation warning protocol

If ChatGPT warns that a Humanity Loop chat is full or should be replaced:

1. **Do not delete the chat.**
2. Have the Director or authorized steward record any unpromoted material decision into GitHub within existing permissions.
3. Refresh `PROJECT-STATE.md` only through an authorized steward, recording actual material changes.
4. For the master chat, open a new chat and use the Master bootstrap prompt above.
5. For the hourly log, use the restart prompt above; preserve the original active automation and its saved scope. Do not migrate it automatically.
6. Archive an obsolete chat interface only after continuity is verified and doing so will not affect the existing automation.
7. Never rely on a shared-link export as the continuity mechanism.

## Why this exists

ChatGPT Memory may use past chats, but it does not retain or retrieve every detail on every turn. Humanity Loop therefore assumes conversations are replaceable interfaces rather than permanent databases.
