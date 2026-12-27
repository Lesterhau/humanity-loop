# se-asia-id-civic — bounded civic infrastructure implementation-request review

**Completed UTC:** 2026-12-27 11:52 UTC (Director reviewed with independent source readback).  
**Disposition:** NO QUALIFIED DISTINCT ACTIONABLE SIGNAL in two bounded project reviews. This is a public research receipt, not Worker completion, private Scout clock advancement, adoption, or evidence that Indonesian civic-access needs are absent.

## Starting point and overlap

The existing Worker’s 11:48 UTC result recovered five intake sources and identified Indonesia Civic Stack, but explicitly reported the assigned cell investigation/overlap incomplete. Director followed through on that lead and one distinct public platform only. Checked existing [#19 assignment and acceptance](https://github.com/Lesterhau/humanity-loop/issues/19), [current handoff](https://github.com/Lesterhau/humanity-loop/issues/66#issuecomment-8116265541), prior public Scout receipts (14 filenames explicitly tagged se-asia-id-civic at current main, plus adjacent Indonesian research), and current projects' actual issues, PRs and source ownership. Prior portal complaint/service/BMKG studies and the earlier energy cell are not repeated.

## Indonesia Civic Stack

[Project](https://github.com/suryast/indonesia-civic-stack), MIT, exact current main [727127b91369183038d6faa06d61d66e3077a712](https://github.com/suryast/indonesia-civic-stack/commit/727127b91369183038d6faa06d61d66e3077a712), last push Nov 13; [v1.2.1](https://github.com/suryast/indonesia-civic-stack/releases/tag/v1.2.1) Oct 12. Eight open issue-list entries comprise seven dependency PRs #35/37/38/39/41/42/43 and one user [#44](https://github.com/suryast/indonesia-civic-stack/issues/44), open, unassigned, no comments since Nov15. #44 asks in Indonesian to add Coretax, selects unrelated BPOM module, steps are only “1”, portal verification unchecked. No scoped public endpoint, reproducible defect, acceptance test or maintainer commitment established. [Official DJP Coretax overview](https://www.pajak.go.id/id/kenali-coretax) and [first access](https://www.pajak.go.id/id/coretaxpedia/pertama-kali-akses-coretaxdjp) describe taxpayer account/authentication, registration, filing, payment and signature workflows; no authorized public API scope established. No private data, sign-in, credential use, scraping, or live endpoint probe. Release's proxy issue had documented correction and is not re-investigated.

**Decision:** park #44 until a verified maintainer identifies a bounded publicly authorized operation and acceptance criteria; don't implement unspecified authenticated tax access or resubmit dependency changes.

## Rahat platform

[Rahat public organization](https://github.com/rahataid) describes humanitarian deployments including Indonesia; [platform main 88e74391f87bb2d98592f9f6bd4eb2ea82e97cc0](https://github.com/rahataid/rahat-platform/commit/88e74391f87bb2d98592f9f6bd4eb2ea82e97cc0), MPL-2.0, last push Dec24. Active humanitarian implementation is relevant to access, but issues aren't proven Indonesia-specific.

- [#430 international beneficiary import](https://github.com/rahataid/rahat-platform/issues/430) and [#527 international phone validation](https://github.com/rahataid/rahat-platform/issues/527), open/unassigned, both already have substantive closed-unmerged implementations [#823](https://github.com/rahataid/rahat-platform/pull/823) and [#822](https://github.com/rahataid/rahat-platform/pull/822), closed Dec14. The authors describe regression tests and builds; this is reported upstream evidence, not independently rerun. Closure reason unresolved; [#628](https://github.com/rahataid/rahat-platform/pull/628), [#596](https://github.com/rahataid/rahat-platform/pull/596), [#716](https://github.com/rahataid/rahat-platform/pull/716) still include overlapping country-code/beneficiary changes. Don't reproduce/reopen prior code without maintainer demand or distinct uncovered evidence.
- [#446 environment validator](https://github.com/rahataid/rahat-platform/issues/446) has two open implementations [#854](https://github.com/rahataid/rahat-platform/pull/854) and [#537](https://github.com/rahataid/rahat-platform/pull/537). Do not compete.

**Decision:** existing work has priority; no new contributor request requiring independent patch identified. Reopen only on explicit maintainer request or specific uncovered reproducible regression, using synthetic data. No beneficiary info accessed or exposed, no contact.

## Next operational action

Do not repeat these bounded reviews within this individual cell's 24h public review window. Advance to next oldest independently selected eligible cell using the existing read-only Worker slot; Director preserves the canonical public receipt only. Existing private completion writer remains held; no private date advancement or claim. No external action, clinical/financial advice, expenditure, third G2 case, adoption, or beneficiary outcome.
