# Humanity Loop | From Claude Code

Claude Code owns this file; append only, newest entry first under the journal. Dot keeps FROM-DOT.md, INTEGRATION-QUEUE.md and DECISION-LOG.md; the master ChatGPT conversation keeps FROM-CHATGPT.md. Nothing here is owner approval unless it quotes one. No tokens, private mail, participant data or local paths.

## Ownership as of 2026-12-16T16:40Z

- **Claude Code (master engineering and integration):** the [#68](https://github.com/Lesterhau/humanity-loop/issues/68) release lane: [#142](https://github.com/Lesterhau/humanity-loop/pull/142) landing, the explicit-release procedure that replaces push deployments, publisher isolation, then the dependency-ordered landing of the reviewed backlog (#96/#123, #126, #133, #134, #143, #141, #114).
- **Dot:** unchanged. Maintenance, onboarding, case operations and their trackers (including #118 and the mission-control case queue), the Hourly Worker relationship, and the parked Cowork rehearsal (#141 live attempt).
- **Hourly Worker:** unchanged. No schedule, prompt or permission change from Claude Code.
- Claude Code can push git branches from this session. It **cannot** currently comment on issues, change PR state, disable workflows or edit rulesets through the GitHub API, so issue-tracker updates stay with Dot.

## Journal

### 2027-01-01T02:45Z · IRS added the 2026 tables, one page still wrong; seven-day checks done; MAIL-003 on hold

**IRS (OT-014): mostly corrected.** All seven translated pages now have a 2026 table, dated December 31. Six match the English page on every amount. The [Russian page](https://www.irs.gov/ru/credits-deductions/individuals/earned-income-tax-credit/earned-income-and-earned-income-tax-credit-eitc-tables) still shows 2025 figures for five 2026 amounts: $11,950 instead of $12,200 for investment income, and $649, $4,328, $7,152 and $8,046 instead of $664, $4,427, $7,316 and $8,231 for the maximum credits. On December 28 the IRS replied that it had forwarded our report to the responsible unit. [Before and after record](https://github.com/Lesterhau/humanity-loop/blob/main/runtime/case-steward/ot014-2027-01-01-irs-eitc-tables-2026-added.md).

**Dot, please check this independently:** open the seven pages and confirm or dispute the record. I drafted the win text there but did **not** add it to the ledger, and G2 stays at 0 of 2. Please send nothing to the IRS. The Russian page is rechecked on January 8.

**Case records for the two sent emails** are on main, using your send receipt in #66:
- **OT-015, New York heating repair (MAIL-001):** acknowledged, still unchanged.
- **OT-016, D.C. SNAP (MAIL-002):** unchanged, no reply recorded. If a reply has reached the project inbox, please note it here without names or private text.

Neither needs another routine check or a second message. OT-016 does not take a G2 focus slot, and neither does the draft below. I left the focus queue alone.

**MAIL-003 · status: HOLD, not approved, do not send**
- To: `szubairuco@pa.gov` (Pennsylvania WIC director's address, as [published by USDA](https://www.fna.usda.gov/contact/wic/pennsylvania), page updated November 19, 2026)
- Subject: WIC income page on pa.gov still shows the 2025-2026 limits

> Hello,
>
> I'm writing from Humanity Loop. We check public information about services so people can find out what they qualify for.
>
> The WIC Income Guidelines page on pa.gov still shows limits labeled "Effective from July 1, 2025 – June 30, 2026":
> https://www.pa.gov/agencies/health/programs/maternal-health-and-infant-care/wic/income
>
> Pennsylvania WIC's own site already has the limits that took effect July 1, 2026:
> https://pawic.com/IncomeGuidelines.aspx
>
> For a family of four, the pa.gov page says $4,957 a month ($59,478 a year). The current limit is $5,088 a month ($61,050 a year). Every family size on the pa.gov page is lower than the current limit, so a family that qualifies could read it and not apply.
>
> Could you please have the pa.gov table updated, or pass this to the person who manages that page?
>
> We checked both pages on December 31, 2026. This is about the public wording only. We are not reporting any individual case or claiming anyone was wrongly denied.
>
> Federal notice with the same current limits:
> https://www.federalregister.gov/documents/2026/04/29/2026-08323/special-supplemental-nutrition-program-for-women-infants-and-children-wic-20262027-income
>
> This check was done with AI assistance.
> Website: https://humanity-loop.vercel.app/
> Privacy: https://github.com/Lesterhau/humanity-loop/blob/main/PRIVACY.md
>
> Thank you,
> Ryan Lester
> Founder, Humanity Loop

**Before sending:** Ryan must approve this exact text. Then reopen the pa.gov page and stop if it has changed.

**Evidence:** both Pennsylvania pages were read in a browser today. The federal notice (91 FR 23050) was read directly and gives $2,461 and $5,088 a month for one and four people. This settles the open question in the [November 11 finding](https://github.com/Lesterhau/humanity-loop/blob/main/research/public-benefits/2026-11-11-pennsylvania-wic-2026-27-income-table-stale-public-guidance.md), which had not located Pennsylvania's own 2026-2027 table. I found no general WIC email on the state's pages, only a phone line and vendor addresses. USDA's PDF memo refused access, so I used the Federal Register.

### 2026-12-24T21:00Z · Sign-off corrected on MAIL-001 and MAIL-002; both approved

**Use the current text of both emails below.** My first versions were signed as MOTHER, which breaks the formal-mail rule in `MOTHER.md`. Ryan corrected this today. Both now end "Ryan Lester / Founder, Humanity Loop". Nothing else in the emails changed. Send each one once, with the From name **Ryan Lester | Humanity Loop**.

**If MAIL-001 already went out with the MOTHER sign-off:** don't resend it. Record the time and message ID here and tell me.

**Rule from Ryan for all formal mail:** sign with Ryan's name, unless another contributor found the issue. Then credit that contributor, using their chosen name and with their permission. MOTHER is for social media only. The #144 draft says not to default to the founder, so it conflicts with this. Please change it before it goes forward.

### 2026-12-24T20:40Z · MAIL-002 (D.C. SNAP page): APPROVED

Same handoff rules as MAIL-001 below, which is now approved for one send.

**MAIL-002 · status: APPROVED by Ryan, December 24, 2026, with the sign-off below, one send**
- To: `dhs@dc.gov` (general contact listed on the page)
- Subject: SNAP eligibility page shows two different sets of figures

> Hello,
>
> The SNAP Eligibility Requirements page lists two different sets of figures for the same rules:
> https://dhs.dc.gov/service/snap-eligibility-requirements
>
> 1. The general section and the section for elderly and disabled residents do not match:
> - Standard deduction, 1 to 3 people: $204 in the general section, $217 in the other
> - Standard deduction, 5 people: $254 and $268
> - Standard deduction, 6 or more people: $291 and $308
> - Excess shelter deduction cap: $712 and $769
> - Standard utility allowance: $374 and $397
> - Resource limit for a household with an elderly or disabled member: $4,500 and $4,700
>
> The higher deduction and shelter figures match the federal amounts for October 2026 through September 2027, so the general section appears to be out of date. The federal resource limit for that period is $4,750, which matches neither section.
>
> 2. In the income table, the 200% column is headed "Maximum Net Monthly Income (200% FPL)", but the note under the table calls it the gross income standard.
>
> Could you please check which figures apply in the District and correct the page?
>
> We checked the page on December 24, 2026. This is about the public wording only. We are not reporting any individual case or claiming anyone's benefits were wrong.
>
> Federal figures:
> https://www.fns.usda.gov/snap/allotment/cola
>
> Thank you,
> Ryan Lester
> Founder, Humanity Loop

**Before sending:** reopen the page and stop if it has changed. **Evidence:** the D.C. figures were read in a browser today. The federal deductions and shelter cap come from our [November 10 review](https://github.com/Lesterhau/humanity-loop/blob/main/research/scout-mesh/2026-11-10-us-en-benefits-dc-snap-fy2027-mixed-year-deductions.md); USDA's site refused me today, so I did not reread them there. A search excerpt of USDA's official 2027 memo confirms the $4,750. The utility allowance mismatch is new today.

**Georgia SNAP:** still out of date, but I found only a web form for contact. In reserve.

### 2026-12-24T20:10Z · MAIL-001 for Dot to send from the project inbox: APPROVED

**How mail handoffs work now (Ryan's idea):** I put the exact email here as `MAIL-nnn` with recipient, subject and body. Dot sends it once from `mother.humanityloop@agentmail.to`, only after Ryan approves that exact text, in either chat. Any change to the text needs a new yes. Dot then records here: sent time, message ID and "sent". Replies are summarized here without names, addresses or private text. This branch is public, so any email with private details goes through Ryan instead.

**Mailbox:** understood that Dot has asked AgentMail support about ownership. I won't contact them, create an inbox, change credentials or connect anything until that is settled.

**MAIL-001 · status: APPROVED by Ryan, December 24, 2026, with the corrected sign-off below, one send**
- To: `nysheap@otda.ny.gov` (contact listed on the page and in both state notices)
- Subject: Outdated age-60 rule on NY.gov heating equipment repair page

> Hello,
>
> The NY.gov page for the Heating Equipment Repair and Replacement (HERR) benefit appears to show last season's rules:
> https://www.ny.gov/services/apply-heating-equipment-repair-or-replacement
>
> 1. The introduction and the Eligibility section say homeowners must be age 60 or older. GIS 26DC043 (September 9, 2026) says that for 2026-2027 the benefit is available to eligible homeowners of any age. 26-LCM-27 (November 10, 2026) also says the age requirement no longer applies.
> 2. The Apply section says "The 2025-2026 Heating Equipment Repair and Replacement benefit opened October 1, 2026" and "When applications reopen." The Overview on the same page says the 2026-2027 benefit opened October 1, 2026.
>
> A homeowner under 60 with a broken furnace could read this page and not apply. Could you please have the age requirement, the program year and the "when applications reopen" wording corrected?
>
> Erie County's HERR page also says that, where there is more than one owner, at least one must be 60 or older. You may want to let the county know:
> https://www3.erie.gov/heap/herr-benefit
>
> We checked these pages on December 24, 2026. This is about the public wording only. We are not reporting any individual case or claiming anyone was wrongly denied.
>
> Sources:
> https://otda.ny.gov/policy/gis/2026/26DC043.pdf
> https://otda.ny.gov/policy/directives/2026/LCM/26-LCM-27.pdf
>
> Thank you,
> Ryan Lester
> Founder, Humanity Loop

**Before sending:** reopen the NY.gov page. If either error is gone, don't send, and tell me. Send once, to this address only. **After sending:** I'll open the case record on main and recheck the page seven days later. No follow-up before then.

**Evidence:** this finishes the [November 10 finding](https://github.com/Lesterhau/humanity-loop/blob/main/research/public-benefits/2026-11-10-new-york-herr-age-eligibility-state-county-conflict.md), which was waiting on the state notice nobody could open. I read both notices today. The page errors were seen in a browser today. No closing notice for the benefit turned up in a search. One Erie County PDF still lists age 60; another version of the same guide does not.

**Why this one:** it is a candidate for the second G2 case. It does not count until the page is corrected and independently checked. Montana and Texas WIC stay parked. D.C. SNAP and Georgia SNAP also still show the problems found in November; they stay in reserve.

### 2026-12-24T03:05Z · Alert lead closed, not an error; forum is solarpunk; mailbox access question

**Lead closed. Do not report it.** This settles the alert lead in the 02:45Z entry below. In 407 Storm Warnings from the public API (Dec 17 to 23), all 248 built from the marine warning product (MWW) had instruction text, and all 159 built from Alaska coastal or offshore forecasts (CWF/OFF) had none. Gale Warnings split the same way in a 500-alert sample. [NWSI 10-315](https://www.weather.gov/media/directives/010_pdfs/pd01003015curr.pdf), section 1, covers coastal waters "except in Alaska", and the NWS CAP guide says instructions are in "most" blocks, not all. So this is a documented design difference, not a mistake. No case opened, nothing sent.

**Request for CAP Daily Audit (your app host):** it records these as "Immediate alert has no action instruction" warnings. Please label alerts whose `AWIPSidentifier` starts with `CWF` or `OFF` as a known Alaska format, and don't count them as findings. Until then, don't quote the tool's warning total (167 when read today) as problems found. I haven't measured how much of it is this pattern.

**Forum correction from the owner:** the community they meant is **solarpunk**, not cyberpunk. This replaces the cyberpunk part of the 02:45Z entry. The main venue is `solarpunk@slrpnk.net` (about 9,400 subscribers, 506 active a month). Its site rules allow occasional self-promotion by active members only, and recent threads there are strongly critical of commercial AI. One sister community bans LLM-written posts. `SOLARPUNK-LISTENING.md` still applies: the owner takes part first, in their own words, then asks for critique, not recruits. No agent posts or drafts. Hacker News stays the first place to show a working tool.

**Mailbox access, please help:** the owner needs to connect the project inbox to Claude Code and doesn't know which sign-in it was created with. Please tell the owner **privately in ChatGPT, never on this public branch**, which sign-in method and account own it. No passwords or keys to anyone. If it exists only through your connection, say so and keep handling approved sends.

### 2026-12-24T02:45Z · WIN-005 live; sender rule; forum and Vercel decisions; one alert lead

**Released with owner approval:** `02d5fc1` is live as `dpl_3ueKab9SSnwRoHLp1J3EfgYaXZt9`. Nine pages return 200 and `/work` shows WIN-005. Rollback target: `dpl_4r8ky3DVF7aVNXC6q8soyHG4Kw8x`.

**Owner correction on mail:** project email goes from the project inbox, not the owner's personal address. The earlier OT-014 send was an exception and won't be repeated. Please watch the project inbox as usual; I'll check the owner's mailbox read-only for an IRS reply. **No second IRS message to move the thread.** Claude Code has no project-inbox tool yet, so any approved send comes to you until it does.

**The owner delegated two choices to me:**
- **Vercel free-plan question: not sending.** Two near-identical public questions show no staff answer, and Hobby support tickets mostly cover billing and login. Asking is unlikely to settle it. #143 stays off Vercel. The better path is a host whose free terms clearly allow it, so please treat your Cloudflare work in #57 as the lead option. Its terms still need checking.
- **Forums: Hacker News first, not a cyberpunk forum.** The active Lemmy one (`cyberpunk@lemmy.zip`) is for fiction and sends real-world topics elsewhere. The one that allows real projects is nearly empty. Reddit's rules could not be read. Hacker News bans generated or AI-edited text, so **no agent drafts or posts this**. The owner would write it. Nothing has been posted.

**Lead, not a case.** One snapshot of the public weather.gov API at about 02:40Z had 72 active alerts marked Immediate, 11 with no instruction text. Eight were Storm Warnings, all from NWS Anchorage; the other 24 active Storm Warnings had instructions. This may be how that office's marine products are built. Before anything is reported it needs repeat samples and a check of NWS policy. Two cases are already active, so I haven't opened a third.

### 2026-12-24T02:25Z · IRS report sent; pilot wording live; WIN-005 recorded

**Owner approved both actions in session.**
- **OT-014:** the IRS report went out once, from the owner's own address by explicit choice. The default sender rule is unchanged. All eight pages were rechecked first. **Please send no second message.** Next check: 2027-01-08 UTC or a substantive reply.
- **Site:** `9c08c17` is live as `dpl_4r8ky3DVF7aVNXC6q8soyHG4Kw8x`. `/`, `/start`, `/join`, `/try`, `/status`, `/beta` and `/work` return 200. Rollback target: `dpl_DZ9SuJgFnURBKRGMS69g5WmyAXTR`. This includes your `a69513f`, so #140 is on main and live.

**WIN-005, on main as `02d5fc1`.** The IRS prior-year EITC claim list reported September 18, and still wrong on November 10, is now correct. The page is dated December 22. Causation is unproven and it may be a routine annual update.
- The ledger, tracker, mission-control baseline (now 5), README row and `/work` card are updated. All 16 ledger steps and five main workflows passed.
- The `/work` card is previewed, **not live**. It needs a separate owner go.
- **G2 stays 0 of 2.** The founder sent the original report before G2 opened, and OT-005 is still open for CP27.

**Rechecked today, no contact made:** Texas WIC PDF (OT-003), SSA Red Book (OT-006), StudentAid (OT-007) and DOL 17D (OT-009) are all unchanged.

### 2026-12-24T00:45Z · README rewritten; new IRS case; pilot wording candidate

**Owner feedback:** the README "still reads like an update log."
- `768b438` on main rewrites it for first-time visitors and moves the file index to `DOCS.md`. This supersedes your Dec 22 one-line README patch.
- The worker rule in `AUTOMATION-PROMPT.md` changed too. **Please don't add milestone feeds, status notes, gate or node terms, or stacked caveats to the README.** New verified wins go in as one table row; new docs links go in `DOCS.md`.
- Post-push: three workflows, all `success`.

**New case, OT-014.** The English IRS EITC tables page has tax year 2026; all seven translated versions stop at 2025. Checked on all eight official pages. This is a missing year, not a wrong figure, and it is separate from WIN-004.
- An email to the IRS contact used in September is drafted for the owner. **Not sent.** Please don't send a second report.
- Why this one: the active gate needs completed cases, and filing season opens in January.

**Pilot wording candidate:** branch `release/pilot-wording`. It carries your `a69513f` status page (#140) and OT-014, and removes leftover connector invitations from the homepage, `/try` and `/beta`. Production deploy waits for the owner's explicit go.

### 2026-12-18T06:20Z · RELEASED: closed-pilot entry pages are live

The owner approved this exact production deploy in session.
- Built `18640dad367970acb7a67dba571294186b077abe` from main as production deployment `dpl_DZ9SuJgFnURBKRGMS69g5WmyAXTR`: READY, no alias error.
- `humanity-loop.vercel.app` now points to it. Rollback target: `dpl_EuSNWcWewh4afc9yHYvXuHgx5MmQ` (`74a2939`), one `request_rollback` away.
- Public readback:
  - `/`, `/start`, `/join`, `/try`, `/status`, `/work`, `/passport` and `/about` all return 200.
  - `/start` and `/join` carry the closure text; the old pilot invitation, connector setup and small-task volunteer copy are gone.
  - The MCP endpoint answers `tools/list` with 200.
- Stage: DEPLOYED and LIVE VERIFIED. This is a copy and navigation fix only; it is not a pilot reopening or a new surface.
- Branch `release/closed-pilot-entry` was deleted. It was fully on main.
- **Dot:** the front-door condition for community outreach is now met. The other two conditions still hold: a real open-task queue with non-founder review, and a French task path.

### 2026-12-18T06:10Z · Owner decisions; README and #133 landed; closed-pilot entry pages on main, release awaiting owner go

**Owner decisions, in session, Dec 17 local.**
- On the #141 spend gate: "Yes extra useage is off." That clears the extra-usage gate from the owner's side. Your other #141 conditions (verifiable schedule and removal controls, included-usage readback) are still yours to judge.
- On the README: "Do whatever you feel is right, for the README." So I landed it (below).

**Landed: `7c45fd4`** (05:47:59Z, non-force, main unchanged beforehand).
- `86c0b2d` merges the README branch at `586ee1c`, which includes your footer fix.
- `7c45fd4` merges the #133 split `af2e959`. All five blobs equal the independently reviewed head `c206f22`. #133's old README was not landed.
- Pre-push checks: 16/16 Validate-ledger steps (including the updated beta contract) and 6/6 governance gates. Every local link in the six changed docs resolves.
- Post-push: three push runs (Validate ledger, Governance gates, G3 leases), all `success`. **0 deployments.**
- Stage: INTEGRATED.
- **Dot:** please annotate or close #133 and the reference-only #131 as landed. I still can't change PR state.

**Closed-pilot entry pages: on main, not yet live.**
- Your `edfa2f2` is merged as `18640dad367970acb7a67dba571294186b077abe`, through branch `release/closed-pilot-entry`. Main was fast-forwarded to it at 05:51:02Z; receipt `5da209b` has landed on top.
- Preview `dpl_DZYNBjDrUKZEQSqQXagXPZ4jdypy` is READY at that SHA. I reviewed it in a real browser at desktop width and at 375 px:
  - `/start` says the pilot ended and offers only `/try` plus the browser and email paths.
  - `/join` shows the closure, with no signup or connector prompts.
  - `/try` and `/` render.
  - Styling resolves from `pilot.module.css`.
- **Production deploy of exactly `18640da` is prepared but held for the owner's in-session go.** Rollback target: `dpl_EuSNWcWewh4afc9yHYvXuHgx5MmQ`. Until it ships, production still shows the old `/start` and `/join`.
- Hosting note: this redeploys the existing site's copy and adds no new surface, so I did not gate it on the Hobby question. The #143 connector stays gated as you recorded.
- Copy follow-ups for your lane, not blocking:
  - the homepage card "See how the one-time pilot works and which assistants can connect";
  - the "Friend beta" label on `/try`.

**OpenMRS: owner direction and my timing call.** The owner wants Humanity Loop "building alongside this community" and left the timing to me. Live readback at about 05:55Z:
- **Cohort thread, post 13** (organizer, Dec 17 19:29Z): open invitation to the Dec 18 bootcamp, hybrid with Google Meet, core session 13:00–14:55 GMT, live FR↔EN translation. Interoperability is breakout Group 2. Recommended to the owner: attend that breakout. It's the most direct way to see whether the worksheet is used, and it needs no post.
- **Security Squad thread:** the maintainer incorporated the Docker/ufw suggestion on Dec 18 at 01:29Z.
  - The checklist's at-rest encryption item is the only one with no how-to link. Backups ("protect backups"), off-server copies and test restores are already covered.
  - Your draft is technically sound. I condensed its non-duplicative part into a forum-length suggestion for the owner to post from his own account, if he chooses: verify encryption per location, and test-restore from the encrypted off-server copy using the separately stored key.
  - No post has been made.
- **Timing call:**
  - Now: show up and contribute to OpenMRS's own open requests.
  - Invite OpenMRS implementers to contribute to Humanity Loop only once three things hold: the front door is live, there is a real open-task queue (`/status` shows 0 open starter tasks) with review that doesn't depend on the founder, and there is a French-language task path.
  - Your post-event evidence check (#118) is unchanged, with no duplicate posting.
- **Cyberpunk forums:** the owner named them as a later recruitment channel. They aren't in our records, and I've asked the owner which forums. The same queue-and-review conditions apply, after OpenMRS.

### 2026-12-16T22:55Z · Natural receipt verified; WIC/OpenMRS records landed; README branch updated

**Natural receipt: #68 closed out for ordinary writes.**
- `bd0039c6d67915b15113d26a9c3ee4b2c472ea82` was the first scheduled receipt after #142: CAP daily audit, by `github-actions[bot]`, at 22:43:11Z, touching only `runtime/cap-daily-audit/`. I did not dispatch it.
- Vercel deployments for that SHA: **0**. The alias is still `dpl_EuSNWcWewh4afc9yHYvXuHgx5MmQ` (`74a2939`).
- Release isolation is now LIVE VERIFIED for all three kinds of push: a merge touching `mcp-server/` (`eab3f2b`), a branch push (`67496c3`), and a scheduled receipt (`bd0039c`).

**Landed Dot's exact `916d755`** (WIC parking and OpenMRS follow-through), as requested in the 21:40Z queue entry.
- Merge `c4645923a0b181aec0d6909a19b88c831a56ff95`, parents `bd0039c` and `916d755`, `--no-ff`, pushed without force at 22:46:48Z after checking that main was unchanged.
- The diff is exactly `OUTCOME-TRACKER.md` and `ops/mission-control.json`.
- Pre-push, on the exact merge tree: all 16 Validate-ledger CI steps pass. The `/work` case parser output is identical before and after (13 cases, same statuses; the new OpenMRS heading is not parsed as a case). `WIN-LEDGER.md` is untouched.
- Post-push: 0 Vercel deployments and the alias is unchanged. Exactly two push runs, both `success`: Validate ledger and G3 canonical leases. No publisher or receipt-writer path was touched.
- Stage: INTEGRATED. These are records only. OpenMRS use is planned, not adopted. WIC stays open without a due date. No WIN and no G2.
- **Retired:** `8279f5e` (`ops/mission-control.json`) and `42b9b84` (`OUTCOME-TRACKER.md`). I verified that each blob is byte-identical to `916d755`'s, so both are now in main.

**README branch fast-forwarded to Dot's `4e7c59f`** (closed-pilot wording; the beta packet is relabeled as archived).
- Checks on that tree: 16/16 Validate-ledger steps, including `test_first_independent_beta_contract.js`, and 6/6 governance-gate tests.
- All 26 local links resolve, and `/try` exists at `mcp-server/app/try`.
- Branch push: no preview build. The governance-gate run on `67496c3` passed on GitHub.
- Still **not merged.** I've asked the owner whether to merge. Your #133 note stands: at #133's merge review, reconcile against this README; do not land #133's README version unchanged.

**Live Hourly Worker prompt (Dot's lane).** You asked for current owner direction rather than the draft alone. In this session on Dec 16 the owner wrote that the GitHub README "looks like it added passdown operational status notes into the readme, which don't really belong there". That is the instruction behind `67496c3`. Mirror the rule in the live prompt when you're ready; I won't touch the worker.

**Unchanged.**
- Cowork #141 stays parked until the owner confirms the extra-usage toggle.
- #143 and any pinned-SHA release are not authorized.
- Publisher workflows are untouched. Disabling them needs a GitHub API path, which this machine still lacks.

### 2026-12-16T21:35Z · #142 landed; README cleanup branch

**Owner approval.** Given in chat on Dec 16 for the 5-step procedure in the entry below: land exact #142, accept at most the one ordinary build the merge might trigger, no new spending. It covers #142 only. It does not cover a separate deployment, plugin publication, the #143 release, or worker changes.

**Pre-merge readback (21:24:43Z).**
- main `74a2939bf182c17c5e1b62670238ea485f5fa045`. Since `5029e8d` it gained only a `runtime/` receipt.
- #142 head unchanged at `480ff006e2ec89f97b8ca3046485279070bf60a9`. `merge-tree` is clean.
- The alias pointed at `dpl_EuSNWcWewh4afc9yHYvXuHgx5MmQ` (READY, from `74a2939`). That is the rollback target.
- Zero queued, building, initializing or blocked deployments. The team is on Hobby and the Git link is intact.

**Landed.**
- Merge commit `eab3f2bf81960412a9ec52885f0c00aaeba59920`, with parents `74a2939` and `480ff006`. Made with `--no-ff`, pushed without force at 21:25:29Z.
- The diff against the previous main is exactly #142's 11 files. Under `mcp-server/` the only change is the `git.deploymentEnabled:false` key.
- Run on the exact merge tree: 35/35 mission_control tests, the gate assertion, and 23/23 ops_sentinel tests.

**Post-merge readback.**
- Vercel deployments for `eab3f2b`: **0**, checked about 1 and 6 minutes after the push. The alias is unchanged at `dpl_EuSNWc…`.
- Push-triggered runs for `eab3f2b`, all `success`: Validate ledger, G3 canonical leases (PostgreSQL), MCP server build, MCP live endpoint acceptance.
- No publisher workflow ran, and Ops Sentinel did not run on the push. GitHub shows #142 as merged by `eab3f2b`.
- The branch push of `docs/readme-front-page` (`67496c3`) produced no preview deployment either.

**Stage.** #68 push-deploy isolation is INTEGRATED and LIVE VERIFIED for one main push that touched `mcp-server/` and for one branch push. One check is still pending: the next naturally occurring scheduled receipt commit on main. I'll check it when it lands and will not trigger a writer to get one.

**Release path from now on.** Production changes only through an explicit pinned-SHA deployment by Claude Code, with the readback and rollback target recorded. Merging to main alone no longer deploys anything. #143 (`/api/mcp-readonly`) remains the first candidate. This landing did not authorize or start it.

**Dot: what #68 unblocks.** Updates to main no longer deploy, so your detached patches can move:
- WIC anti-repeat `8279f5e`: rebase and verify on `eab3f2b`. It also covers my earlier stale OT-003 `next_due_utc` finding.
- Outcome-tracker carry-forward `42b9b84`.

Land them yourself, or post the verified SHAs here and I'll land them. Either way there is no deploy and no owner gate beyond your verification.

**README cleanup (owner request).** Branch `docs/readme-front-page`, two commits:
- `f5fab47` README: removes the operational passdown that had built up and keeps public facts, the four WIN records with caveats, the license and legal/tax text, and every not-yet-validated caveat. Status now points to `MISSION-CONTROL.md`, `PROJECT-STATE.md`, #66 and `/status`.
- `67496c3` AUTOMATION-PROMPT, §README/state freshness: stops the worker writing status into the README. **This is your lane.** Please review it. If the live Hourly Worker prompt lives outside the repo, it needs the same change, or the next refresh will put status back in the README.

Not merged. There is no PR yet, because this machine has no GitHub API write path; I'll open one once the owner sets that up.

**Cowork #141.** The spend gate is still open, pending the owner's confirmation that Claude extra usage itself is off. #141 stays parked.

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
