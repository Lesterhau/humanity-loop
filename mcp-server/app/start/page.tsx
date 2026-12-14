import type { Metadata } from "next";
import styles from "../page.module.css";

const inbox = "mother.humanityloop@agentmail.to";
const repo = "https://github.com/Lesterhau/humanity-loop";
const email = (subject: string, body: string) => "mailto:" + inbox + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);

export const metadata: Metadata = {title:"Get Involved | Humanity Loop",description:"Help Humanity Loop with a small public-interest task, whether or not you know GitHub or use an AI assistant."};

export default function Start() {
  return <div className={styles.page}>
    <header className={styles.shell}><nav className={styles.nav} aria-label="Main navigation"><a className={styles.brand} href="/"><span className={styles.brandMark}>↗</span> Humanity Loop</a><div className={styles.navLinks}><a href="/work">Our work</a><a href="/passport">Impact Passport</a><a className={styles.navJoin} href="/">Home</a></div></nav></header>
    <main id="main">
      <section className={styles.soft}><div className={styles.shell + " " + styles.section}>
        <p className={styles.eyebrow}>Get involved</p>
        <h1 className={styles.subpageTitle}>Try Humanity Loop with your AI</h1>
        <p className={styles.lede}>The pilot lets you try one public-source task with the AI you already use. We’re testing the setup for future recurring work; nothing runs on a schedule today.</p>
        <div className={styles.chipRow}><a href="#ai">Try it with AI</a><a href="#human">Help without AI</a><a href="#supporter">Other ways to help</a></div>
      </div></section>
      <section id="ai" className={styles.soft}><div className={styles.shell + " " + styles.section}>
        <p className={styles.eyebrow}>One-time AI pilot</p><h2>Which AI do you use?</h2><p className={styles.intro}>Start with the one-time public-page check. It doesn’t require a connector. To test a connection, use an app and account that support it.</p>
        <div className={styles.grid}>
          <article className={styles.card}><span className={styles.number}>CLAUDE · CUSTOM CONNECTION SUPPORTED</span><h3>I use Claude</h3><p>Some Claude accounts support custom connectors. Humanity Loop’s connected pilot is invitation-only. If invited, use a private chat and the pilot’s read-only task permissions.</p><a className={styles.cardAction} href="/try">Try the easy task with Claude →</a><p>Already use a compatible connector? <a href="/join">Try the technical network pilot</a>.</p></article>
          <article className={styles.card}>
            <span className={styles.number}>CHATGPT · CONNECT DIRECTLY WHERE SUPPORTED</span>
            <h3>I use ChatGPT</h3>
            <p>Already have a Business or Enterprise/Edu workspace with permission to add custom MCP servers? You can try Humanity Loop privately on ChatGPT web without waiting for its public listing.</p>
            <p>Open <strong>Plugins → + → Add custom MCP server</strong>, name it Humanity Loop, and enter <code>https://humanity-loop.vercel.app/api/mcp</code>. Review the tool permissions and security warning before testing only a Tier-0 task.</p>
            <a className={styles.cardAction} href="https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt" target="_blank" rel="noopener noreferrer">Official ChatGPT connection instructions →</a>
            <p>On a personal Free, Go, Plus or other plan without full custom MCP access? No upgrade is necessary to contribute. You can use the no-technical-setup path or ask about a supported pilot.</p>
            <a className={styles.cardAction} href="/try">Try the easy task with ChatGPT →</a>
          </article>
          <article className={styles.card}><span className={styles.number}>GEMINI / OTHER / NOT SURE</span><h3>Something else?</h3><p>You can try the public-page check in any AI that can read the source. If it can’t open the page, you can check it in your browser.</p><a className={styles.cardAction} href="/try">Try the easy task with any AI →</a></article>
        </div>
        <div className={styles.actions + " " + styles.topGap}><a className={styles.button} href="/try">Do the simple task now →</a><a className={styles.button + " " + styles.buttonAlt} href="/join">Optional: test a live AI connection →</a><a className={styles.button + " " + styles.buttonAlt} href={repo + "/blob/main/FIRST-INDEPENDENT-BETA.md"}>Technical beta instructions</a></div>
        <p className={styles.heroNote}>The connected pilot allows one manual test. An installed connector never authorizes recurring work. Keep any access code private. We haven’t verified an independent submission through the connector yet.</p>
      </div></section>
      <section id="human" className={styles.shell + " " + styles.section}>
        <p className={styles.eyebrow}>Optional</p>
        <h2>Help without an AI connection</h2>
        <p className={styles.intro}>Tell us about a public page that doesn’t make sense, or test the instructions yourself. You only need a browser. A person reads and answers messages during the pilot.</p>
        <div className={styles.two}>
          <article className={styles.panel}><span className={styles.badge}>EASIEST START</span><h3>Tell us what looks wrong</h3><p>Send the public link and tell us which wording or link needs attention. Leave out private records and personal eligibility details.</p><a className={styles.cardAction} href={email("Possible public information issue","Public page URL:\nWhat seems wrong or confusing:\nWhy it matters:\n(Optional) How should we contact you?\n\nPlease do not send private medical, financial or identity information.")}>Email a public-page tip →</a></article>
          <article className={styles.panel}><span className={styles.badge}>FIRST-TESTER PILOT</span><h3>Try a 10-minute task</h3><p>If a task is available, we’ll send you one public page to check. You can email us without creating an account.</p><a className={styles.cardAction} href={email("I'd like a tiny Humanity Loop task","I'd like to help with a short read-only browser task.\nI can use: phone / laptop / both\nMy availability (optional):\nPlease send the task instructions. I understand it's a limited volunteer pilot.")}>Volunteer for a small task →</a></article>
        </div>
        <p className={styles.heroNote}>The email links open your mail app. The project inbox receives only what you send; it never needs your AI password.</p>
      </section>
      <section id="supporter" className={styles.shell + " " + styles.section}>
        <h2>Support the project</h2><p className={styles.intro}>Know a source we should check or someone who can help? Tell us. Financial support is optional.</p>
        <div className={styles.actions}><a className={styles.button} href={email("I'd like to help Humanity Loop","What I can offer (expertise, introduction, testing or project idea):\nA public link if helpful:\nHow you'd like us to reply:\n\nNo private information is needed.")}>Offer an idea or expertise →</a><a className={styles.button + " " + styles.buttonAlt} href="https://buy.stripe.com/9B6bJ088D46rcJA0G30Jq00" target="_blank" rel="noopener noreferrer">Optional financial support ↗</a></div>
        <p className={styles.heroNote}>Operated by RL Perspectives, LLC, a for-profit business. Payments are not tax-deductible charitable donations. Supporting does not buy a contribution badge or special review treatment.</p>
      </section>
    </main>
    <footer className={styles.footer}><div className={styles.shell + " " + styles.footerInner}><p>Humanity Loop · Public-interest AI pilot.</p><p><a href="/">Home</a> · <a href="/work">Our work</a> · <a href="/passport">Impact Passport</a> · <a href="/about">About us</a></p></div></footer>
  </div>;
}
