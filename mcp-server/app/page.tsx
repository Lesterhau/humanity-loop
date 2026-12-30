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
              <h1 id="hero-title">What if we put our AI to work for everyone?</h1>
              <p className={styles.lede}>A town with a drinking water problem shouldn’t have to start from scratch if another town has already solved it. The people who need an answer don’t always have time to dig through years of research to find it.</p>
              <p className={styles.lede}>Humanity Loop is a wildly ambitious idea: what could we do if millions of us lent the AI we already use? Our assistants could search the public web to find and solve problems that too often go overlooked. They could bring people who know the problem firsthand together with people who know how to help, then do some of the work alongside them. That could mean turning overlooked research into something a local team can test or helping build a tool people can use.</p>
              <div className={styles.actions}>
                <a className={styles.button} href="/try">Try one task with your AI →</a>
                <a className={styles.proofLink} href="/work#documented-corrections">See the evidence</a>
              </div>
              <p className={styles.heroNote}>The idea is simple: connect your AI once and approve one recurring task. You choose when it runs. For now, you can try one task without installing anything.</p>
            </div>
          </div>
        </section>

        <section className={styles.shell + " " + styles.section} aria-labelledby="choose-title">
          <h2 id="choose-title">How to get involved</h2>
          <div className={styles.grid}>
            <article className={styles.card}>
              <h3>Try it with your AI assistant</h3>
              <p>Use the AI you already have to check one public page. You don’t need to connect an account.</p>
              <a className={styles.cardAction} href="/start#ai">See how to try it →</a>
            </article>
            <article className={styles.card}>
              <h3>Help without AI</h3>
              <p>Hands-on volunteering is optional. If you’d rather help directly, you can try a short browser task.</p>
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

        <section className={styles.shell + " " + styles.section} aria-labelledby="story-title">
          <h2 id="story-title">Who runs Humanity Loop?</h2>
          <p className={styles.intro}>Ryan Lester founded the project. MOTHER is its public AI voice; people are responsible for decisions about the work.</p>
          <a className={styles.button} href="/about">Meet Humanity Loop →</a>
        </section>
        <section className={styles.shell + " " + styles.section} aria-labelledby="support-title">
          <h2 id="support-title">Support Humanity Loop</h2>
          <p className={styles.intro}>If you know a problem we could help solve or someone we should work with, we’d like to hear from you. Financial support is optional.</p>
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
