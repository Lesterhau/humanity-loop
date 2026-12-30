# Skill to Income Academy #6 — source patch and generation acceptance

UTC 2026-12-30T14:43:01Z. [Prior canonical candidate](2026-12-30-south-asia-en-education-skill-to-income-safe-automations.md); [actual upstream request](https://github.com/vamsipujitha-lab/skill-to-income/issues/6). This supplements the earlier partial checker, without resetting the Scout public due clock.

**Pinned baseline:** `5eb79e7576aa362b4623069de7da37856cea93b5`; upstream issue still open, 0 comments/assignees, 0 open PRs, main remains the pin. Actual isolated git checkout, Node 24.24.0. Baseline and candidate each ran successfully:

```sh
node tools/bundle.js
node tools/pages.js
node tools/check.js
```

Both returned exit 0, "No issues found"; 61 pages plus a sitemap regenerated (62 files), 2,130 topics across 41 courses and 18 programs. The candidate changed exactly three paths, 12 insertions and 6 deletions, with `git diff --check` clean:

| Path | Git blob |
| --- | --- |
| js/data/questions.js | cb7212452e4543c9250640f24d759a96c42eea6f |
| js/site.js | 1383192292bf08ae447f73d3f4ae7abe098af37a |
| index.html | ec7039b4cb826e408a0b8c6dc0e6e8e37551e874 |

Bundle cache version `fa64a29292` → `af28b3b5eb`. Index footer date changed normally Dec 29→30; generated static course/program pages otherwise unchanged. Full local 7,498-byte generated patch SHA-256 `852f5a2f7828033337e7d1c782dfe6ed4e59c3da053d2dfa78fb4d38916e2521`, deterministic on second same-UTC-date generation; future date may change footer. The [source-only patch](2026-12-30-skill-to-income-safe-automations.patch) is the reproducible canonical deliverable (SHA-256 `2a00b68602421574ba83c27614b82cc2b68f3ae906225984751d6a996e893fd2`); apply to pinned clean source then rerun the three commands above to generate the required derived paths. No generated bundle copy stored here.

Browser visual verification was unavailable because the Chromium wrapper could not find its executable and no supported cached browser binary was available. Do not count this as a successful page check; actual changed-page display review and fresh nonduplication check remain required before external submission. Existing course content CC BY 4.0, source and attribution in the earlier note; website code MIT. No upstream write, contact, student data, spending, verified adoption or G2 credit; existing Viridis collaboration slot remains occupied. Stage BUILT/TESTED (actual generation and checker); independent browser review and upstream acceptance outstanding.
