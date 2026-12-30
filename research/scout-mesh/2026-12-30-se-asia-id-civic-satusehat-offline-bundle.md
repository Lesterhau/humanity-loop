# Scout Mesh — Indonesia SATUSEHAT: offline interoperability example

**Cell:** `se-asia-id-civic`  
**Public-source review completed:** 2026-12-30T13:13:00Z  
**Decision:** `verified_candidate` — tested fictional fixture and source finding, not delivered, implemented upstream, accepted or adopted.

The [owner's open issue #5](https://github.com/awsas-commit/satusehat-validator/issues/5) explicitly requests a fictional Patient/Encounter/Condition transaction Bundle with UUID references and bilingual README link. The tool is an unofficial, dependency-free MIT-licensed offline checker; no adoption metrics established. The pinned [upstream revision](https://github.com/awsas-commit/satusehat-validator/tree/21ed41c796476a4c293898651569ac2b5fc27281) does not contain the requested fixture. No same-request assignee or comment. Open [#6](https://github.com/awsas-commit/satusehat-validator/pull/6) changes README/CLI/tests and [#7](https://github.com/awsas-commit/satusehat-validator/pull/7) updates README language parity; avoid competing README edits. Neither adds this fixture. Exact-name canonical repo search and three handoff documents yielded no matching implementation (handoff counts 0/0/0). Existing external collaboration remains Viridis; no second outreach or issue activation. This review is software-format training only.

## Delivered to Humanity Loop's internal review queue

[Fictional offline JSON fixture](./fixtures/2026-12-30-satusehat-bundle-rawat-jalan-synthetic.json), SHA-256 `fe40c9d19bd921a1642c0a49ac59bd03e75e73e58816d7356ffe9b20769477df` (Git blob `ec64587953578859438dd2405157ed59cf136139`). All names fictitious. NIK is deliberately all zeros (passes only the format check, not an actual identity). Organization and Location use conspicuous OFFLINE-ONLY placeholders for pre-existing reference targets; no real identifiers, clinical records, credentials or actual diagnoses. The Bundle is clearly tagged as fictional. Never transmit it to a health platform. No advice on clinical documentation or treatment; code J06.9 is copied as a syntactic demonstration from the project's existing example, not an assessment of a human.

Pinned repo files were fetched via GitHub and individually verified by Git-blob hash before executing the local CLI. Node v24.24.0, no installs/provider calls; npm test passed 16/16 after the exact existing example fixtures were included, and again after preparing this fixture. Command: `node bin/cli.js --json examples/bundle-rawat-jalan.json` (local equivalent of the issue's package CLI, no npx network dependency). 

| Local case | Observed output |
|---|---|
| Fictional Patient/Encounter/Condition, linked UUIDs | exit 0, issues empty |
| Change Condition.encounter to missing UUID | exit 1, unresolved-reference |
| Replace synthetic 16-digit NIK by three zeros | exit 1, invalid-nik |
| Change Condition.encounter to existing Patient UUID | exit 0, issues empty, **unexpected** |

The final negative case demonstrates a source-level limitation: [src/index.js](https://github.com/awsas-commit/satusehat-validator/blob/21ed41c796476a4c293898651569ac2b5fc27281/src/index.js) blob `3cd6221fade692a544f1459ae9e768f885add5da` resolves Bundle UUID existence through the set of full URLs; checkReferenceTargets checks Resource/id prefixes, not the resourceType of an existing UUID target. No live server contact, misuse or claim of real integration failure. This is a material false-green risk for software developers relying on the checker, even though it accurately labels itself as a partial, unofficial validator. Potential separate minimal test: wrong existing UUID target should produce the same warning classification as wrong Resource/id target where the existing rule applies. No competing code change; ask maintainer to confirm this scope when collaboration opens.

## Next action if the lane opens

Re-read #5 and #6/#7 disposition; adapt fixture only if still wanted and add bilingual local-only README links after current PRs settle. Suggested wording: "Contoh Bundle transaksi rawat jalan fiktif, hanya untuk checker offline; jangan kirim ke SATUSEHAT." / "Fictional outpatient transaction Bundle for offline checking only; never submit to SATUSEHAT." Present exact clean CLI output and separate observed wrong-UUID finding without suggesting a live patient submission. The owner-requested README change is not done; acceptance remains pending. No private Scout clock, Worker completion, delivery, adoption, spending, deployment or G2 credit.
