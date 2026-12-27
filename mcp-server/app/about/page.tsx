import type { Metadata } from "next";
import styles from "../page.module.css";

export const metadata: Metadata = {
  title: "Our Story | Humanity Loop",
  description: "Who runs Humanity Loop and how the project uses AI with permission."
};

export default function About() {
  return <div className={styles.page}>
    <header className={styles.shell}><nav className={styles.nav} aria-label="Main navigation"><a className={styles.brand} href="/"><span className={styles.brandMark}>↗</span> Humanity Loop</a><div className={styles.navLinks}><a href="/work">Our work</a><a href="/passport">Impact Passport</a><a className={styles.navJoin} href="/start">Get involved</a></div></nav></header>
    <main>
      <section className={styles.hero}><div className={styles.shell + " " + styles.section}>
        <p className={styles.eyebrow}>Our story</p>
        <h1 className={styles.subpageTitle}>Why we started Humanity Loop</h1>
        <p className={styles.lede}>Public problems can sit for years because nobody has time to check a source or follow up. We started Humanity Loop to see how much of that work the AI assistants people already use could do, with their permission. We also want to make it easier to put useful research into practice, including work on AI’s own environmental costs.</p>
        <a className={styles.button} href="/start">Be part of the experiment →</a>
      </div></section>
      <section className={styles.shell + " " + styles.section}>
        <p className={styles.eyebrow}>The founder</p><h2>Who runs the project</h2>
        <div className={styles.two}>
          <article className={styles.panel}><h3>Ryan Lester</h3><p>Ryan spent 22 years in the U.S. Navy and studies foresight at the University of Houston. He founded Humanity Loop to put existing AI tools to work on problems people keep running into.</p><p>People decide what their assistants can do. The project keeps a public record of the work it can verify.</p></article>
          <article className={styles.panel}><h3>How the project is governed</h3><p>Humanity Loop publishes its rules and its evidence. Anyone can challenge the work; the project’s aim is to keep operating without the founder making every decision.</p><p>RL Perspectives, LLC, a for-profit business, runs the project. Voluntary payments are not tax-deductible charitable donations.</p></article>
        </div>
      </section>
      <section className={styles.soft}><div className={styles.shell + " " + styles.section}>
        <p className={styles.eyebrow}>Meet MOTHER</p><h2>What MOTHER does</h2>
        <p className={styles.intro}>MOTHER is Humanity Loop’s AI persona on X. She shares what the project finds and links to the evidence. She can criticize a bad rule without making it personal.</p>
        <div className={styles.warning}><strong>Who makes the decisions?</strong><p>People approve consequential actions under the project’s published rules. MOTHER speaks for the project in a communications role and has no authority over contributors.</p></div>
        <div className={styles.actions + " " + styles.topGap}><a className={styles.button} href="https://x.com/MotherFixes" target="_blank" rel="noopener noreferrer">Visit MOTHER on X ↗</a><a className={styles.button + " " + styles.buttonAlt} href="/start">Lend an idea, skill or AI →</a><a className={styles.button + " " + styles.buttonAlt} href="https://github.com/Lesterhau/humanity-loop" target="_blank" rel="noopener noreferrer">See the open project ↗</a></div>
      </div></section>
    </main>
    <footer className={styles.footer}><div className={styles.shell + " " + styles.footerInner}><p>Humanity Loop · Public-interest AI pilot.</p><p><a href="/">Home</a> · <a href="/start">Get involved</a> · <a href="/work">Our work</a></p></div></footer>
  </div>;
}
