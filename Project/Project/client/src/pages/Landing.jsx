import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import heroPhoto from "../assets/hero-mom.png";
import "../Landing.css";

const LANGUAGE_COPY = {
  en: {
    heroGreeting: "Habari mama!",
    heroTitle: "Gentle guidance for postpartum life.",
    heroBody:
      "MamiCare blends local clinical wisdom with calm conversations so you have nutrition tips, mood check-ins, and nearby services whenever you need them.",
    heroBadge: "Maternal wellbeing companion",
    ctaPrimary: "Start Companion",
    ctaSecondary: "Explore Support Toolkit",
    missionTitle: "Built with Kenyan mothers, nurses, and community health workers",
    missionBody:
      "From Nairobi to Kisumu, we partnered with maternal health advocates to keep every reflection grounded, multilingual, and practical.",
    missionChips: [
      "Evidence-informed guidance",
      "Multilingual: English, Kiswahili, Gikuyu",
      "Designed for Kenyan mothers",
      "Kind crisis escalation",
    ],
    features: [
      {
        title: "Companion Chat",
        body: "Share how you feel and receive reflections, breathing space, and suggestions tailored to Kenyan mothers.",
      },
      {
        title: "EPDS Mood Check",
        body: "Complete a private 10-question screening in the chat and understand when to connect with a clinician.",
      },
      {
        title: "Transparent Metrics",
        body: "Track how the heuristics perform so you always know how recommendations are created.",
      },
    ],
    testimonials: [
      {
        quote: "MamiCare felt like a big sister reminding me to breathe between feeds.",
        name: "Njeri",
        location: "Kiambu",
        role: "First-time mom",
      },
      {
        quote: "I point mums to the EPDS button during clinic visits. Simple and always in Kiswahili.",
        name: "Achieng'",
        location: "Kisumu",
        role: "Community nurse",
      },
      {
        quote: "The clinic map helped my partner pick a calm space for postnatal check-ups.",
        name: "Fatuma",
        location: "Garissa",
        role: "Postpartum mom",
      },
    ],
    footerDisclaimer: "MamiCare shares supportive information but never replaces professional medical care.",
    whatsappLabel: "Chat on WhatsApp",
    smsLabel: "Send SMS",
  },
  sw: {
    heroGreeting: "Habari mama!",
    heroTitle: "Mwongozo wa upole kwa safari ya ujauzito na baada ya kujifungua.",
    heroBody:
      "MamiCare hukuletea mazungumzo tulivu, ushauri wa wataalam wa hapa, na ramani za huduma zilizo karibu ili ujisikie umeungwa mkono kila siku.",
    heroBadge: "Msaidizi wa afya ya mama",
    ctaPrimary: "Anza Companion",
    ctaSecondary: "Gundua Toolkit",
    missionTitle: "Imeundwa na kina mama wa Kenya, wauguzi, na wahudumu wa jamii",
    missionBody:
      "Kutoka Nairobi hadi Kisumu, tulifanya kazi na wataalam wa uzazi ili kuunda uzoefu unaozingatia tamaduni, lugha na mahitaji halisi ya mama wa Kenya.",
    missionChips: [
      "Mwongozo unaotegemea ushahidi",
      "Kiingereza, Kiswahili, Gikuyu",
      "Imejengwa kwa mama wa Kenya",
      "Hatua za dharura zenye upole",
    ],
    features: [
      {
        title: "Mazungumzo ya Companion",
        body: "Simulia unavyojisikia na upokee majibu ya huruma pamoja na hatua ndogo za vitendo.",
      },
      {
        title: "Uchunguzi wa EPDS",
        body: "Maswali kumi ya hali ya moyo hukusaidia kufuatilia hisia na kujua wakati wa kuonana na daktari.",
      },
      {
        title: "Uwiano wa takwimu",
        body: "Taarifa kuhusu utendaji wa mifumo hukaa wazi ili ujue namna mapendekezo yanavyotolewa.",
      },
    ],
    testimonials: [
      {
        quote: "MamiCare ilinipa utulivu kati ya ulishaji wa usiku na majukumu ya nyumbani.",
        name: "Njeri",
        location: "Kiambu",
        role: "Mama mara ya kwanza",
      },
      {
        quote: "Nawaongoza kina mama kubonyeza EPDS kliniki. Rahisi na tayari kwa Kiswahili.",
        name: "Achieng'",
        location: "Kisumu",
        role: "Muuguzi wa jamii",
      },
      {
        quote: "Ramani ya vituo ilimsaidia mwenzi wangu kuchagua mahali pa kliniki tulivu.",
        name: "Fatuma",
        location: "Garissa",
        role: "Mama baada ya kujifungua",
      },
    ],
    footerDisclaimer: "MamiCare hutoa taarifa za msaada tu na haiwezi kuchukua nafasi ya huduma ya daktari.",
    whatsappLabel: "Tuma WhatsApp",
    smsLabel: "Tuma SMS",
  },
  ki: {
    heroGreeting: "Wi wihi, mama!",
    heroTitle: "Wendo wa kugucokeria hinya riria uri muciari kana mwena wa gucokia mwana.",
    heroBody:
      "MamiCare inokugucokereria ndeto cia wendo, mahooya a irio, na mahiga ma thirikari iria haku niguo utigane na gukara wene.",
    heroBadge: "Muthoni wa utugi wa mama",
    ctaPrimary: "Tandika Companion",
    ctaSecondary: "Rora Toolkit",
    missionTitle: "Yagirirwo hamwe na atumia na CHV cia Kenya",
    missionBody:
      "Kuuma Nairobi nginya Kisumu, twarutanganitie na andu a ugima tondu wa kurehe ndeto cianene cia ndimi ciitu.",
    missionChips: [
      "Watho wa uhoro",
      "Ndimi: Kiingereza, Kiswahili, Gikuyu",
      "Ciagire kuri mama wa Kenya",
      "Utongoria wa kumenyithia thirikari",
    ],
    features: [
      {
        title: "Ndeto ya Companion",
        body: "Andika uhoro waku na wone mahooya ma wendo hamwe na matuku ma mbere.",
      },
      {
        title: "Mwero wa EPDS",
        body: "Mihingo ikumi ya kumenya mwoyo na kuigua riria wendete kuheana na mugima.",
      },
      {
        title: "Maingi ma utugi",
        body: "Twonithia na maingi mari haguruka niguo umene uria uhoro ukurugirwo.",
      },
    ],
    testimonials: [
      {
        quote: "MamiCare ndaihuria ta ndiri na ndugu riria ndi na maundu ma muoyo.",
        name: "Njeri",
        location: "Kiambu",
        role: "Mama wa mbere",
      },
      {
        quote: "Ndimuoya atumia a kliniki kumenya Mwero wa EPDS niguo maguite mwoyo wao.",
        name: "Achieng'",
        location: "Kisumu",
        role: "Muuguzi wa guciarwo",
      },
      {
        quote: "Ramani ya thirikari yandathimithitie kuria twigana kukinya utugi wa mwaki.",
        name: "Fatuma",
        location: "Garissa",
        role: "Mama wa postpartum",
      },
    ],
    footerDisclaimer: "MamiCare ni wa utugi wa gutungatwo no ti daktari.",
    whatsappLabel: "Andika WhatsApp",
    smsLabel: "Tumira SMS",
  },
};

