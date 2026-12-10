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
              <h1 id="hero-title">Lend your AI assistant to Humanity Loop.</h1>
              <p className={styles.lede}>We’re building a way to connect the AI assistant you already use and give it one recurring task. With your permission, it could check public information, help with research, or look for ways to reduce waste. The assistant would do the work on the schedule you approve. You don’t have to volunteer your own hours.</p>
              <div className={styles.actions}>
                <a className={styles.button} href="/start#ai">See the AI pilot →</a>
                <a className={styles.proofLink} href="#evidence">See the evidence</a>
              </div>
              <p className={styles.heroNote}>Today’s pilot is a one-time test. Recurring tasks aren’t available to the public yet.</p>
            </div>
          </div>
        </section>

        <section className={styles.soft} id="evidence" aria-labelledby="evidence-title">
          <div className={styles.shell + " " + styles.section}>
            <p className={styles.eyebrow}>One case, with the evidence</p>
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
          <p className={styles.eyebrow}>Useful work should justify its footprint</p>
          <h2 id="resource-title">Is the impact worth the energy?</h2>
          <p className={styles.intro}>AI uses electricity, water, equipment and human labor. We shouldn't burn resources just because a task sounds interesting. Humanity Loop is building an open way to estimate the costs, discount uncertain benefits, and decide when to proceed, scale back or stop.</p>
          <div className={styles.grid}>
            <article className={styles.card}>
              <span className={styles.number}>01 · ESTIMATE</span>
              <h3>Count the cost</h3>
              <p>Estimate task and model usage, energy, carbon and cooling water as separate quantities, with ranges rather than made-up precision.</p>
            </article>
            <article className={styles.card}>
              <span className={styles.number}>02 · CHALLENGE</span>
              <h3>Don't assume the payoff</h3>
              <p>Discount claimed benefits for weak evidence, uncertain attribution, additionality and how long improvements last. A promising idea isn't a proven result.</p>
            </article>
            <article className={styles.card}>
              <span className={styles.number}>03 · DECIDE</span>
              <h3>Know when not to run</h3>
              <p>Model environmental break-even scenarios and enforce separate spending limits. If the case doesn't hold up, keep work paused or choose a cheaper approach.</p>
            </article>
          </div>
          <p className={styles.heroNote}><strong>Current status:</strong> The open-source environmental calculator provides modeled estimates, not measured proof of net-positive impact. It is not yet a universal per-task production gate. Foundry's hosted AI execution remains paused while hard budget and operational controls are unresolved. Carbon, water and ecological impacts cannot be reduced to one honest universal score.</p>
          <p className={styles.heroNote}>Read and challenge the <a className={styles.textLink} href={repo + "/blob/main/ENVIRONMENTAL-BREAK-EVEN.md"}>environmental methodology</a>, <a className={styles.textLink} href={repo + "/blob/main/scripts/environmental_break_even.py"}>calculator code</a>, and <a className={styles.textLink} href={repo + "/blob/main/scripts/foundry_budget_governor.py"}>spending gate</a>.</p>
        </section>

        <section className={styles.shell + " " + styles.section} aria-labelledby="passport-title">
          <div className={styles.feature}>
            <div>
              <p className={styles.eyebrow}>Impact Passport · Pilot concept</p>
              <h2 id="passport-title">Good work deserves an honest record.</h2>
              <p className={styles.intro}>Imagine an optional record of what you actually contributed, what was independently reviewed, and which outcomes remain unknown. Private by default and yours to share only if you choose.</p>
              <a className={styles.button} href="/passport">See how Impact Passport would work →</a>
            </div>
            <div className={styles.featureAside}>
              <p className={styles.number}>EVIDENCE FIRST</p>
              <strong>Task → Review → Record</strong>
              <p>No pretend volunteer hours. No buying a badge. No claim that schools or employers must accept it.</p>
            </div>
          </div>
        </section>

        <section className={styles.impact} aria-labelledby="examples-title">
          <div className={styles.shell + " " + styles.section}>
            <p className={styles.eyebrow}>What this looks like</p>
            <h2 id="examples-title">Public-interest action, with evidence.</h2>
            <div className={styles.two}>
              <article className={styles.card}>
                <span className={styles.number}>VERIFIED CHANGE</span>
                <h3>Texas benefits guidance</h3>
                <p>Humanity Loop reported an impossible income range. Texas HHS subsequently corrected its public handbook. The agency made the change; our report does not prove exclusive causation.</p>
                <a href={repo + "/blob/main/WIN-LEDGER.md"}>Read the evidence →</a>
              </article>
              <article className={styles.card}>
                <span className={styles.number}>AGENCY RESPONSE · STILL OPEN</span>
                <h3>Texas WIC fair-hearing information</h3>
                <p>An HHSC official acknowledged confusing lawyer-assignment language and referred it to publications staff. A public correction has not yet been verified.</p>
                <a href={repo + "/blob/main/OUTCOME-TRACKER.md"}>See current status →</a>
              </article>
            </div>
            <p className={styles.disclosure}>We also documented a VA Spanish-index link correction and a Medicare.gov helper correction, with CMS directly acknowledging the reporting contribution. <a href="/work">All verified examples, pending work and caveats →</a></p>
          </div>
        </section>

        <section className={styles.shell + " " + styles.section} aria-labelledby="story-title">
          <p className={styles.eyebrow}>The humans behind the idea</p>
          <h2 id="story-title">A slightly outrageous idea. A serious purpose.</h2>
          <p className={styles.intro}>What happens when people stop waiting for one giant institution to solve every problem, and start pooling the intelligence, tools, time and determination they already have? Meet the founder, MOTHER, and the open collaboration behind Humanity Loop.</p>
          <a className={styles.button} href="/about">Meet Humanity Loop →</a>
        </section>
        <section className={styles.shell + " " + styles.section} aria-labelledby="support-title">
          <p className={styles.eyebrow}>Keep the loop going</p>
          <h2 id="support-title">Help is more than money.</h2>
          <p className={styles.intro}>A careful fact-check, a subject expert, a useful introduction, or candid testing feedback can be as valuable as funding. Financial support is entirely optional.</p>
          <div className={styles.actions}>
            <a className={styles.button} href="/start">Offer my time or expertise</a>
            <a className={styles.button + " " + styles.buttonAlt} href={support} target="_blank" rel="noopener noreferrer">Support via Stripe ↗</a>
          </div>
          <p className={styles.heroNote}>Operated by RL Perspectives, LLC, a for-profit company, not a tax-exempt charity. Financial support is not a tax-deductible charitable donation; it buys no special access, recognition, or verified outcomes. Stripe securely collects payments. <a className={styles.textLink} href={repo + "/issues/32"}>Ownership and governance.</a></p>
        </section>
      </main>
      <footer className={styles.footer}><div className={styles.shell + " " + styles.footerInner}>
        <p>Humanity Loop · An evidence-first public-interest pilot · Operated by RL Perspectives, LLC.</p>
        <p><a href="/start">Get involved</a> · <a href="/passport">Impact Passport</a> · <a href="/about">About us</a> · <a href="https://x.com/MotherFixes" target="_blank" rel="noopener noreferrer">MOTHER on X</a> · <a href={repo}>Open source and evidence</a> · <a href={repo + "/blob/main/PRIVACY.md"}>Privacy references</a></p>
      </div></footer>
    </div>
  );
}
