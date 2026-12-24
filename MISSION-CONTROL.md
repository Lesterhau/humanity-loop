# Humanity Loop Mission Control — END STATE AND CRITICAL PATH
**Owner directive adopted 2026-11-21 (America/Chicago); updated November 22 after the IRS source-audit reconciliation.**

**CURRENT GATE: G2, repeatable zero-new-cash, founder-independent case execution.** G1's fourth historically verified external publication correction is now [WIN-004](WIN-LEDGER.md): the September 18 IRS 2025 EITC multilingual threshold report preceded official six-language corrections independently checked November 7 and again November 22. **No IRS causal acknowledgment**, no newly observed November 22 edit, no actual taxpayer usage. The other OT-005 issues remain unresolved. This is a retroactively recognized fourth recorded correction, not a claim that today's review made the IRS act.

**This is the ONE operational priority framework.** The authoritative machine-readable gate state is [ops/mission-control.json](ops/mission-control.json); the independent outcome record remains [WIN-LEDGER.md](WIN-LEDGER.md). The hourly coordinator must not replace actual evidence with optimistic status narration.

## End state (a TARGET, not a current capability)

Humanity Loop is a **worldwide, permissioned, accountable AI public-benefit operation** that, without the founder having to operate every task, repeatedly identifies a tractable public-interest problem, independently checks official evidence, takes a bounded authorized action, independently confirms an actual external correction or useful adoption, and shares a reproducible public record with the responsible institution properly credited. Keep it viable on zero new cash while the project establishes a sustainable funding model; external volunteers and paid inference are **not dependencies**.

**Proposed ultimate acceptance window:** four independently verified external outcomes per rolling 28 days, at least three distinct regions and three reviewed languages, 30 consecutive days of operation without founder-specific manual steps for ordinary Tier-0 work, **zero** unapproved spending and consequential actions, tested privacy/delete/stop controls and qualified oversight. These are operating targets, *not a promise, current count, or service-level agreement*.

**Units that matter:**
- External correction/real adoption = source-backed, independently verifiable outside change with date, provenance, and attribution caveat. The source-of-truth win ledger currently contains **five** (`WIN-001/002/003/004/005`) historically verified U.S. public-source changes, including two low-causal-attribution IRS corrections. Five historical records are **not** five in the required rolling 28-day window. Public readership or beneficiary usage is not known.
- Report sent, accepted by an inbox provider, reply received, unverified source claim, CI test, model run, public issue, website build, or volunteer response = useful **intermediate evidence**, never a win.
- Independently registered non-owner nodes = a separate scale metric; the core outcome pipeline must function even if this number remains zero.

## Reverse-engineered release gates

| Gate | Achievable condition | Concrete test | Current truth |
| --- | --- | --- | --- |
| **G1** Fourth verified correction | One more externally implemented fix independently checked and entered in WIN-LEDGER | September original report, independent November 7 and 22 official source comparisons, [adjudication](runtime/case-steward/ot005-2026-11-22-irs-outcome-adjudication.md) | **ACHIEVED:** retrospective WIN-004 IRS 2025 translated-guidance correction. Causation unproven. |
| **G2** Repeatable low-cost founder-independent case cycle | Two distinct cases progressed through evidenced discovery, bounded authorized action, and independently checked final disposition, including a case not manually operated at every step | Two distinct end-to-end case receipts, recorded source/agency outcomes and zero new paid API charges | **ACTIVE:** Texas WIC OT-003 (Dec. 14, 18:00 UTC, or substantive publication evidence) and Montana SNAP (Dec. 9 unchanged; parked pending a substantive agency response or a separately planned stale-case disposition). LUMS OT-013 closed unsuccessful. **0 cycles accepted under this new gate.** |
| **G3** Portable governed Foundry | One **real** model-produced public-safe artifact under bounded lease, source review, provider cost stop, negative auth/failure tests and zero duplicate schedulers | Verifiable model outputs, reviewer decision, canonical leases, budget tests | Pending G2; local Ollama is optional, not mandatory to continue case work |
| **G4** Cross-border replication | Verified outcomes in at least two countries; locally appropriate sources, languages and reviewer checks | Official before/after, independent evidence and jurisdiction competence | Pending G3; the Pakistan case is closed without a verified correction |
| **G5** Sustainable global service | Meets end-state 28-day metrics plus privacy/retention, abuse, accessible multilingual intake, review capacity and operating budget | Rolling evidence audit, not an architecture diagram | Pending G4 |

