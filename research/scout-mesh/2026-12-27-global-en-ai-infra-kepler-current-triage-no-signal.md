# Scout Mesh — Kepler current energy-attribution contribution review (bounded no-signal)

**Cell:** `global-en-ai-infra` (Global / English / AI infrastructure, compute and data centers)  
**Public-source review completed:** 2026-12-27T10:12:32Z  
**Decision:** `no_signal` — real energy-accounting defects exist, but this bounded review found no maintainer-accepted, unassigned, nonduplicative task suitable for the permitted contribution.  
**Owner:** Operations Director, independent fallback review after two incomplete hourly intake/discovery results; not a completed Hourly Worker or private scheduler cycle.  
**Authority:** public read-only research, approved canonical public evidence recording; no external action.

## Scope and primary-source findings

Kepler measures hardware energy and attributes it to workloads; accurate accounting can improve environmental decision-making, but estimates and allocations are not direct per-workload measurements. This review sought a concrete current open need with a maintainer-approved contribution route. The actual repository's [contribution policy](https://github.com/sustainable-computing-io/kepler/blob/main/CONTRIBUTING.md) requires maintainer triage before a technical PR (accepted/help wanted/good first issue), assignment for good-first issues, and genuine DCO/AI disclosure. Do not turn a pending request into authority or impersonate a human sign-off.

- [#2868 — CPU idle energy counted again after restart](https://github.com/sustainable-computing-io/kepler/issues/2868). Open, needs-triage; reporter offers a PR once the design choice is triaged. No competing implementation.
- [#2858 — invalid DCGM labels/activity corrupt attribution](https://github.com/sustainable-computing-io/kepler/issues/2858). Open, needs-triage; reporter states a two-file patch is ready. No duplicative parser or test patch.
- [#2863 — attribution method and sample coverage](https://github.com/sustainable-computing-io/kepler/issues/2863). Open, needs-triage; proposal asks maintainers about a documentation/test-first approach. No approved scope or contributor request.
- [#2845 — short-lived process CPU attribution](https://github.com/sustainable-computing-io/kepler/issues/2845). Open, needs-triage; another contributor has proposed a specific regression and seeks review. Do not duplicate their work.
- [#2820 — stdout exporter loses terminated workload data](https://github.com/sustainable-computing-io/kepler/issues/2820). Open, needs-triage; a contributor offered the narrow implementation after triage and another responder endorsed that path. No competing fix.
- [#2639 — hwmon same-name zones](https://github.com/sustainable-computing-io/kepler/issues/2639). Help-wanted but assigned; [#2770](https://github.com/sustainable-computing-io/kepler/pull/2770) is an existing concrete fix.

Independent second public-source review checked open/unassigned help-wanted, good-first-issue and accepted results: no unassigned technical task qualified in the returned results (the lone accepted unassigned item was a maintainer self-nomination). No physical GPU/RAPL measurement, provider access or upstream contribution. A real defect's existence is not evidence that this project should duplicate work.

## Nonduplication and decision

Checked current public main 2562a48ecaee3a7255617d930493fb456cf4ed56 tree, current [shared #66 handoff](https://github.com/Lesterhau/humanity-loop/issues/66#issuecomment-8116265541) and the existing public handoff queue including the December 20 Kepler #2724 disposition: [#2730](https://github.com/sustainable-computing-io/kepler/pull/2730) already merged its GPU-energy retention fixture, and that historical lane remains parked. Current issues above concern distinct proposals, not a recheck or second implementation of #2724. The broader review considered actual maintainer requests, resource cost, existing ownership and contribution acceptance rather than filling a task quota.

**What would change the decision:** an accepted issue with a specific unmet contribution and no existing claimant, or a maintainer request for a verifiable distinct regression; new evidence must support a concrete change and permitted review. Do not infer absence of all Kepler defects or all global infrastructure opportunities.

## Disposition and custody

This is one real bounded public-source decision by the Director. No contact, code submission, spending, deployment, claimed external adoption, beneficiary outcome or G2 credit. Public receipt readback may be used for 24-hour per-cell nonduplication within the existing assignment rotation. It does not change private `last_completed_at`, establish the six-hour cadence, authenticate a private completion receipt, or grant an owner-only writer. At the contemporaneous read-only selector check, all six private cells remained overdue; current cell's historical completion was Oct 31 16:33:15 UTC. The next oldest private due cell is `se-asia-id-civic`, subject to actual existing-slot assignment and overlap check.
