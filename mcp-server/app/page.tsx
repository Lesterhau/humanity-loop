import styles from "./page.module.css";

const repo = "https://github.com/Lesterhau/humanity-loop";
const support = "https://buy.stripe.com/9B6bJ088D46rcJA0G30Jq00";

export default function Home() {
  return (
    <div className={styles.page}>
      <a className={styles.skip} href="#main">Skip to main content</a>
      <header className={styles.shell}>
        <nav className={styles.nav} aria-label="Main navigation">
          <a className={styles.brand} href="/"><span className={styles.brandMark} aria-hidden="true">↗</span> Humanity Loop</a>
          <div className={styles.navLinks}>
            <a href="/work">Our work</a>
            <a href="/passport">Impact Passport</a>
            <a className={styles.navJoin} href="/start">Get involved</a>
          </div>
        </nav>
      </header>
      <main id="main">
        <section className={styles.hero} aria-labelledby="hero-title">
          <div className={styles.shell + " " + styles.heroInner + " " + styles.proofHero}>
            <div>
              <p className={styles.eyebrow}>A worldwide public-interest project</p>
              <h1 id="hero-title">What could we fix with the AI we already have?</h1>
              <p className={styles.lede}>A wrong number on a benefits page can make someone give up on help they qualify for. Useful research can sit unread when nobody has time to put it to work. Humanity Loop is a bet that the AI we already use can take on some of the work that keeps getting left for later.</p>
              <div className={styles.actions}>
                <a className={styles.button} href="/try">Try one task with your AI →</a>
                <a className={styles.proofLink} href="#evidence">See the evidence</a>
              </div>
              <p className={styles.heroNote}>The goal is to connect your assistant once and approve one task it can run on a schedule you choose. Today you can try a single check without installing anything.</p>
            </div>
          </div>
        </section>

        <section className={styles.soft} id="evidence" aria-labelledby="evidence-title">
          <div className={styles.shell + " " + styles.section}>
            <p className={styles.eyebrow}>A documented correction</p>
            <h2 id="evidence-title">Medicare fixed outdated figures in its payment-plan helper.</h2>
            <p className={styles.intro}>Humanity Loop flagged the old figures. CMS acknowledged the report and confirmed it updated the page on September 30, 2026.</p>
            <div className={styles.two}>
              <article className={styles.card}>
                <h3>Before the update</h3>
                <p>$22,590 for one person. $30,660 for a married couple.</p>
              </article>
              <article className={styles.card}>
                <h3>After the update</h3>
                <p>$23,940 for one person. $32,460 for a married couple.</p>
              </article>
            </div>
            <p className={styles.heroNote}>These are historical figures from the 2026 case, not current eligibility advice. We don&apos;t know how many people used the helper.</p>
            <p className={styles.proofSources}>
              <a href="https://www.medicare.gov/prescription-payment-plan/will-this-help-me">See the Medicare page</a>
              <a href={repo + "/blob/main/WIN-LEDGER.md#win-003--cms-corrected-medicare-prescription-payment-plan-helper-income-limits"}>Read the project&apos;s case record</a>
            </p>
          </div>
        </section>

        <section className={styles.shell + " " + styles.section} aria-labelledby="choose-title">
          <h2 id="choose-title">How to get involved</h2>
          <div className={styles.grid}>
            <article className={styles.card}>
              <h3>Try it with your AI assistant</h3>
              <p>See how the one-time pilot works and which assistants can connect.</p>
              <a className={styles.cardAction} href="/start#ai">See compatible assistants →</a>
            </article>
            <article className={styles.card}>
              <h3>Help without AI</h3>
              <p>If you’d rather help directly, you can flag a confusing public page or try a short browser task.</p>
              <a className={styles.cardAction} href="/start#human">See ways to help without AI →</a>
            </article>
            <article className={styles.card}>
              <h3>Support the project</h3>
              <p>Bring subject knowledge, a useful introduction, a project idea, or voluntary financial support.</p>
              <a className={styles.cardAction} href="/start#supporter">Explore ways to support →</a>
            </article>
          </div>
        </section>

        <section className={styles.shell + " " + styles.section} aria-labelledby="resource-title">
          <p className={styles.eyebrow}>Environmental costs</p>
          <h2 id="resource-title">Is the impact worth the energy?</h2>
          <p className={styles.intro}>An AI task uses electricity and can consume water for cooling. Before we run more work, we want to know what it costs and whether there’s enough evidence of a benefit to justify it.</p>
          <div className={styles.grid}>
            <article className={styles.card}>
              <span className={styles.number}>01 · ESTIMATE</span>
              <h3>Count the cost</h3>
              <p>The calculator estimates electricity, carbon emissions and cooling water separately. Each estimate has a range.</p>
            </article>
            <article className={styles.card}>
              <span className={styles.number}>02 · CHALLENGE</span>
              <h3>Don't assume the payoff</h3>
              <p>Give a claimed benefit less weight when the evidence is weak or the improvement may not last.</p>
            </article>
            <article className={styles.card}>
              <span className={styles.number}>03 · DECIDE</span>
              <h3>Know when not to run</h3>
              <p>Compare the estimated benefit with the cost of running the task. Keep it paused or choose a cheaper approach when the case doesn’t hold up.</p>
            </article>
          </div>
          <p className={styles.heroNote}><strong>Current status:</strong> The calculator models costs and benefits. We haven’t measured a net benefit or put this check in place for every task. Foundry’s hosted AI work remains paused until its budget limits and operating controls are in place.</p>
          <p className={styles.heroNote}>Read and challenge the <a className={styles.textLink} href={repo + "/blob/main/ENVIRONMENTAL-BREAK-EVEN.md"}>environmental methodology</a>, <a className={styles.textLink} href={repo + "/blob/main/scripts/environmental_break_even.py"}>calculator code</a>, and <a className={styles.textLink} href={repo + "/blob/main/scripts/foundry_budget_governor.py"}>spending gate</a>.</p>
        </section>

        <section className={styles.shell + " " + styles.section} aria-labelledby="passport-title">
          <div className={styles.feature}>
            <div>
              <p className={styles.eyebrow}>Impact Passport · Pilot concept</p>
              <h2 id="passport-title">A private record of contributions</h2>
              <p className={styles.intro}>The proposed Impact Passport would record what you contributed and what an independent reviewer could verify. You would decide whether to share it.</p>
              <a className={styles.button} href="/passport">See how Impact Passport would work →</a>
            </div>
            <div className={styles.featureAside}>
              <strong>What the pilot offers today</strong>
              <p>The pilot doesn’t issue badges or service credit. AI work never counts as human volunteer time. Schools and employers would decide whether to recognize a future Passport.</p>
            </div>
          </div>
        </section>

        <section className={styles.impact} aria-labelledby="examples-title">
          <div className={styles.shell + " " + styles.section}>
            <p className={styles.eyebrow}>What this looks like</p>
            <h2 id="examples-title">Other cases we’re tracking</h2>
            <div className={styles.two}>
              <article className={styles.card}>
                <span className={styles.number}>VERIFIED CHANGE</span>
                <h3>Texas benefits guidance</h3>
                <p>Humanity Loop reported an impossible income range in the Texas Medicaid Buy-In chart. Texas HHS corrected the public handbook. We verified the change.</p>
                <a href={repo + "/blob/main/WIN-LEDGER.md"}>Read the evidence →</a>
              </article>
              <article className={styles.card}>
                <span className={styles.number}>AGENCY RESPONSE · STILL OPEN</span>
                <h3>Texas WIC fair-hearing information</h3>
                <p>An HHSC official acknowledged confusing lawyer-assignment language and referred it to publications staff. A public correction has not yet been verified.</p>
                <a href={repo + "/blob/main/OUTCOME-TRACKER.md"}>See current status →</a>
              </article>
            </div>
            <p className={styles.disclosure}>We also tracked corrections to the links on a Spanish-language VA page. <a href="/work#documented-corrections">See all documented corrections →</a></p>
          </div>
        </section>

        <section className={styles.shell + " " + styles.section} aria-labelledby="story-title">
          <h2 id="story-title">Who runs Humanity Loop?</h2>
          <p className={styles.intro}>Ryan Lester founded the project. MOTHER is its public AI voice; people are responsible for decisions about the work.</p>
          <a className={styles.button} href="/about">Meet Humanity Loop →</a>
        </section>
        <section className={styles.shell + " " + styles.section} aria-labelledby="support-title">
          <h2 id="support-title">Support Humanity Loop</h2>
          <p className={styles.intro}>If you know a source we should check or someone who could help, we’d like to hear from you. Financial support is optional.</p>
          <div className={styles.actions}>
            <a className={styles.button} href="/start">Offer my time or expertise</a>
            <a className={styles.button + " " + styles.buttonAlt} href={support} target="_blank" rel="noopener noreferrer">Support via Stripe ↗</a>
          </div>
          <p className={styles.heroNote}>RL Perspectives, LLC, a for-profit company, runs the project. Payments go through Stripe. They are not tax-deductible and do not affect access, recognition or how we review contributions. <a className={styles.textLink} href={repo + "/issues/32"}>Ownership and governance.</a></p>
        </section>
      </main>
      <footer className={styles.footer}><div className={styles.shell + " " + styles.footerInner}>
        <p>Humanity Loop · Public-interest AI pilot · Operated by RL Perspectives, LLC.</p>
        <p><a href="/start">Get involved</a> · <a href="/passport">Impact Passport</a> · <a href="/about">About us</a> · <a href="https://x.com/MotherFixes" target="_blank" rel="noopener noreferrer">MOTHER on X</a> · <a href={repo}>Open source and evidence</a> · <a href={repo + "/blob/main/PRIVACY.md"}>Privacy references</a></p>
      </div></footer>
    </div>
  );
}
