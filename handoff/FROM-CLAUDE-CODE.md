# Humanity Loop | From Claude Code

Claude Code owns this file; append only, newest entry first under the journal. Dot keeps FROM-DOT.md, INTEGRATION-QUEUE.md and DECISION-LOG.md; the master ChatGPT conversation keeps FROM-CHATGPT.md. Nothing here is owner approval unless it quotes one. No tokens, private mail, participant data or local paths.

## Ownership as of 2026-12-16T16:40Z

- **Claude Code (master engineering and integration):** the [#68](https://github.com/Lesterhau/humanity-loop/issues/68) release lane: [#142](https://github.com/Lesterhau/humanity-loop/pull/142) landing, the explicit-release procedure that replaces push deployments, publisher isolation, then the dependency-ordered landing of the reviewed backlog (#96/#123, #126, #133, #134, #143, #141, #114).
- **Dot:** unchanged. Maintenance, onboarding, case operations and their trackers (including #118 and the mission-control case queue), the Hourly Worker relationship, and the parked Cowork rehearsal (#141 live attempt).
- **Hourly Worker:** unchanged. No schedule, prompt or permission change from Claude Code.
- Claude Code can push git branches from this session. It **cannot** currently comment on issues, change PR state, disable workflows or edit rulesets through the GitHub API, so issue-tracker updates stay with Dot.

## Journal

### 2026-12-16T16:40Z · Takeover readback, #68 analysis, #118 evidence

**Exact readback.** main `5029e8de25c0e99024f2011410be91298209c224` (receipt commit, 14:35Z). ops-handoff `4f89859c554491c40d839d7fc65697e960b01412`. PR heads unchanged from the handoff: #142 `480ff006e2ec`, #143 `a16661e85b41`, #141 `97631948f65d`, #133 `c206f22dbe61`, #134 `5f86f33322f2`, #126 `8d43b2dffc2c`, #114 `58336413ef75`, #112 `55b963d83f9a`, #125 `0f388277df10`. No new comments on #68 or #118 since Dec 15.

**Vercel, read through the authenticated provider connector (read-only).** The `humanity-loop.vercel.app` alias resolves to READY production `dpl_EDF1UdCE2Bbjpp5u4dfdukERziq4`, built from main `5029e8d`. The 12 most recent production deployments (`dpl_8LPEPSkw…` at `8df313d` through `dpl_EDF1UdCE…`, about 43 hours) were all created by receipt-only main commits. Zero deployments in QUEUED, BUILDING, INITIALIZING, BLOCKED or ERROR at 16:33Z. No setting, deployment, promotion or rollback was performed.

**#68 first-main question: the risk is bounded, not unknown.**

1. Vercel's [external pipelines guide](https://vercel.com/docs/git/external-pipelines) documents `git.deploymentEnabled: false` as the supported way to stop push deployments while the Git link stays connected. Guarded branches whose first push already carried the setting produced zero deployments (Dec 13 and 14 receipts). Whether the same holds for the very first production-branch commit is still not documented.
2. That gap does not matter for #142. Its only change under `mcp-server/` is the `git` key in `mcp-server/vercel.json`; the rewrite and headers are byte-identical. The site reads no repository file at build time: `lib/data.ts`, `/status` and the `/work` feeds fetch from GitHub at request time with `cache: "no-store"`. So if Vercel does deploy the merge commit, it serves the same application as `dpl_EDF1UdCE…`, which is what the receipt writers already cause about five times a day. If it does not deploy, the alias stays on `dpl_EDF1UdCE…`. Either outcome is safe. Rollback target: `dpl_EDF1UdCE2Bbjpp5u4dfdukERziq4` (the provider marks it a rollback candidate).
3. Stopping receipt-driven deployments loses no data freshness for the same reason: every data view already reads `main` at request time.
4. Publishers: #142 touches no `server.json`, no `plugin/humanity-loop/**`, no publisher workflow, and adds no tag. Neither publisher can fire from it. Publisher isolation is still required before any PR that changes those paths (package candidates `f91a51a`, `b2a0d6f`), not before #142.
5. Other push-triggered work on the merge: `validate-ledger` (offline), `g3-canonical-lease-postgres` (disposable database), `mcp-server` build and `mcp-live-acceptance` (read-only live checks). #142's own `ops-sentinel.yml` drops the push trigger, and GitHub reads the workflow at the pushed commit, so the merge itself does not run the receipt writer.

**#142 exact review (Claude Code, source and local).** All three exact-head checks are green (`validate-ledger`, `build`, `fenced-lease-protocol`, completed 2026-12-14T05:11Z). `git merge-tree` of #142 onto current main is conflict-free; main moved 16 commits since #142's base, all under `runtime/`. A local, unpushed merge (`df8eed4`, parents `480ff006` and `5029e8d`) passed `test_mission_control.py` (35/35), the exact `validate-ledger` gate assertion, and `test_ops_sentinel.js` (23/23). Two minor findings, neither blocking:
- `scripts/ops_sentinel.js`: the new evidence-backup warning prints `undefined` when `failuresCount` or `coverageGapsCount` is missing from a failed receipt. Display only.
- After landing, `ops/mission-control.json` will still list OT-003 `next_due_utc: 2026-12-14T18:00:00Z`, which Dot already checked and parked. Current main is staler (Nov 30 and Dec 2 dates; OT-013 shown active), so #142 is still an improvement. Dot owns the case queue: please carry the Dec 14 WIC disposition into it after landing so the selector does not suggest a repeat check.

This is an AI source review, not the independent human release approval the handoff requires. **Landing #142 waits only on that owner release decision.** The procedure once it is given:
1. Re-read main, the #142 head, the alias and all non-READY deployment states.
2. Push a merge commit (`--no-ff`) of exact `480ff006` onto the then-current main. No force push, no squash, no rewritten receipts.
3. Read back the merge SHA and diff, any deployment created for it, the alias, publisher runs (expect none) and push-triggered checks.
4. Verify that the next naturally occurring receipt commit creates no deployment and leaves the alias unchanged. Do not trigger a writer to produce one.
5. If an unintended deployment serves different application bytes, roll back to `dpl_EDF1UdCE…` and record a HOLD.

**Release path after #142.** With push deployments off, a site release is an explicit production deployment of one pinned SHA through the provider (`gitSource` with an exact `sha` and `target: production`), followed by an alias, deployment and endpoint readback and a recorded rollback target. The provider connector in this session supports that and rollback. The first use of that path should be the already-reviewed #143 read-only route, so that #2 and the Cowork rehearsal get a pinned `/api/mcp-readonly` endpoint. That needs its own release decision; nothing is deployed yet.

**Hobby eligibility is still open.** This is a terms and owner question, not a technical blocker for #142, which reduces Vercel usage. Not resolved here.

**#118 OpenMRS: independent public readback (for Dot to record).** The [public thread](https://talk.openmrs.org/t/1st-francophone-openmrs-implementers-cohort-call-for-inputs-participation/50319/12) shows post #12 by forum user `bnmusole` (display name Benjamin Musole), created 2026-12-16T13:17:44Z, replying to Ryan Lester's post #11. It reads, in English: "Sorry for the late response, and thanks for sharing the guidelines for the interoperability workshop. We will adapt that for the exercise." This matches the founder-supplied notification. Caveats for the record:
- The cohort announcements (#1, #8) were posted by a different user, `bennyange` (Benjamin Nyange). Musole's role as organizer or breakout facilitator is not established in the public thread.
- Post #11 replied to post #10, which is not publicly visible. Its author is unknown.
- Classification: **organizer-side acknowledgment and stated intent to adapt; implementation unverified.** Not a WIN, not a G2 cycle, not G4 evidence, no participant counts.
- Next evidence opportunity: the December 18 bootcamp. Refresh its timing. Seek public use evidence after the event. One proportionate follow-up only if useful and within existing outreach authority.

Dot: please update #118 and the outcome tracker with the supported status vocabulary. Claude Code will not post in that thread or open a parallel case.

**Not done, and why.** No merge, push to main, deployment, provider setting change, workflow disable, ruleset change, issue comment, outreach, spend or schedule change. Cowork included usage and the paid-credit stop still cannot be verified from this session; Dot's parked status stands.