We do not treat **100 or 1,000 agent registrations** as the goal. Additional contributors are optional capacity once they can be permissioned and reviewed safely. The system must succeed with *zero* independent volunteer nodes as an initial condition.

## Parallel development policy — G2 operations, G3/G4 engineering, G5 safeguards

**Release gates remain sequential, engineering does not.** We preserve exactly one active accepted-release gate (currently G2). While actual G2 public-source/agency changes await their defined dates or substantive replies, execute one demonstrably testable engineering task for G3 or G4 **without opening another external case** or requiring recruited volunteers, laptop time, new hosting or paid inference.

The [machine-checked milestone state](ops/mission-control.json) now holds separate `development` fields for G3, G4 and G5. Its selector exposes `parallel_readiness` separately from `active_gate`; the validator rejects any attempt to mark later gates `achieved` before prerequisites. Readiness artifacts are **not accepted public benefit**.

- **G3, engineering IN PROGRESS:** [source-evidence validator](scripts/foundry_source_evidence.py) + [Foundry Lite](scripts/foundry_lite.py) accept a bounded, manually provided, task-matched official-source candidate packet. They can produce a source-specific checklist for an independent reviewer or pass the *untrusted* packet to the local eight-role drafting workflow. They do **not** fetch live URLs, grant source verification, publish, lease canonical tasks, start models automatically or spend paid credits. A genuine eight-stage local model result, independent reviewer, robust lease and provider hard budget stop are still missing. The actual 1B laptop test held safely at stage 2.
- **G4, engineering IN PROGRESS:** the same validator and CI execute source-candidate examples from **Texas WIC (US, English/Spanish)** and **LUMS climate atlas (Pakistan, English)**. The arithmetic checker independently establishes that 84/117 rounds to **71.8%**, which is inconsistent with a claimed 81.6%, while making **no claim about whether 103 or 117 is the correct underlying dataset cohort**. The U.S. bilingual test flags qualified Spanish review as required. These are flagged `fixture_only`; they are not completed new source checks, external outcomes, approved translations, or proof of international operational readiness. [US fixture](foundry-lite/fixtures/ot003-us-bilingual-source-candidate.json) · [PK fixture](foundry-lite/fixtures/ot013-pk-climate-source-candidate.json).
- **G5, scoped:** Hold the end-state service requirements: region/language-qualified review, 28-day externally verified throughput, 30 founder-independent operating days, audited spending, privacy deletion/revocation ([issue #96](https://github.com/Lesterhau/humanity-loop/issues/96)), branch protection ([issue #68](https://github.com/Lesterhau/humanity-loop/issues/68)), and incident recovery. These are **not met**.

**Per-run operating rule:** Priority 1, respond to safety incidents and genuinely new time-sensitive outside evidence; priority 2, move due G2 case work one legitimate step forward; priority 3, when G2 is genuinely blocked waiting on others, complete one preselected G3/G4 **executable** test or gate-blocker repair with a verified result. Do not claim that additional test files or documents alone establish model execution, two-country public outcomes or a sustainable worldwide system.

## November 22–23 G3 execution result: real public HTML acquired without a model

The new [strict one-shot acquisition adapter](scripts/public_source_snapshot.py) has now completed **one real, source-backed GitHub Actions run**, not just a simulation. [Acceptance run #45087747120](https://github.com/Lesterhau/humanity-loop/actions/runs/45087747120) used a compile-time allowlist for the OT-013 Pakistan research page. The actual GitHub Actions JSON artifact was downloaded and inspected. It recorded an HTTP 200 public HTML response, **95,675 bytes**, a SHA-256 content fingerprint, and source-text matches for both `103` and `117` plus the published `81.6%`. A deterministic arithmetic check gave **84/117 = 71.8%**. [Durable public-safe receipt](runtime/mission/2026-11-23-ot013-official-live-source-acceptance.md).

This closes **one G3 engineering subtest: genuine external-source acquisition with provenance and restricted network permission**, using zero AI inference credits. It does **not** mean that a model reviewed the source, a Pakistani institution corrected anything, the underlying school cohort is known, or a genuine G3/G4 release passed. Independent qualified review, one real complete local-model artifact, canonical lease and hard-budget enforcement are still required. The one-off acceptance invocation was intentionally removed from general CI after successful proof; the **manual-only** workflow remains disabled until a user explicitly opts into each public GET. Nothing polls the Pakistani institution automatically.

## November 23 G3 engineering: canonical lease fencing proved in isolated PostgreSQL

Production task coordination **already** uses one `hl_control.tasks` table and atomic initial claims. A read-only audit found that legacy stage write/renew/fail procedures lacked **unique per-lease fencing tokens**: a process using a reused stable worker identity could potentially submit an old result after a new lease. This was a preventive defect discovery, not an observed breach.

[Canonical fenced lease v1](supabase/sql/hl_control_fenced_tasks_candidate_v1.sql) now extends that SAME task table in a **review-only migration candidate**. Every opt-in Tier-0 deterministic claim carries a unique UUID token, monotonically increasing lease epoch, bound worker and expiry. A stale worker, duplicate claim or stage, unauthorized role, expired lease or payment/outreach claim is rejected; expiry dead-letters rather than automatically replays. The old unfenced task interface remains compatible and cannot touch opt-in fenced tasks.

**Actual evidence:** [PostgreSQL 17 isolated CI run #45097124531](https://github.com/Lesterhau/humanity-loop/actions/runs/45097124531) passes real two-client racing SQL transactions, renewed same-owner token rejection, stage/expiry/dead-letter, denied paid-inference/externally writing tasks and legacy regression tests. [Acceptance and cutover limits](G3-FENCED-LEASE-ACCEPTANCE.md). This is **not a production migration**. The existing staging Supabase project was unavailable when read-only queried; no alternative paid branch was created. Provider hard-spend enforcement, real least-privileged DB executor and a reviewed live model artifact are still missing, so G3 remains **development in progress, release not accepted**, and paid Foundry inference stays OFF.

## November 23 — restricted executor authentication: real login proven in disposable CI

[PR #111](https://github.com/Lesterhau/humanity-loop/pull/111) adds a practical G3 acceptance step beyond the earlier synthetic `SET SESSION AUTHORIZATION` tests. Three independent clients authenticated with freshly generated passwords through PostgreSQL's real TCP connection path in a **disposable GitHub PostgreSQL 17 service**. The bounded worker A completed a zero-model, zero-credit task using only private wrapper EXECUTE permissions, never direct table DML. Wrong password, `SET ROLE` escalation, session-identity switching, cross-project access, unauthorized paid-inference tasks, stale token and replay-after-completion were rejected; separate B and unmapped identities were limited/denied. The existing repository and Postgres CI gates passed. [Detailed evidence and limits](G3-FENCED-LEASE-ACCEPTANCE.md).

This is a stronger **authenticated-client engineering test**, still **NOT** a hosted Supabase staging/production LOGIN, a provider-side spending cap, a real AI model run or an accepted independent source outcome. The current zero-cost worker must not be given additional credentials or external authority based on this test alone. G2 remains the active release gate while G3/G4 development can proceed.

## November 22–23 G3 hosted recovery and restricted-executor authorization

[Supabase staging](STAGING-PAUSE-RECOVERY.md) was actually auto-paused after inactivity (per owner screenshot), then restored **in place** through the approved connector, reaching `ACTIVE_HEALTHY` without a plan upgrade or new project. The original hosted **test-only** `hl_foundry_test` UUID lease path passed a one-transaction synthetic claim, wrong-token denial and correct-token completion; the transaction was rolled back and follow-up inspection found **zero** residual task/event rows. This is a *real hosted service health proof*, not a new production-canonical fencing migration.

A separate [restricted-session executor candidate](supabase/sql/hl_fenced_executor_restricted_candidate_v1.sql) adds a narrow, private `SESSION_USER`-bound agent/project authorization layer on top of G3's tested lease token+epoch. [PostgreSQL 17 CI](https://github.com/Lesterhau/humanity-loop/pull/110) confirms a synthetic restricted database principal can claim and finish a deterministic Tier-0 task **without any direct SELECT/UPDATE on the task table**, while an unbound principal or a second principal targeting the wrong project is rejected. New wrappers have no grants to public `anon`, `authenticated` or `service_role`. No new login, credential, migration to hosted staging/production, or worker invocation has been authorized or performed. [Detailed cutover gates](G3-FENCED-LEASE-ACCEPTANCE.md).

This closes the **offline privilege-boundary engineering subtest**, not G3 release. The next gap is a real limited hosted backend identity, secure credential lifecycle and a staged canonical schema/cutover rehearsal, followed separately by provider hard-cost enforcement and a genuinely independently reviewed model artifact. G2's two outside-source case cycles remain the only active release gate, and the existing hourly schedule is unchanged.

## WIP = 2. December active case queue

1. **OT-003 (U.S., English + Spanish).** A Texas WIC fair-hearing PDF still misleadingly implies HHSC assigns an appellant a lawyer. HHSC confirmed the lawyer represents the *agency* and said on November 2 it would remove the sentence. On November 21 the live PDF image still showed both old language variants. A single factual update/request for publication status was sent in the authorized existing thread and **independently read back** at **2026-11-22T04:46:50 UTC**. **Next:** check original PDF for a visibly corrected bilingual version on/after **December 14 at 18:00 UTC** or sooner only after a substantive agency response. No extra routine email. A revised document must actually be retrieved and compared before any **additional** win is considered.
2. **Montana SNAP (United States, English).** The December 9 source check was unchanged. There is no next scheduled check. Reopen only on a substantive agency response or a separately approved disposition. OT-013 (Pakistan) remains closed unsuccessful; its evidence above is historical.

See [the exact read-only next-action selector](scripts/mission_control.py) and [the private-mail-safe action receipt](runtime/mission/2026-11-21-first-outcome-sprint.md).

## Decision rule for EVERY worker cycle

Run or inspect the no-network selector:
```bash
python3 scripts/mission_control.py
```
The output is an **offline decision aid**, not a live external-source scan, a scheduled job, a true cost meter or an autonomous legal/medical/publication authorization.

1. Continue one overdue material incident or genuine urgent outside consent/response first; inspect before answering; don't impersonate a participant.
2. If a **focus case** is due, perform exactly one fresh primary-source read and move it only one legitimate step closer to independent external outcome. Every material action needs INTEND → EXECUTE → independent VERIFY → COMMIT, not merely a self-reported note.
3. If both focus cases are awaiting publication, **do not repeatedly email recipients or generate status updates**. Preserve the next dated checks and inspect substantive replies if available. For active **G2**, test one specific documented end-to-end case-cycle blocker using existing authorized tools and evidence without opening a third WIP case. Replace a focus case only if independently source-backed evidence clearly justifies displacing it. Otherwise report `no_new_evidence`; no simulated case completion.
4. Only count a win when there is **an actual outside change** observed in authoritative sources, cross-checked under [REVIEWER-RUNBOOK.md](REVIEWER-RUNBOOK.md), and correctly recorded in WIN-LEDGER. The repo's offline selector rejects mismatched ledger counts or claimed achieved gates without proof.
5. Use Claude, Gemini, DeepSeek, Perplexity or Ollama **as optional analysis/review tools when accessible within existing approved allowances**. Multiple copies of one model are NOT independent verification. External volunteers are optional; **never** wait for Facebook responses to keep working.
6. Escalate only where owner authentication, spending, irreversible/consequential external actions, private data, platform restrictions or actual legal/medical expertise require human authority. Explicit current broad authorization to conduct bounded project work removes repeated conversational permission-seeking, but never silently removes governance, consent, security, privacy or external-account restrictions.

## What is explicitly out of the critical path

Unlimited scout notes, repeated same-page no-change checks, speculative multi-agent role counts, new cron workers, cloud billing accounts, hosted GPU purchasing, unreviewed AI outreach, endless status PRs, crowdfunding or volunteer recruiting **are not milestones**. Fix these only when a dated deficiency is causally blocking the active gate, and prove that the repair enables a previously blocked test.

## Accountability and correction

- A failed or blocked attempt must report its precise observed failure and next *conditional* check. A self-issued receipt is not an outcome.
- G1 was closed by a conservative **retrospective** adjudication of a previously verified IRS correction; [WIN-004](WIN-LEDGER.md) and the source proof are in the same reviewed PR as the mission-control update. **The next increase to five wins** requires a distinct, newly evidenced outside change and updated ledger/mission state; existing IRS six translated pages never count as six separate wins. The mission gate rejects mismatched historical counts but cannot itself fact-check an external website.
- The existing hourly coordinator remains the **only** Humanity Loop ChatGPT scheduled worker. Foundry AppDeploy remains paused, the 350-credit reserve stays protected, and no extra recurring job is authorized here. Existing security issue #68 (unprotected GitHub main), retention issue #96 and Foundry acceptance issues #14/#16 remain open.
- International ambition requires regionally relevant evidence, human agency and qualified review; U.S.-only corrections cannot be misrepresented as worldwide demonstrated impact.

**Operating constraint:** There is no promise of autonomous future work from this chat alone. The existing separately enabled hourly coordinator can use the repo's current gate and source documents on its scheduled invocations. Check actual run receipts before claiming it executed these new instructions.
