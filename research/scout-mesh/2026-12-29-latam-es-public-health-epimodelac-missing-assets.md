# Scout Mesh — Latin America public health: missing workshop interface assets

**Cell:** `latam-es-public-health` (Spanish)
**Completed:** 2026-12-29T15:46:09Z
**Decision:** `verified_candidate` — existing public accessibility/functionality bug; precise deployment diagnosis and acceptance handoff, not a new active collaboration or clinical fix.

The existing [epimodelac issue #63](https://github.com/epiverse-trace/epimodelac/issues/63) reports noninteractive callout boxes in the Spanish outbreak-modeling workshop. This is a training-site functionality barrier, not evidence of incorrect epidemiological results. The project’s [main 2e3de883](https://github.com/epiverse-trace/epimodelac/commit/2e3de883f63be7ba802aadd3599cc7de4ce7678a) uses the Carpentries-derived Epiverse Varnish and Sandpaper forks; [license](https://github.com/epiverse-trace/epimodelac/blob/2e3de883f63be7ba802aadd3599cc7de4ce7678a/LICENSE.md) distinguishes CC BY 4.0 instructional material and MIT software. No tutorial text or upstream code is reproduced here.

## Verified diagnosis for the existing maintainer issue

- Pinned [Spanish generated site tree 4746b720](https://github.com/epiverse-trace/epimodelac/tree/4746b72082e654cdbcf6a35b336033b51003d39c) (recursive listing, not truncated): `Serofoi-tutorial.html` references relative `assets/scripts.js` and `assets/themetoggle.js`, but neither file is in that tree. The stylesheet exists. The three relevant markup controls (two hints and one solution) each have an exact unique collapse target; this is not a missing target-id diagnosis.
- Direct public HTTPS GET at this review: [scripts.js](https://epiverse-trace.github.io/epimodelac/assets/scripts.js) and [themetoggle.js](https://epiverse-trace.github.io/epimodelac/assets/themetoggle.js) each returned HTTP 404, text/html. No authentication, patient data, or page mutation.
- Reporter’s [comparison lesson](https://epiverse-trace.github.io/tutorials-late/model-choices.html) generated tree [07ad8363](https://github.com/epiverse-trace/tutorials-late/tree/07ad83637aedad6addae2d5b4cd4137fae41d954) contains both files; direct public GETs returned 200/application/javascript, sizes 3,559,343 and 2,430 bytes respectively. Its scripts bundle contains Bootstrap collapse behavior. The absent Spanish bundle is a concrete likely cause of the reported interaction failure; interactive browser clicking and root build-process failure remain unverified. Do not copy a different site’s bundle or edit generated HTML by hand.

## Integration-ready acceptance for existing repair

The open infrastructure [PR #58](https://github.com/epiverse-trace/epimodelac/pull/58) (head 983ef6c2aa6e77c5bcc3e774d640cfc8ef6b9d42) updates Sandpaper workflow 0.16.12 to 1.0.1. It touches the build/deploy workflows. Existing #61 updates package lock; #55 changes install instructions including the tutorial; #51 is translation; #16 is a distinct assigned widget-rendering issue. Respect those owners. Rather than open a competing patch, give #63/#58 maintainer a minimal gate to run against the staged *generated site root*, before publication:

```sh
for asset in assets/scripts.js assets/themetoggle.js; do
  test -s "$asset" || { printf 'Missing generated asset: %s\n' "$asset" >&2; exit 1; }
done
```

The two named files are necessary for the current generated HTML, not a general proof of site functionality. If a later template changes asset names, match the actual local script references instead of blindly enforcing obsolete paths. Inspect the generated build artifact before moving refs; rebuild with that site's reviewed locked dependency/template combination and include all emitted assets. After authorized publication, confirm both script URLs return JavaScript rather than HTML/error, the two hint buttons and solution button open/close via mouse and keyboard, aria-expanded changes, and no missing script errors. No claim #58 alone restores assets; don't manually cherry-pick comparison-site assets.

The prior [sivirep #244 candidate](https://github.com/epiverse-trace/sivirep/issues/244) remains unchanged at 3c2051f000dd06f274d667d1d301ac74fc9e02d4, same 10 open entries/two unrelated PRs and original reporter workaround. Preserve its earlier review; no new source work or duplicate reply. Other organization search results were out of scope, already assigned, or lacked concrete new public-health opportunity. Three current handoff files plus continuation contain no epimodelac match. The new receipt is distinct diagnostic evidence on a reported defect, not a third active case. Current Viridis collaboration and other parked candidates retain priority. Revisit this only as a complementary maintainer handoff upon a free collaboration slot and fresh overlap check; respect contribution agreement, genuine signer requirements, and owner boundaries. No upstream contact, build/deploy, clinical interpretation, spend, private Scout completion, adoption, or G2 credit.
