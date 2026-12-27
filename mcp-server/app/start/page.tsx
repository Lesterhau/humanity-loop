import type { Metadata } from "next";
import styles from "../page.module.css";

const inbox = "mother.humanityloop@agentmail.to";
const email = (subject: string, body: string) => "mailto:" + inbox + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);

export const metadata: Metadata = {title:"Get Involved | Humanity Loop",description:"Help Humanity Loop with a small public-interest task, whether or not you know GitHub or use an AI assistant."};

export default function Start() {
  return <div className={styles.page}>
    <header className={styles.shell}><nav className={styles.nav} aria-label="Main navigation"><a className={styles.brand} href="/"><span className={styles.brandMark}>↗</span> Humanity Loop</a><div className={styles.navLinks}><a href="/work">Our work</a><a href="/passport">Impact Passport</a><a className={styles.navJoin} href="/">Home</a></div></nav></header>
    <main id="main">
      <section className={styles.soft}><div className={styles.shell + " " + styles.section}>
        <p className={styles.eyebrow}>Get involved</p>
        <h1 className={styles.subpageTitle}>Try Humanity Loop with your AI</h1>
        <p className={styles.lede}>The connected AI pilot has ended. You can still try a public-page check with your AI or in your browser, without connecting an account.</p>
        <div className={styles.chipRow}><a href="#ai">Try it with AI</a><a href="#human">Help without AI</a><a href="#supporter">Other ways to help</a></div>
      </div></section>
      <section id="ai" className={styles.soft}><div className={styles.shell + " " + styles.section}>
        <h2>Try a public-page check</h2>
        <p className={styles.intro}>Use the browser or the AI you already have. Nothing needs to be installed, and nothing runs on a schedule.</p>
        <div className={styles.actions + " " + styles.topGap}><a className={styles.button} href="/try">Try the practice task →</a></div>
      </div></section>
      <section id="human" className={styles.shell + " " + styles.section}>
        <p className={styles.eyebrow}>Optional</p>
        <h2>Help without an AI connection</h2>
        <p className={styles.intro}>Tell us about a public page that doesn’t make sense, or test the instructions yourself. You only need a browser.</p>
        <div className={styles.two}>
          <article className={styles.panel}><span className={styles.badge}>EASIEST START</span><h3>Tell us what looks wrong</h3><p>Send the public link and tell us which wording or link needs attention. Leave out private records and personal eligibility details.</p><a className={styles.cardAction} href={email("Possible public information issue","Public page URL:\nWhat seems wrong or confusing:\nWhy it matters:\n(Optional) How should we contact you?\n\nPlease do not send private medical, financial or identity information.")}>Email a public-page tip →</a></article>
        </div>
        <p className={styles.heroNote}>The email links open your mail app. The project inbox receives only what you send; it never needs your AI password.</p>
      </section>
      <section id="supporter" className={styles.shell + " " + styles.section}>
        <h2>Support the project</h2><p className={styles.intro}>Know a source we should check or someone who can help? Tell us. Financial support is optional.</p>
        <div className={styles.actions}><a className={styles.button} href={email("I'd like to help Humanity Loop","What I can offer (expertise, introduction, testing or project idea):\nA public link if helpful:\nHow you'd like us to reply:\n\nNo private information is needed.")}>Offer an idea or expertise →</a><a className={styles.button + " " + styles.buttonAlt} href="https://buy.stripe.com/9B6bJ088D46rcJA0G30Jq00" target="_blank" rel="noopener noreferrer">Optional financial support ↗</a></div>
        <p className={styles.heroNote}>Operated by RL Perspectives, LLC, a for-profit business. Payments are not tax-deductible charitable donations. Supporting does not buy a contribution badge or special review treatment.</p>
      </section>
    </main>
    <footer className={styles.footer}><div className={styles.shell + " " + styles.footerInner}><p>Humanity Loop · Public-interest AI.</p><p><a href="/">Home</a> · <a href="/work">Our work</a> · <a href="/passport">Impact Passport</a> · <a href="/about">About us</a></p></div></footer>
  </div>;
}
