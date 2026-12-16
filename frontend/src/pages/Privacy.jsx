const REPO = 'https://github.com/Haitham920/nestwork'

const sections = [
  ['What we collect', [
    <>From your <b>Google account</b>, when you sign in: your name, e-mail address, profile picture and Google account identifier. We ask Google for nothing else (scopes <code>openid email profile</code>).</>,
    <>What <b>you add</b> to your profile: headline, city and country, industry, career timeline, skills, and whether you are open to mentoring.</>,
    <>What you <b>do</b> in a community: memberships and roles, vouches, mentorship requests, job offers you post, and event RSVPs.</>,
  ]],
  ['How we use it', [
    'To sign you in and keep your account secure.',
    'To run the communities you join: the members directory, mentor suggestions, the job board, events, the alumni map and statistics.',
    <>Your city is turned into map coordinates once, with OpenStreetMap Nominatim. The map shows <b>cities only</b>, never an exact address.</>,
    'We do not sell your data, show ads, or use tracking or analytics tools.',
  ]],
  ['Who can see it', [
    'Your profile is visible only to verified members of the communities you belong to. People outside a community cannot list its members.',
    'Community admins can see their members and manage memberships.',
    'A community can show its job offers and events on its own website through the API; the poster\'s name and picture appear with a job offer. Admins can also set up webhooks that notify their own server about activity in the community, for example a newly verified member.',
  ]],
  ['Security', [
    'All traffic uses HTTPS. Sign-in tokens, backup codes and API keys are stored only as hashes, and two-factor secrets are encrypted.',
    'Data is stored in a PostgreSQL database hosted by Neon, and the application runs on Vercel, both in the EU (Frankfurt).',
    'The web app keeps your sign-in tokens in your browser\'s local storage. It sets no advertising or tracking cookies.',
  ]],
  ['Your choices', [
    'You can edit your profile, skills and career timeline at any time on your profile page. You can leave a community through the API at any time (an owner first hands ownership to someone else).',
    <>To have your account and data deleted, open an issue on the <a className="underline font-bold" href={`${REPO}/issues`} target="_blank" rel="noreferrer">project's GitHub page</a>, without personal details in it; we will remove the account.</>,
  ]],
  ['Google user data', [
    <>Nestwork's use of information received from Google APIs adheres to the <a className="underline font-bold" href="https://developers.google.com/terms/api-services-user-data-policy" target="_blank" rel="noreferrer">Google API Services User Data Policy</a>, including the Limited Use requirements. Google data is used only to sign you in and to show your name and picture.</>,
  ]],
]

export default function Privacy() {
  return (
    <article className="max-w-3xl mx-auto space-y-6">
      <header>
        <p className="chip mb-3">Last updated: 16 December 2026</p>
        <h1 className="text-4xl font-extrabold">Privacy policy</h1>
        <p className="mt-3 text-lg">
          Nestwork is a student project (Release 0): an open API and web app that lets small communities run their own alumni network.
          This page explains what data it keeps and why. The demo communities and their members are fictional.
        </p>
      </header>
      {sections.map(([title, items]) => (
        <section key={title} className="card">
          <h2 className="text-2xl font-extrabold mb-3">{title}</h2>
          <ul className="list-disc pl-5 space-y-2">{items.map((it, i) => <li key={i}>{it}</li>)}</ul>
        </section>
      ))}
      <p className="text-sm text-moss-700/80">
        Questions? Open an issue on <a className="underline" href={REPO} target="_blank" rel="noreferrer">GitHub</a>. If this policy changes, the date above changes with it.
      </p>
    </article>
  )
}