const FOOTER_LINKS = [
  { label: "Privacy", href: "#" },
  { label: "Terms", href: "#" },
  { label: "Contact", href: "mailto:hello@mamicare.org" },
];

export default function LandingPage() {
  const navigate = useNavigate();
  const [language, setLanguage] = useState("en");
  const copy = useMemo(() => LANGUAGE_COPY[language] || LANGUAGE_COPY.en, [language]);

  const languageOptions = useMemo(
    () => [
      { value: "en", label: "English" },
      { value: "sw", label: "Kiswahili" },
      { value: "ki", label: "Gikuyu" },
    ],
    [],
  );

  return (
    <main className="landing-shell">
      <header className="landing-card landing-hero">
        <div className="hero-copy">
          <span className="hero-badge">{copy.heroBadge}</span>
          <p>{copy.heroGreeting}</p>
          <h1>{copy.heroTitle}</h1>
          <p>{copy.heroBody}</p>

          <div className="hero-cta">
            <button type="button" className="btn primary" onClick={() => navigate("/companion")}>
              {copy.ctaPrimary}
            </button>
            <button type="button" className="btn ghost" onClick={() => navigate("/support")}>
              {copy.ctaSecondary}
            </button>
          </div>

          <div className="language-pill-group" role="group" aria-label="Select landing language">
            {languageOptions.map((option) => (
              <button
                key={option.value}
                type="button"
                className={option.value === language ? "active" : undefined}
                onClick={() => setLanguage(option.value)}
              >
                {option.label}
              </button>
            ))}
          </div>
        </div>

        <div className="hero-visual">
          <img src={heroPhoto} alt="Kenyan mother smiling and holding her baby" />
          <p className="hero-visual-caption">
            Mercy &amp; baby Zuri after a nutrition chat guided by MamiCare.
          </p>
        </div>
      </header>

      <section className="landing-card mission">
        <h2>{copy.missionTitle}</h2>
        <p>{copy.missionBody}</p>
        <ul className="mission-chips">
          {copy.missionChips.map((chip) => (
            <li key={chip}>{chip}</li>
          ))}
        </ul>
      </section>

      <section className="landing-card features">
        <h2>What you unlock</h2>
        <div className="feature-grid">
          {copy.features.map((feature) => (
            <article className="feature-card" key={feature.title}>
              <h3>{feature.title}</h3>
              <p>{feature.body}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="mt-10 max-w-6xl mx-auto px-4 md:px-6">
        <h2 className="text-xl md:text-2xl font-semibold text-slate-800 mb-4">Voices from Kenyan mothers</h2>
        <div className="grid gap-4 md:grid-cols-3">
          {/* Njeri – Kikuyu */}
          <article className="bg-white rounded-3xl shadow-sm p-5 border-t-4 border-rose-300">
            <p className="italic text-slate-700 mb-4">
              "MamiCare nĩ mũtĩrĩ wakwa wa ũhoro, ũndĩgũrũkaga gũtũmĩa kĩa kũpũmũa thĩna wa kũnyonyithia."
            </p>
            <div className="mt-3">
              <p className="font-semibold text-rose-600 mb-1">Njeri</p>
              <p className="text-xs text-slate-500 mb-2">Kiambu · Mũciari wa mbere</p>
              <p className="text-[11px] uppercase tracking-wide text-slate-400">Language: Kikuyu</p>
            </div>
          </article>

          {/* Achieng' – English */}
          <article className="bg-white rounded-3xl shadow-sm p-5 border-t-4 border-amber-300">
            <p className="italic text-slate-700 mb-4">
              "I point mums to the EPDS button during clinic visits. Simple and always in Kiswahili."
            </p>
            <div className="mt-3">
              <p className="font-semibold text-rose-600 mb-1">Achieng'</p>
              <p className="text-xs text-slate-500 mb-2">Kisumu · Community nurse</p>
              <p className="text-[11px] uppercase tracking-wide text-slate-400">Language: English</p>
            </div>
          </article>

          {/* Fatuma – Swahili */}
          <article className="bg-white rounded-3xl shadow-sm p-5 border-t-4 border-emerald-300">
            <p className="italic text-slate-700 mb-4">
              "Ramani ya kliniki ilinisaidia mimi na mume wangu kuchagua sehemu tulivu kwa uchunguzi wa baada ya kujifungua."
            </p>
            <div className="mt-3">
              <p className="font-semibold text-rose-600 mb-1">Fatuma</p>
              <p className="text-xs text-slate-500 mb-2">Garissa · Mama wa baada ya kujifungua</p>
              <p className="text-[11px] uppercase tracking-wide text-slate-400">Lugha: Kiswahili</p>
            </div>
          </article>
        </div>
      </section>

      <footer className="landing-card landing-footer">
        <div>
          <h3>MamiCare</h3>
          <p>{copy.footerDisclaimer}</p>
        </div>
        <div className="footer-links">
          {FOOTER_LINKS.map((link) => (
            <a key={link.label} href={link.href}>
              {link.label}
            </a>
          ))}
        </div>
        <p>hello@mamicare.org · +254 700 000 000</p>
      </footer>

      {/* Ownership footer */}
      <div className="w-full text-center text-xs text-gray-500 py-3 mt-4 border-t border-gray-200">
        © MamiCare — Owned by <span className="font-semibold">Lizaloureen Mawia</span>
      </div>

      <a
        className="floating-whatsapp"
        href="https://wa.me/254700000000"
        target="_blank"
        rel="noreferrer"
        aria-label={copy.whatsappLabel}
      >
        {copy.whatsappLabel}
      </a>
    </main>
  );
}
