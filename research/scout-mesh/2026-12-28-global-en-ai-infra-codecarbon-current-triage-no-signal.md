# Scout Mesh - CodeCarbon energy and water accounting: bounded no-signal

**Cell:** `global-en-ai-infra`  
**Public-source review completed:** 2026-12-28T10:13:15Z  
**Decision:** `no_signal`  
**Owner:** Operations Director, public review only; not a private scheduler or Worker completion.  
**Scope:** Current open energy, water, and resource-accounting contribution opportunities in [CodeCarbon](https://github.com/mlco2/codecarbon) at master [6f4d1ac](https://github.com/mlco2/codecarbon/commit/6f4d1acfbbff5c655dc3517e218ca2f401fadeb3). The Dec 27 Kepler review is distinct and its exclusion expired at 10:12:32 UTC. No live workload, paid API, external write or second collaboration.

## Specific findings

- [#1499](https://github.com/mlco2/codecarbon/issues/1499): reported on-site WUE denominator error; example 2 IT kWh, 0.5 L/kWh and PUE 1.5 yields an erroneous 1.5 L instead of 1 L. Existing [PR #1502](https://github.com/mlco2/codecarbon/pull/1502) addresses the correction; original contributor was asked to review [PR #1407](https://github.com/mlco2/codecarbon/pull/1407) (indirect electricity water) and reported having done so. Do not duplicate this fix or conflate the two water terms.
- [#947](https://github.com/mlco2/codecarbon/issues/947): collaborator reopened a broad data-refresh request after the UK grid integration merged. A contributor has already compared 40 GCP carbon-intensity rows and offered a data contribution; another has proposed regional PUE/WUE defaults with provider-source examples. Differing lifecycle/operating intensity bases and source rights remain relevant. No duplicate table or defaults proposal.
- [#1496](https://github.com/mlco2/codecarbon/issues/1496): container RAM allocation versus host memory estimation. Existing [PR #1497](https://github.com/mlco2/codecarbon/pull/1497) and a proposed independent bounded check already cover the reported concern; no physical power measurement by Humanity Loop.
- [#1494](https://github.com/mlco2/codecarbon/issues/1494): invalid measurement interval can create scheduler busy loops; [PR #1495](https://github.com/mlco2/codecarbon/pull/1495) and a current contributor request overlap.
- [#1510](https://github.com/mlco2/codecarbon/issues/1510): task stop can misattribute energy; [PR #1511](https://github.com/mlco2/codecarbon/pull/1511) and a contributor's explicit claim overlap.
- [#1328](https://github.com/mlco2/codecarbon/issues/1328): restarting the tracker may distort duration; contributor is awaiting maintainers' decision on rejecting or supporting restart. No second patch.
- [#1376](https://github.com/mlco2/codecarbon/issues/1376): coordinate precision documentation mismatch; [PR #1385](https://github.com/mlco2/codecarbon/pull/1385) is open, and a member proposed closing the issue. No parallel privacy patch.

The repository's [contribution guidance](https://github.com/mlco2/codecarbon/blob/master/CONTRIBUTING.md) encourages focused fixes and tests. Search for unassigned open help-wanted and good-first items returned #600, #246, #404, #384 and #1423. Actual issue threads show an existing Spark plugin/prototype and volunteer request (#600), existing offline-upload discussion and contributor proposal (#246), repeated offers and unresolved interface design (#404), existing custom intensity parameter per contributor reports and competing proposals for a supercomputer dataset (#384), and an open screenshot PR plus active volunteer claim (#1423). None is a clear distinct high-value unclaimed contribution on this evidence.

## Disposition

No new contribution was launched. Existing Viridis delivery remains the external collaboration in flight. Revisit CodeCarbon only on a distinct new maintainer-scoped request, confirmed gap without overlapping ownership, or a meaningful disposition of an overlapping PR that creates a specific unmet need. This is a bounded public-source nonduplication decision, not a global absence of infrastructure needs, a verified correction, a private Scout completion, or any G2 credit. Public exclusion can be recorded for 24 hours; no private completion mutation. AI-assisted research.
