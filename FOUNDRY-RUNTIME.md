# Foundry Runtime and Fallback

> **November 18, 2026 — NEW ZERO-API-CREDIT LOCAL OPTION (SOURCE + CI ONLY):**
> [Foundry Lite](foundry-lite/README.md) now offers an offline zero-model manifest preflight and an explicitly operator-initiated local Ollama text adapter using the existing FoundryControlPlane logical eight-role stages. No cloud model, secret, payment, cron, production task lease, or participant was activated. Deterministic stage/safety tests pass. A real local model-generated artifact has **not** yet been executed and independently reviewed; native AppDeploy Foundry cron remains [] OFF. This is a constrained local implementation, not a verified autonomous production Foundry or independent multi-model fleet. Historical paragraphs describing fallback workers must not be used to enable extra schedules.


> **November 15, 2026 — staging inactivity warning:** Supabase isolated staging project `prisrhkxiwyrbcagxcxx` is still `ACTIVE_HEALTHY` but Supabase warned it may automatically pause after inactivity. Production `jxtcccrlnhkcjfnwlfea` is separate and `ACTIVE_HEALTHY`. Full source-backed, no-spend [staging pause/recovery checklist](STAGING-PAUSE-RECOVERY.md) documents the available synthetic test inventory, restoration, private backup requirements, and fail-safe pause behavior. **Foundry native cron remains `[]` OFF**; do not create keepalive traffic, upgrade billing, retry one-use bridge claims or infer uninterrupted staging availability. The warning is not permission to execute paid AI.

## VERIFIED November 5, 2026 CT — AppDeploy ↔ Supabase staging receipt reconciled

