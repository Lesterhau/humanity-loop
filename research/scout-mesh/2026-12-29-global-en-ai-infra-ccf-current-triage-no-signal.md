# Scout Mesh — Cloud Carbon Footprint estimation issues: bounded no-signal

**Cell:** `global-en-ai-infra`  
**Public-source review completed:** 2026-12-29T10:14:31Z  
**Decision:** `no_signal`  
**Owner:** Operations Director, public review only; not private scheduler or Worker completion.

## Specific findings

Reviewed Apache-2.0 [Cloud Carbon Footprint](https://github.com/cloud-carbon-footprint/cloud-carbon-footprint) at trunk [f584c549](https://github.com/cloud-carbon-footprint/cloud-carbon-footprint/commit/f584c549ee358d5980d36513267d007ecd3ee716), dated April 23, 2026, after the previous CodeCarbon exclusion expired. Three shared handoff documents were checked for overlap; none named these candidates. An independent source readback confirmed both open, unassigned reports had zero comments. No matching open PR surfaced in the scoped review; explicit reporter work is sufficient overlap to hold.

- [#1397](https://github.com/cloud-carbon-footprint/cloud-carbon-footprint/issues/1397), opened December 28 19:09:21Z: a plausible material GCP multi-region emissions-factor inflation issue. The [pinned implementation](https://github.com/cloud-carbon-footprint/cloud-carbon-footprint/blob/f584c549ee358d5980d36513267d007ecd3ee716/packages/gcp/src/domain/GcpFootprintEstimationConstants.ts) (blob `3df25321c2ea018ec107bee05ec38b120fcdd4d2`) establishes the sum factors of US 0.00381, EU 0.002058 and Asia 0.003123 tCO2e/kWh and replication factor 2. [Google's documentation](https://docs.cloud.google.com/storage/docs/availability-durability) describes redundancy across at least two geographic locations, not assured storage across every region. Exact corrective averaging/distribution assumptions remain unverified. The reporter already prepared a patch and two changed test expectations and asks whether maintainers will take it. Do not build a competing patch.
- [#1395](https://github.com/cloud-carbon-footprint/cloud-carbon-footprint/issues/1395), updated September 3: a contributor identified ambiguity allocating excess memory on multi-chip instances. [Pinned implementation](https://github.com/cloud-carbon-footprint/cloud-carbon-footprint/blob/f584c549ee358d5980d36513267d007ecd3ee716/packages/core/src/memory/helpers.ts) (blob `5ca0e297a42e2aedc4439764f08c010f05a38575`) confirms reported per-chip arithmetic; example (768/2 − 130.8)/(768/32) × 24 = 253.2 GB-hours vs 506.4 under platform-excess interpretation. Intended methodology remains unresolved. The auditor explicitly offered documentation clarification or tested fix once maintainers decide; no second proposal.

## Disposition

Both issues are potentially material accounting discrepancies, but neither is a distinct unoccupied implementation opportunity on current evidence. Park until a materially distinct maintainer request or meaningful disposition establishes a concrete unmet dependency. Do not repeat the old CodeCarbon review or claim that this scoped result is a global absence of work. Existing Viridis collaboration remains active. No implementation, contact, activation, spending, external outcome, private Scout completion or G2 credit. Public review exclusion is 24 hours. AI-assisted research.
