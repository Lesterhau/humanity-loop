import LiveCaseUpdates from "./live-case-updates";
import LiveLedgerFeed from "./live-ledger-feed";
import type { Metadata } from "next";
import styles from "../page.module.css";
const repo = "https://github.com/Lesterhau/humanity-loop";
export const metadata: Metadata = {title:"Our Work | Humanity Loop",description:"A transparent look at verified corrections, public-sector responses and unresolved public-guidance issues documented by Humanity Loop."};
export default function Work() {
  return <div className={styles.page}>
    <header className={styles.shell}><nav className={styles.nav} aria-label="Main navigation"><a className={styles.brand} href="/"><span className={styles.brandMark}>↗</span> Humanity Loop</a><div className={styles.navLinks}><a href="/passport">Impact Passport</a><a className={styles.navJoin} href="/start">Get involved</a></div></nav></header>
    <main>
      <section className={styles.soft}><div className={styles.shell + " " + styles.section}>
        <p className={styles.eyebrow}>Public evidence</p>
        <h1 className={styles.subpageTitle}>Cases we’ve reported and checked</h1>
        <p className={styles.lede}>We show what we reported and what changed. The case notes say when an agency credited our report.</p>
        <LiveLedgerFeed />
        <p className={styles.heroNote}>On December 9, 2026, we verified that San Diego County had corrected a CalFresh income figure. <a className={styles.textLink} href={repo + "/issues/50"}>Read the separate case record</a>. It is not yet in the win ledger, and we don’t know whether our report prompted the change.</p>
      </div></section>
      <section className={styles.shell + " " + styles.section}>
        <p className={styles.eyebrow}>Independently verified changes · S.T.A.R. case files</p>
        <h2>Public corrections we verified</h2>
        <p className={styles.intro}>The agency gets credit for making a correction. Our case notes link to the evidence for both the report and the change.</p>
        <div className={styles.two}>
          <article className={styles.panel}>
            <span className={styles.badge}>WIN-001 · VERIFIED</span><h3>Texas Medicaid Buy-In guidance</h3>
            <p><strong>Situation:</strong> An impossible income range appeared in a Texas Medicaid Buy-In premium chart.</p>
            <p><strong>Task:</strong> Identify the correct published range and alert the responsible handbook unit.</p>
            <p><strong>Action:</strong> Humanity Loop reported the documented contradiction September 25.</p>
            <p><strong>Result:</strong> Texas HHS corrected the public chart by September 30. Agency action and updated text were independently observed.</p>
            <p><strong>Reach:</strong> Relevant to people consulting that chart; verified individual readership and benefit not measured.</p>
            <a href={repo + "/blob/main/WIN-LEDGER.md"}>Official source and evidence ledger →</a>
          </article>
          <article className={styles.panel}>
            <span className={styles.badge}>WIN-002 · VERIFIED</span><h3>VA Spanish-index rate links</h3>
            <p><strong>Situation:</strong> Four links on a Spanish-language VA rate index led to outdated or unrelated benefit tables.</p>
            <p><strong>Task:</strong> Document the affected paths and current official rate destinations.</p>
            <p><strong>Action:</strong> We reported the link discrepancies September 25 and provided an evidence update October 20.</p>
            <p><strong>Result:</strong> On October 27, all <strong>four affected links</strong> were independently verified pointing to current 2026 VA rate tables. The VA made the changes; our exclusive causal role is unknown.</p>
            <p><strong>Reach:</strong> The four corrected links still lead to English-language pages. We don’t know how many readers used them.</p>
            <a href={repo + "/blob/main/runtime/case-steward/ot002-2026-10-27-va-spanish-rates-corrected.md"}>Before / report / after receipts →</a>
          </article>
          <article className={styles.panel}>
            <span className={styles.badge}>WIN-003 · VERIFIED</span><h3>Medicare prescription-plan helper</h3>
            <p><strong>Situation:</strong> A Medicare.gov helper showed outdated Extra Help income figures.</p>
            <p><strong>Task:</strong> Identify the 2026 thresholds and reach the responsible CMS team.</p>
            <p><strong>Action:</strong> We reported the discrepancy with official comparison sources September 19.</p>
            <p><strong>Result:</strong> CMS confirmed a September 30 update and explicitly acknowledged our reporting. On November 1, 2026, the helper displayed <strong>$23,940</strong> for an individual and <strong>$32,460</strong> for a married couple.</p>
            <p><strong>Reach:</strong> CMS confirmed the correction. We don’t know how many people used the helper.</p>
            <a href="https://www.medicare.gov/prescription-payment-plan/will-this-help-me" target="_blank" rel="noopener noreferrer">Check Medicare's current helper →</a>
          </article>
          <article className={styles.panel}>
            <span className={styles.badge}>WIN-004 · PARTIAL CORRECTION</span><h3>IRS translated tax credit guidance</h3>
            <p>The IRS updated outdated 2025 Earned Income Tax Credit amounts on six translated pages. We checked all six; they count as one correction.</p>
            <p>The IRS did not say whether our report led to the change.</p>
            <a href={repo + "/blob/main/WIN-LEDGER.md#win-004--irs-corrected-tax-year-2025-eitc-amounts-in-six-translated-public-guidance-pages"}>Read the IRS case record →</a>
          </article>
          <article className={styles.panel}>
            <span className={styles.badge}>WIN-005 · VERIFIED</span><h3>IRS deadlines for past tax credits</h3>
            <p>An IRS page listed the past years for which people can still claim the Earned Income Tax Credit. It included a year whose deadline had passed and left out 2025. We reported it September 18, and the list was correct when we checked on December 23, 2026.</p>
            <p>The IRS did not say whether our report led to the change. It may have been a routine yearly update.</p>
            <a href="https://www.irs.gov/credits-deductions/individuals/earned-income-tax-credit/how-to-claim-the-earned-income-tax-credit-eitc" target="_blank" rel="noopener noreferrer">See the current IRS list →</a>
          </article>
        </div>
        <p className={styles.heroNote}>The case notes link to the before-and-after evidence. We don’t add a report to the win ledger just because an agency replies.</p>
      </section>
      <section className={styles.soft}><div className={styles.shell + " " + styles.section}>
        <p className={styles.eyebrow}>Open cases</p><h2>Reports still awaiting a verified fix</h2>
        <div className={styles.two}>
          <article className={styles.panel}><span className={styles.number}>ACKNOWLEDGED · OPEN</span><h3>Texas WIC fair-hearing wording</h3><p>An HHSC Appeals Division deputy director agreed the handout&apos;s lawyer-assignment language was misleading and contacted publications staff. The public PDF was still unresolved at the last documented check.</p></article>
          <article className={styles.panel}><span className={styles.number}>SOURCE ACCESS · UNVERIFIED</span><h3>Texas WIC Spanish limits</h3><p>Current application pages show correct 2026–27 figures. An older page appeared in search results with outdated figures, but direct access returned HTTP 403. That does not establish what an ordinary visitor sees.</p></article>
        </div>
        <LiveCaseUpdates />
        <a className={styles.cardAction} href={repo + "/blob/main/OUTCOME-TRACKER.md"}>See the full case and evidence register →</a>
        <p className={styles.heroNote}>This detailed evidence record is stored in GitHub for auditability; you do not need GitHub to volunteer. <a className={styles.textLink} href="/start">Start with an email or small task instead.</a></p>
      </div></section>
      <section className={styles.shell + " " + styles.section}>
        <p className={styles.eyebrow}>Impact measurement</p><h2>How many people did this actually help?</h2>
        <p className={styles.intro}>A corrected page tells us what the agency changed. To know whether it helped anyone, we need evidence that people used the updated information or got a better result. We keep that evidence separate in each case record.</p>
        <div className={styles.grid}>
          <article className={styles.card}><span className={styles.number}>POTENTIAL AUDIENCE</span><h3>Who could benefit?</h3><p>Dated population estimates with explicit denominator, geographic and program relevance, uncertainty and source links. Never labeled as people helped.</p></article>
          <article className={styles.card}><span className={styles.number}>OBSERVED EXPOSURE</span><h3>Who actually encountered it?</h3><p>Page views, publication downloads or confirmed tool usage when responsible institutions can provide valid figures. No assumption all visitors changed behavior.</p></article>
          <article className={styles.card}><span className={styles.number}>VERIFIED BENEFIT</span><h3>What changed for someone?</h3><p>Evidence of improved comprehension, access or outcomes, with permissions and privacy protected. If unavailable, the count is not yet measured.</p></article>
        </div>
        <p className={styles.heroNote}>We have no reliable total for the number of people helped. The Medicare and VA program populations describe different groups and tell us nothing about who used the specific pages.</p>
        <a className={styles.cardAction} href={repo + "/blob/main/IMPACT-MEASUREMENT.md"}>Measurement rules and limitations →</a>
      </section>
      <section className={styles.shell + " " + styles.section}><h2>What the evidence can support</h2><p className={styles.intro}>A report coming before a change establishes the order of events. To credit our report, we look for direct evidence such as an agency’s reply. We record actual human service hours separately from any AI work.</p><a className={styles.button} href="/start">Help with the next useful check →</a></section>
    </main>
    <footer className={styles.footer}><div className={styles.shell + " " + styles.footerInner}><p>Humanity Loop · Public case records.</p><p><a href="/">Home</a> · <a href="/passport">Impact Passport</a> · <a href="/about">About us</a></p></div></footer>
  </div>;
}