**Latest source of truth:** [Foundry issue #14 checkpoint](https://github.com/Lesterhau/humanity-loop/issues/14#issuecomment-6669276686). This supersedes the *historical* November 3 “no bridge” note below.

- Existing **AppDeploy Foundry Alpha** snapshot `1793911810822` is `READY`; native `cron.json=[]` remains **OFF**. No second worker added.
- Custom authenticated, server-only Supabase Edge Function `foundry-staging-bridge` **v6 ACTIVE** in isolated staging project `prisrhkxiwyrbcagxcxx`. AppDeploy has a matching encrypted dedicated secret; no Supabase service-role key in the app/browser.
- **One actual AppDeploy→Supabase synthetic claim/completion:** task `ftest_appdeploy_bridge_20261104` is `completed` with exactly **1 attempt**, **1 claimed event**, **1 completed event**, and all lease fields released. Stored result marker `FOUNDRY_STAGING_BRIDGE_OK`, `model_calls=0`. Production `hl_control` untouched.
- **Receipt repair:** postgres driver persisted a JSONB *string* instead of object; old readback incorrectly returned a 503 after successful completion. Supabase v6 safely parses both representations and adds **read-only `reconcile-synthetic`**; AppDeploy owner-only `staging-bridge-reconcile` conditionally fixes its *existing* local audit receipt and reads it back. Owner screenshot confirms `VERIFIED ... Foundry has reconciled its receipt. Zero new task claims and AI calls.` Old synthetic execution button is disabled. No retry is permitted.
- **Still outstanding:** one meaningfully scoped, manual, bounded **Tier-0 multi-role draft** with strict token/call/cost controls, provenance, safety first-line fail-closed tests, deliberately induced model/network failure checks, negative anonymous/non-owner 401/403, approval and lease cancellation semantics, independent artifact review, and a controlled production `hl_control` authorization plan. This synthetic test **does not** establish independent adoption, human volunteer time, or real-world benefit.
- **Next unchecked action:** design and deploy a manually owner-consented bounded Tier-0 staging task route, keeping native cron OFF; do not spend credits without explicit permission and a concrete cap. No need to re-run the already completed synthetic task.

## Latest source-verified checkpoint — November 3, 2026 (Central)

**This checkpoint supersedes historical statements below about which Foundry repairs are still only proposed. It does not authorize scheduler activation.** Primary evidence: [issue #14](https://github.com/Lesterhau/humanity-loop/issues/14#issuecomment-6622368227).

- **Existing AppDeploy Alpha app:** `humanity-loop-foundry-alpha-0wls2s`, current tested snapshot `1793760222971`, deployment READY. First-line verifier/governor parsing and original-error preservation fixes are deployed. Native `cron.json=[]` **remains disabled**, and no autonomous multi-agent cycle was executed.
- **Owner identity / one-use gate:** Browser-positive authenticated owner preflight passed; first chosen-ID lock diagnostic persisted and read back; duplicate request produced expected HTTP 409 and did not start work.
- **Single real model probe:** With explicit owner consent, one `ai.generate` request with `thinkingMode:'NONE'`, output cap 128, no tools and zero retries returned the expected marker. AppDeploy's conditional receipt write and consistent readback passed; owner UI displayed `Single AI probe verified and persisted`. This is **not** a Tier-0 artifact, verified external benefit, or complete Foundry cycle.
- **Isolated task-control staging:** In separate staging Supabase project `prisrhkxiwyrbcagxcxx`, new private `hl_foundry_test` schema contains synthetic tasks, approvals, events, and invoker functions. Explicit deny-by-default for anon/authenticated, RLS on. Synthetic Tier-0 task accepted a claim once, rejected a duplicate and wrong-agent completion, allowed correct lease-holder completion, and persisted one claim/one completion event. Approval-required task without approval was denied. **No production task was touched.**
- **Critical limitation:** AppDeploy's model receipt and Supabase's task/lease receipt are still **separate** test systems. There is no authorized server-to-server staging bridge, production control-plane task claim, approved independent deliverable, verified real-world impact, fully tested failure-path HTTP semantics, or bounded autonomous scheduler restart. Ignore any historical mode descriptions that might imply the disabled dedicated ChatGPT Foundry Recovery task is running.

**Next:** Extend isolated staging approval/expiry/cancellation checks; establish least-privilege server-only AppDeploy→staging credential and test-only gateway, then prove one single-owner bounded Tier-0 task lifecycle with approvals/events and independent artifact review before any native cron rollout. Do not enable a second scheduled worker.

This file defines how Humanity Loop keeps the bounded Foundry control spine available when one execution provider is unavailable.

## Goal

Preserve the Foundry function without pretending that provider-specific model execution is vendor-neutral.

The control spine remains:

Scout → Verifier → Project Manager → Builder → 10th Man → Safety Governor → Revision → Outcome Tracker.

Specialists are activated only when the task needs them.

## Runtime modes

### Mode A — independent provider worker

Use the deployed Foundry Alpha worker when its scheduler is healthy and a recent run proves it is executing.

Current AppDeploy surface:
https://humanity-loop-foundry-alpha-0wls2s.v2.appdeploy.ai/

A reachable UI or healthcheck does **not** prove the worker scheduler is active.

### Mode B — dedicated ChatGPT Foundry worker

If the AppDeploy Foundry scheduler is disabled, stale, or otherwise unavailable, the dedicated **Humanity Loop — Foundry** ChatGPT automation executes the bounded Foundry cadence. The main hourly worker is coordination/failover only and must not duplicate a cycle owned by the dedicated Foundry worker.

Dedicated-worker execution is allowed only when:
- the independent worker is verified inactive/stale;
- no equivalent Foundry cycle is already in progress;
- higher-priority pending external failures or time-sensitive safety work do not require the cycle instead;
- a useful, non-duplicative Tier-0 or otherwise authorized task exists.

Do not generate a fake task merely to keep the Foundry busy.

## Single-active-scheduler rule

Never run Mode A and Mode B for the same cycle.

Before fallback:
1. check independent Foundry cron/last-run state;
2. check recent canonical run receipts;
3. claim one fallback cycle;
4. execute;
5. persist the result;
6. release the claim.

If a verified independent provider worker later resumes, the project must choose a single active scheduler and disable/yield the duplicate path before the next cycle.

## Role separation

A fallback cycle may use one underlying model, but roles must remain logically separated.

Each role receives only the context needed for its job:

- **Scout:** problem/opportunity, affected people, why now, smallest useful deliverable, evidence needed, duplication risk.
- **Verifier:** PROCEED/REJECT, unsupported claims, duplication, evidence gates, narrow safe scope.
- **Project Manager:** one-cycle plan, acceptance criteria, dependencies, external-verification needs.
- **Builder:** actual deliverable or concrete external action, not another plan.
- **10th Man:** fatal flaws, manageable risks, unknowns, "If this wins, who loses?", mitigations.
- **Safety Governor:** GO/HOLD with minimum safeguards under `GOVERNANCE.md`.
- **Revision:** incorporate dissent/safety without scope bloat.
- **Outcome Tracker:** success evidence, next review, stale threshold, escalation, closure/falsification.

Generation and validation must not be collapsed into one unexamined judgment.

## Persistence

Fallback cycles are institutional work, not chat memory.

For each meaningful cycle, preserve a compact machine-readable or Markdown receipt under:

`runtime/foundry-fallback/`

Minimum fields:
- run ID;
- started/completed timestamps;
- scheduler mode = `chatgpt-foundry-worker`;
- candidate;
- verification verdict;
- plan;
- artifact/action reference;
- dissent;
- safety decision;
- outcome plan;
- status = completed | held | failed;
- evidence/provenance links where applicable.

Meaningful external actions also update `ACTION-LEDGER.md` / `actions.jsonl` as required.

## Permissions and limits

Fallback does not expand authority.

- Default to Tier-0 reversible work.
- Tier-1 external actions still follow `OPERATIONS.md`.
- Tier-2 still requires human/qualified oversight.
- Tier-3 remains prohibited/specialist-controlled.
- No unrestricted recursive spawning.
- No autonomous financial/legal commitments.
- No unauthorized personal-account use.
- No political persuasion.
- No harassment, intrusion, deception, or coercion.
- No unbounded compute loops.

A child/specialist role never inherits more authority than the parent cycle.

## Provider-neutrality requirement

The fallback is continuity, not the final architecture.

Longer term, separate:
1. deterministic queue/lease/checkpoint state;
2. provider adapters for model calls;
3. tool/action adapters;
4. evidence and safety gates;
5. durable run/event storage.

A provider adapter should be replaceable without changing mission, role definitions, permissions, or outcome criteria.

## Recovery criterion

The independent Foundry blocker is fully resolved only when either:
- its original scheduler is reliably restored; or
- a replacement independent runtime has been live-validated with bounded cost, secrets discipline, checkpoint/retry behavior, role permissions, safety gates, and no duplicate scheduler.

Until then, Mode B keeps the Foundry function alive but should be described as a fallback, not as an independent multi-agent fleet.


## Executable governance preflight

Before a high-impact proposal can move from review to external execution, the runtime must apply the minimum preflight encoded in `scripts/governance_gates.py`.

Required checks:
- independent evidence verification;
- completed 10th-Man review;
- dissent fatal-flaw result;
- Catastrophic-Risk Governor review when trigger conditions exist;
- rollback and containment plan;
- any governance-required human approval.

`GO` permits the workflow to continue subject to normal authorization. `HOLD` requires the missing safeguard to be completed. `BLOCK` stops escalation until the proposal is materially redesigned and independently reviewed.

The adversarial regression suite in `scripts/test_governance_gates.py` must remain green. A model-generated consensus cannot override a deterministic BLOCK/HOLD result.


## Control-plane reference implementation

The provider-neutral reference implementation is `scripts/foundry_control_plane.py`.

It provides:
- immutable agent and parent IDs;
- inherited tool/permission ceilings;
- bounded child count and recursion depth;
- compute-budget ceilings;
- heartbeat/status state;
- task claim/lease semantics that prevent duplicate work;
- retry and dead-letter handling;
- stage/result persistence;
- project/agent compute and environmental usage accounting;
- event history;
- read-only snapshot data for active agents, current tasks, recent outcomes, failures, and usage.

`scripts/foundry_status_api.py` exposes a minimal read-only JSON status surface for serialized snapshots. `/` and `/status` return HTTP 200 with the six snapshot collections only when the serialized reference snapshot is readable and structurally valid (including a genuinely empty snapshot). Missing, unreadable, or invalid snapshots return HTTP 503 with a fixed `snapshot_unavailable` error; they must not be treated as zero workload or activity. `/health` is process liveness only and does not verify snapshot freshness, authority, or availability.

Regression coverage lives in `scripts/test_foundry_control_plane.py`, including a complete bounded task flow through:
Scout → Verify → Assign → Build/Act → Dissent → Safety → Revision → Outcome.

This is the canonical control-plane contract for future provider adapters. A live provider runtime should integrate these invariants rather than reimplement weaker ad hoc state.


## Live transactional runtime

The dedicated ChatGPT Foundry worker now uses the live Supabase/Postgres control plane as its operational state layer.

- Supabase project ref: `jxtcccrlnhkcjfnwlfea`
- private schema: `hl_control`
- stable worker identity: `foundry_chatgpt_hourly`
- canonical database contract: `CONTROL-PLANE.md`

At the start of each dedicated Foundry cycle:

1. call `hl_control.register_or_heartbeat_agent(...)` for `foundry_chatgpt_hourly`;
2. call `hl_control.release_expired_leases()`;
3. claim at most one eligible task with `hl_control.claim_next_task('foundry_chatgpt_hourly', <lease_seconds>)`;
4. if no task exists, do not manufacture busywork merely to satisfy cadence; perform bounded scouting only when useful and enqueue only a concrete, non-duplicative candidate;
5. renew the lease for work that may outlive the current lease;
6. persist each role-stage result with `hl_control.advance_task_stage(...)`;
7. on a recoverable execution failure call `hl_control.fail_task(...)`; retries and dead-letter state belong in the database rather than chat memory;
8. meaningful completion still requires a durable GitHub receipt and any required action/outcome ledger updates.

The database is the concurrency authority. A GitHub receipt is the durable institutional record. Neither replaces the other.

The dedicated worker must never execute a task it did not successfully claim. The main hourly worker must not independently execute a Foundry cycle while the dedicated worker is healthy; it may inspect/control-plane health, enqueue validated work, and recover stale infrastructure.

### Verified recovery behavior

A rollback-wrapped adversarial test has verified:
- successful task claim;
- stage advancement;
- forced failure and requeue;
- successful reclaim;
- forced lease expiry;
- automatic dead-letter after max attempts.

This proves the control plane can recover work without treating a lost chat/session as successful completion.
