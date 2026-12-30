# Viridis native status — maintainer review remediation

2026-12-28 UTC. [Maintainer's Dec27 review](https://github.com/jdhart81/hdfm-framework/issues/49#issuecomment-8131126906) confirms line-by-line inspection and functional fit, not execution, merge or adoption. Revised candidate addresses the three reviewed issues: lowercase/uppercase explicit booleans only, USDA state-search checklist preparation and source-quality caveat, and CLI entrypoint comparison using resolved real paths. The two original regressions were reproduced with fictional data (uppercase rejected, symlink invocation exited zero without output). Both now pass; all 9 focused tests and full 42/42 web tests passed, npm run build passed. Node 24.24.0, lockfile npm ci installed 206 packages; first offline attempt could not retrieve all cached tarballs, ordinary exact-lock install then passed. No dependencies added, no actual planting records, no ecological outcome claim. Node 22 not independently run.

Patch [reviewed three-file revision](./2026-12-28-viridis-native-status-reviewed.patch), SHA256 753b32a4a6fb3e3b8e18415e8ac634d8809dd023cb6141fc03a78cf8a18a86c5. Pinned latest upstream d25d58be95741653835a900804d64692de42d12b has identical web and packages trees to original tested bcbac212ed522f67a93a3fb1fdee9f509cb29ab5, so exact prior checkout source plus revised patch valid; reverse apply check passed. Only web/README.md, scripts/native-status.mjs, tests/native-status.test.mjs (205 insertions). No publication upstream, signed-off commit, fork, PR, production deployment, or risk escalation. Original patch preserved.

Next: Ryan reviews revised patch and personally certifies his DCO sign-off matching commit email, as required by [CONTRIBUTING](https://github.com/jdhart81/hdfm-framework/blob/d25d58be95741653835a900804d64692de42d12b/CONTRIBUTING.md). No agent may add his sign-off. After a genuinely owner-signed commit exists, create/verify the PR with AI assistance disclosed under existing scoped authority; upstream CI and maintainer merge/adoption remain unverified. Real planting list optional and not provided. Maintain existing collaboration ownership and no G2 credit before external adoption and independent outcome.

## 2026-12-28 UTC — optional public-source example requested by maintainer

The [Houston Arboretum project team's public ASLA 2026 award planting palette](https://cdn-v2.asla.org/awards-events-main-landing/honors-awards/pro-student-awards/2026-professional-awards/houston-arboretum-nature-center) names American sycamore and bur oak. The [City of Houston Park Tree List, page 1](https://www.houstontx.gov/parks/pdfs/NaturalResources_COHTree_ParkTreeList.pdf#page=1) identifies them as `Platanus occidentalis` and `Quercus macrocarpa`; the [city department's natural resources page](https://www.houstontx.gov/parks/naturalresources) describes its park/street lists as native-only. This is a two-row extract of public sources prepared December 28, not a personal planting inventory or proof of installation; PDF publication date is unestablished. Neither organization is a Humanity Loop partner. Retain fictional committed test fixtures.

Example `planting.txt`:
```
Platanus occidentalis
Quercus macrocarpa
```

Example `checklist.csv`:
```csv
name,native
Platanus occidentalis,TRUE
Quercus macrocarpa,true
```

Actual execution on Node 24.24.0, exact reviewed patch hash above; scratch upstream web/packages trees identical to pinned d25d58b and reverse-apply check passed. From `web/`, using a new private temporary directory `$d` with the example files:

```sh
node scripts/native-status.mjs "$d/planting.txt" "$d/checklist.csv" "$d/positive.json" 'Houston Parks Park Tree List, two-row public-source extract prepared 2026-12-28 (publication date not established)' 2026-12-28
```

Exit 0; both rows `native:true`, exact source label and extract date retained. Output SHA256 `fd2dd40df9b656982b762534c6624e72e90165f8c5b8f94d9f26f763b5c19fe0`. Repeat with a third intentionally unmatched scientific name `Abies fraseri` and new output path `negative.json`: exit 1, diagnostic `Unmatched scientific names: - Abies fraseri`, no output file. This verifies CLI behavior for this example, not geographic suitability, field truth, ecological outcomes, independent adoption or maintainer execution. No upstream post, PR, source change or DCO certification made. Owner's personal sign-off remains required before submission.
