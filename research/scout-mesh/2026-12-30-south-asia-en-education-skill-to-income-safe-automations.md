# Scout Mesh — South Asia English education: Skill to Income safe automations exercises

**Cell:** `south-asia-en-education`
**Public-source review completed:** 2026-12-30T14:15:12Z
**Decision:** `verified_candidate` — maintainer-requested, source-bound draft of original practice questions; not an upstream contribution or verified adoption.

## Why this request is actionable

[Skill to Income Academy issue #6](https://github.com/vamsipujitha-lab/skill-to-income/issues/6) explicitly requests three new questions in one course topic with fewer than three, no answers. At the review, the issue was open with zero assignees/comments, and the upstream open PR list was empty. The project offers free English and Hindi learning roadmaps to engineering students; it is a small project (three GitHub stars at review), not a proven large deployment. Source pin: [`5eb79e7576aa362b4623069de7da37856cea93b5`](https://github.com/vamsipujitha-lab/skill-to-income/tree/5eb79e7576aa362b4623069de7da37856cea93b5). The pinned [task list](https://github.com/vamsipujitha-lab/skill-to-income/blob/5eb79e7576aa362b4623069de7da37856cea93b5/GOOD-FIRST-ISSUES.md) section 3 lists AI Tools Hub / Safe automations with two questions. Existing material asks about approvals and customer-data safety; the addendum develops failure evidence and safe handling of conflicting or uncertain outcomes, relevant to ordinary software and public-interest workflows.

## Proposed original contribution (questions only)

File `js/data/questions.js`, course `tools`, `topics["Safe automations"]`. Append these three strings to the existing two; add the required comma after the existing last entry.

```js
      "A scheduled workflow says it completed, but none of the required public sources were checked. What run evidence would you require before reporting success?",
      "An AI finds conflicting deadline dates on two public-service pages. How would you design the automation to preserve both sources and ask for review before sending a correction?",
      "A report submission times out without a receipt. How would your workflow record the uncertain outcome and avoid sending a duplicate?"
```

These are newly authored practice scenarios, not claims of actual employer interview questions or real incidents.

## Verified scope and remaining work

- Exact upstream Git blobs: question bank `5a7b4ae69a89a2dedb6b1181db797a7f197793d9`, task list `12b6e722acf9c9938cfe9192bce8e7bf8c4a8c6b`, contribution guide `3d81fa126eb7db90038a41bf20759bda49ca8465`, checker `b26c76b614de24613532ec2127228aa5b9a1d417`. Nontruncated tree pinned; syllabus topic explicitly includes approvals, logs and protecting passwords.
- Actual Node 24.24.0 execution of the exact upstream question-validation block (lines 142–164), with pinned AI Tools Hub syllabus and full course data (31 topics): baseline and candidate both returned exit 0 with no issues. Complete prior question bank parsed (34 courses, 4,255 questions); target grew from 2 to 5, no exact normalized duplicate in the bank, all other data equal, reverse replacement restored original source bytes.
- The full project checker was **not** run. Generated bundle and pages must match the source; existing contribution guide requires running `node tools/pages.js`, and checker verifies `js/site.js`. Before delivery, in a permitted checkout regenerate via `node tools/bundle.js` and `node tools/pages.js`, run `node tools/check.js`, inspect the affected page in a browser, and check for a new maintainer claim or overlapping PR. No generated files, deployment, upstream fork or outreach now.
- Attribution for existing source: Skill to Income Academy by Vamsi Pujitha, CC BY 4.0, [source and content license](https://github.com/vamsipujitha-lab/skill-to-income/blob/5eb79e7576aa362b4623069de7da37856cea93b5/LICENSE-CONTENT); proposed change adds three questions. Website code is separately MIT. No third-party linked content copied. Maintain project contribution and credit requirements.

Exclude overlapping work: AI4Bharat IndicTrans2 #127 already has a volunteer offering Windows installation documentation and a Dec 29 positive response; Ekagra #9 already has translation PR #23; do not duplicate. In the existing Viridis collaboration slot, hold this separate candidate until an authorized opening for external work and fresh overlap check. No new case, communication, student data, spend, adoption, WIN or G2 credit. This receipt proves a source-bound review and partial checker execution; it does not constitute the maintainer's acceptance.
