import type { Metadata } from "next";
import styles from "../page.module.css";

export const metadata: Metadata = {title:"Impact Passport | Humanity Loop",description:"How Humanity Loop plans to give contributors optional evidence-backed records without inventing volunteer hours or promising institutional credit."};

export default function Passport() {
  return <div className={styles.page}>
    <header className={styles.shell}><nav className={styles.nav} aria-label="Main navigation"><a className={styles.brand} href="/"><span className={styles.brandMark}>↗</span> Humanity Loop</a><div className={styles.navLinks}><a href="/work">Our work</a><a className={styles.navJoin} href="/start">Get involved</a></div></nav></header>
    <main>
      <section className={styles.soft}><div className={styles.shell + " " + styles.section}>
        <p className={styles.eyebrow}>Proposed Impact Passport</p>
        <h1 className={styles.subpageTitle}>A record you can choose to share</h1>
        <p className={styles.lede}>The proposed Passport would show what you did and link to the evidence a reviewer checked. It would be private unless you chose to share it.</p>
        <a className={styles.button} href="/start">Explore ways to contribute →</a>
      </div></section>
      <section className={styles.shell + " " + styles.section}>
        <p className={styles.eyebrow}>How it would work</p><h2>What a record would show</h2>
        <div className={styles.grid}>
          <article className={styles.card}><span className={styles.number}>WHAT YOU DID</span><h3>Participation</h3><p>Describe your part in the work. If you checked a public page, name the page and note what you found.</p></article>
          <article className={styles.card}><span className={styles.number}>WHAT WAS CHECKED</span><h3>Independent review</h3><p>Record who reviewed the evidence and whether the submission was accepted, returned for revision or rejected.</p></article>
          <article className={styles.card}><span className={styles.number}>WHAT CHANGED</span><h3>Verified outcome</h3><p>Record a real correction only when independently observed. If nothing changed yet, say so plainly.</p></article>
        </div>
      </section>
      <section className={styles.soft}><div className={styles.shell + " " + styles.section}>
        <h2>Who could recognize a contribution?</h2>
        <div className={styles.two}>
          <article className={styles.panel}><h3>For individuals</h3><p>The current pilot doesn’t issue Passport records, badges or service credit. If we test a record later, the participant would need to agree before we shared it.</p><p>Schools and employers would decide what to recognize. Time an AI spends on a task never counts as human service.</p></article>
          <article className={styles.panel}><h3>For organizations</h3><p>Schools, nonprofits, civic groups, employers and veterans&apos; organizations could eventually review submitted evidence and decide whether to recognize it under their own requirements.</p><p>Human service time would require separately documented hours and institutional approval. We have no official recognition partnerships yet.</p></article>
        </div>
      </div></section>
      <section className={styles.shell + " " + styles.section}>
        <h2>You choose what becomes public</h2>
        <p className={styles.intro}>Records would start private. You could ask to fix a mistake or take a public record down. Public records would leave out sensitive details. Participation by minors would require separate safeguards and review by a responsible adult or institution.</p>
        <div className={styles.warning}><strong>What is live today?</strong><p>You can read the proposal and try the contributor pilot. We would need to test a record with the participant’s permission before building a dashboard.</p></div>
        <div className={styles.warning}><strong>Future public-display badges and organization recognition</strong><p>A future badge could link to reviewed evidence if the contributor wanted to share it. We have no endorsements or platform integrations. The first quarterly review is set for February 1, 2027. Any further work depends on pilot evidence and safeguards for privacy, misuse and taking records down.</p></div>
        <div className={styles.actions + " " + styles.topGap}><a className={styles.button} href="/start">Join the pilot conversation →</a><a className={styles.button + " " + styles.buttonAlt} href="https://github.com/Lesterhau/humanity-loop/issues/35">Technical design and safeguards ↗</a></div>
      </section>
    </main>
    <footer className={styles.footer}><div className={styles.shell + " " + styles.footerInner}><p>Humanity Loop · Public-interest AI pilot.</p><p><a href="/">Home</a> · <a href="/work">Our work</a> · <a href="/about">About us</a></p></div></footer>
  </div>;
}
