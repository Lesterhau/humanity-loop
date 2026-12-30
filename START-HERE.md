# Humanity Loop — Start Here

Use this file when opening a new ChatGPT conversation or replacing a full/archived Humanity Loop chat.

## New master chat

Paste this into a fresh normal ChatGPT conversation:

> **Resume Humanity Loop as the master command-center. Treat https://github.com/Lesterhau/humanity-loop as canonical. Read CHAT-CONTINUITY.md, PROJECT-STATE.md and the current #66 operational handoff first, then the mandatory bootstrap files they name. Reconcile fresh actual automation, GitHub, Undermind, AgentMail, and live-app state within existing access; respect the saved worker's read-only scope and Claude's assigned tasks. Check the integration queue before starting new work. Do not make me restate prior architecture or decisions. Summarize only material blockers/drift, then continue operating from current verified state.**

## Resume viewing the existing hourly worker

Paste this into a fresh chat to resume the existing worker. Opening a new chat is not migration authorization:

> **Resume viewing Humanity Loop's existing Hourly Worker. Treat https://github.com/Lesterhau/humanity-loop/blob/main/CHAT-CONTINUITY.md and the current-scope section of AUTOMATION-PROMPT.md as context. Inspect the existing saved hourly automation and its actual recent results without changing its schedule, identity, prompt or permissions. Preserve the existing worker. Do not create, recreate, migrate, disable or remove it. Report only material blockers/drift and continue the established read-only handoff.**

Any actual migration requires separate explicit owner authorization and a verified safe arrangement preventing duplicate workers; chat saturation alone is not a trigger.

## Canonical hourly instructions

Full hourly worker operating prompt:

- `AUTOMATION-PROMPT.md`

## Continuity/state files

Read first when restarting:

- `CHAT-CONTINUITY.md`
- `PROJECT-STATE.md`
- [Current #66 operational handoff and integration queue](https://github.com/Lesterhau/humanity-loop/issues/66)

## Rule of thumb

- Chat = working interface.
- GitHub / Undermind = institutional memory.
- Hourly log = telemetry.
- This repo is the canonical restart point.
