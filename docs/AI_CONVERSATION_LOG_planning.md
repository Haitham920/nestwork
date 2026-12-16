# Nestwork — AI Conversation Log

Planning session with Claude Code (model: Claude Opus 5.5), December 16, 2026.
Tool calls are shown as one-line notes; their raw outputs are omitted.

---

## 🧑 Student

@"C:\Users\Sadak\Desktop\web service project/"
So, I'm studying a web service course this semester, and I have this big project. It's basically I have to create an API, and this folder contains all the inputs I have. I'll explain them one by one. Okay, so first it contains the three chapters, the course materials. Then it contains the Word document, which is basically the description of the project from the professor. He just described it verbally, and these are the notes I could take. Then there is the zipped file, which is basically what we did during the semester. Okay, so what does this zip file exactly do? In the first session, we agreed upon a problem, problematic, and we designed a diagram. It was simple. It was two tables, students and reports, the relationship between them, and that's it. And then during the semester, each week we tried to add some code, Python code. One week we added we added Docker. One week we added SQL database, schema, etc. So that was basically it. And now I am required to build an API. So I want you to go through each and every input thoughtfully, so we can do a good work. We need to understand the mindset of the professor, and here I quote, "I give you 50 grams and you give me back 3 kilograms." End of quote. So basically, I want you to focus on the Word doc, the description of the project. It is not that tight. It is a bit flexible. So there is a margin of creativity, of using any tools needed. There is no problem with that. The API that I will build is about alumni network. Alumni network, but it's not alumni network in general. It's not related to a company or a university. That's why we need to specify in the scope what our API will do exactly. So as a first step, I need you to understand the whole process. I need to brainstorm with you all details exactly, tools, technical, the idea, what the API will does, everything. We need to brainstorm it, to understand it before we move to execution. Once the plan is 100% clear, then we will move to the execution. Okay? So I need you to go through it all and ask me any question you want and suggest to me anything. I am the decision maker in this case, okay? Because I need to be aware of all details regarding this project, because it will be a very hard Q&A session.

---

## 🤖 Claude

I'll start by reading every input carefully before we brainstorm.

> _[tool: Bash]_ Extract text from the project description Word document

> _[tool: Bash]_ Extract text from the three course chapter PDFs

> _[tool: Bash]_ Convert chapters to text and show chapter 1

> _[tool: Bash]_ Show chapters 2 and 3 text

> _[tool: Bash]_ Unzip the semester classroom code and list its files

> _[tool: Bash]_ List project files and print all source files

I've read all three chapters and the semester code. Now I'm putting it all together into one plan for us to discuss.

> _[tool: Write]_ C:\Users\Sadak\.claude\projects\C--Users-Sadak-Desktop-web-service-project\memory\user-decision-maker-qa.md

> _[tool: Bash]_ Add memory index entry

I read all four inputs: the project description, all three chapters (about 110 slides) and the classroom code. Here is my understanding, then my suggestions, then the decisions that are yours to make.

---

## 1. What the professor actually wants (my reading)

**"50 grams → 3 kilograms"** means he taught you a small base and wants to see how much you build on it. The grade depends on the gap between the course and your project. He says it outright: *"What did you add compared to the basic course material?"*

**Everything you have to deliver** (deadline **January 15**, so about 4 weeks from now):

| # | Deliverable | Notes |
|---|---|---|
| 1 | Class diagram | The model of the system |
| 2 | Backend (the API) | Your main work |
| 3 | Frontend | He wants a *creative* design |
| 4 | Security: OAuth 2.0 + 2FA | Both are required |
| 5 | **Live** deployment, for free | Running only on your machine is not enough |
| 6 | GitHub repo + README + docs | "Don't forget the documentation" |
| 7 | MCP server *(bonus)* | Extra marks |
| 8 | LaTeX report, max 10 pages | Cover page, sections only, **features table comparing your API with others**, conclusion with releases 1–4 |
| 9 | 5–7 min presentation | Slides hold 30% of the content, your speech 70%. Go from general to specific. Include business/marketing |
| 10 | 5-min screen recording | Features and endpoints (Insomnia/frontend), no code |
| 11 | **AI conversation log** | ⚠️ This conversation will be part of it. Keep everything |

**Three remarks in your notes that matter a lot:**
- *"The API is a way to collect the DB."* The API must not depend on a dataset you already have. Users fill the database through the API. That is the "read-write web" idea from Chapter 1, where users produce and consume data, so you can cite your own course for it.
- *"Extensions are allowed (external APIs)."* That is the **API Mashup** idea from Chapter 1. Name it that way in the report.
- *"This is release 0."* He wants it presented as the start of a startup.

⚠️ **ProgrammableWeb shut down in 2023.** He told you to check it, so in the report say it is closed and that you checked its successors: RapidAPI Hub, the Postman API Network, APIs.guru and the GitHub `public-apis` list. That shows you did the work and knew the source was gone.

## 2. What the classroom code is

It's a **Flask + flask-smorest + Marshmallow + SQLAlchemy** API with Swagger UI and a Dockerfile. The database is SQLite by default, or `DATABASE_URL`. It has two resources (Student 1—N Report) with basic CRUD. It has **no** authentication, pagination, tests, migrations or deployment.

I also found two real bugs, which are worth knowing for Q&A ("what did you improve?"):
- `StudentSchema` declares `items`, but the relationship is called `reports`, so a student's reports never appear in the response.
- `PUT /report/<id>` on a report that doesn't exist builds the record without a `student_id`, so the insert crashes.

## 3. My main strategic suggestion: use the whole course as a checklist

Most students will build CRUD with a login. You can stand out by applying **every concept the professor taught**, visibly, so each one turns into a strong Q&A answer:

| Course concept | How it shows up in the project |
|---|---|
| Ch1: Web 2.0 / read-write web | Alumni create the data themselves; the network grows by invitation |
| Ch1: API mashup | GitHub API, a map/geocoding API, email API, an AI model |
| Ch1: XML and JSON | **Content negotiation**: the same endpoint returns JSON or XML depending on the `Accept` header |
| Ch2: REST principles | Proper URIs, correct verbs and status codes, idempotency |
| Ch2: HATEOAS ("hypermedia as the engine of application state") | Responses include `_links`. Almost nobody implements this |
| Ch2: Stateless | JWT, with no server sessions |
| Ch3: OAuth 2.0 Authorization Code grant + OIDC + ID token | "Sign in with LinkedIn/Google" |
| Ch3: Access and refresh tokens, JWT | Your own short-lived access token plus a refresh token |
| Ch3: 2FA | TOTP (Google Authenticator) or email code |
| Ch3: Authorization / roles | Member, moderator and admin roles |
| Ch3: API keys | Third-party developers get keys, so it becomes a real public API |
| Ch3: **HMAC** | Signed webhooks for partners (e.g. a "new job posted" event) |

On top of that come the "+" items: Docker (already done), PostgreSQL, migrations, rate limiting, pagination and filtering, automated tests with CI, MCP, and AI features.

## 4. The idea: scoping "alumni network"

You said it shouldn't belong to one company or one university. Here are three options:

**A. "Alumni-as-a-Service" (multi-tenant API)** ⭐ *my recommendation*
Any small community can start its own alumni network through the API: a student club (IEEE, Enactus, AIESEC), a bootcamp, an NGO, a high school class, a scholarship program or an exchange cohort. Each one is a separate **Community** with its own members, cohorts, mentorships, opportunities and events.
- *Why it's original:* the existing tools are paid closed SaaS platforms built for big universities (Hivebrite, Graduway/Gravyty, Almabase, PeopleGrove), and LinkedIn's API is partner-only. None of them is a free, open API for small communities. That gives you your features table.
- *Business angle:* freemium (small communities free, paid analytics or white-label), selling API access, and sponsored job posts.

**B. Alumni of *experiences*, not institutions.** For example, everyone who did a given internship program, hackathon or volunteering trip. It's more niche and youthful, but harder to defend as a business.

**C. Diaspora / mentorship-first.** Connecting alumni abroad with current students for mentoring. A strong story, but it's really a feature, and it fits inside A.

Option A can include C as a flagship feature: AI-based mentor matching.

**Candidate features for release 0** (we'll cut this list down together):
- Communities and cohorts; joining by invite code or by **vouching** (two existing members confirm you). This is the "API collects the DB" story and also verifies people.
- Member profiles with a career timeline ("where are they now")
- **Mentorship**: request, accept, sessions; AI matching based on skills and goals
- **Opportunities board**: jobs and internships posted by alumni, with referrals
- Events with RSVP and an `.ics` calendar export
- An alumni **world map** (geocoding mashup) and community stats
- Optional pull of public GitHub repos for tech profiles

## 5. Proposed tech stack (the choices are yours)

| Layer | My suggestion | Alternative | Why |
|---|---|---|---|
| Backend | **Flask-smorest** (keep the course stack) | FastAPI | Shows clear progress from the classroom code, and you already know it |
| Database | **PostgreSQL** (Neon or Supabase free tier) + Alembic migrations | MongoDB | The data is very relational: members ↔ communities ↔ mentorships |
| Auth | Authlib (OAuth2/OIDC with LinkedIn + Google), flask-jwt-extended, pyotp (TOTP) | Auth0/Clerk (hosted) | Building it yourself is much easier to defend in Q&A |
| Frontend | React + Vite + Tailwind | Next.js, or plain HTML | A creative design is expected |
| Hosting | Backend on Render or Google Cloud Run (reuses your Dockerfile); frontend on Vercel or Netlify | Railway, Koyeb | ⚠️ I'll check the current free-tier terms before we commit |
| Docs | Swagger UI (already there), README, an Insomnia collection | — | |
| AI | An LLM API for matching and profile summaries | Local embeddings | Has to be justified in the presentation |
| Bonus | **MCP server** (Python SDK), e.g. "find me a data-science mentor in Paris" | — | Takes about 1–2 days |

## 6. Questions for you

1. **Scope:** A, B or C? Is there a specific community you'd like to use as the pilot (a club you belong to, for example)? A real pilot makes the motivation section much stronger.
2. **Team:** are you working alone or in a group? That decides how many features we can take on.
3. **Your skills:** how comfortable are you with Python and with JavaScript/React? I'll do the building, but you have to defend it, so the stack should be one you can explain.
4. **Backend framework:** stay on Flask-smorest for continuity, or move to FastAPI as part of what you add?
5. **2FA method:** TOTP app (more secure, the classic choice) or an email one-time code (simpler for users)? We could also support both.
6. **OAuth provider:** LinkedIn (fits alumni well), Google, GitHub, or several?
7. **Hosting constraints:** can you add a credit card for free tiers that ask for one (Cloud Run does), or must everything need no card at all?
8. **MCP bonus:** do we go for it?
9. **Language:** will the report and presentation be in English or French?
10. **Name and branding:** any ideas? I can suggest some once the scope is fixed.
11. **Accounts:** do you have GitHub and Overleaf accounts ready?
12. **The professor:** did he say anything in class about how he grades, or what he disliked in earlier years' projects?

Answer whichever you can, and we'll narrow the plan down until it's fully settled before we write any code.

---

## 🧑 Student

Alumni-as-a-Service (A)

---

## 🤖 Claude

> _[tool: Write]_ C:\Users\Sadak\.claude\projects\C--Users-Sadak-Desktop-web-service-project\memory\project-scope-alumni-as-a-service.md

> _[tool: Bash]_ Add scope decision to memory index

Good choice. Option A gives us the strongest story for originality, for the comparison table and for the startup pitch. Here is a deeper pass on it so we can lock the scope.

## 1. One-sentence pitch (for the Motivation section)

> *Big universities pay thousands for alumni platforms. The thousands of small communities (student clubs, bootcamps, NGOs, high schools, scholarship programs) have nothing but a dead WhatsApp group. **[Name]** is a free, open API that lets any community start its alumni network in minutes, and lets alumni, the community's website and even AI agents plug into it.*

## 2. Who uses the API (the "three consumers" story)

This gives a strong answer to "why an API and not just a website?":
1. **Our own frontend.** Alumni and community admins use the web app.
2. **The communities' own websites and tools.** A club can show "our latest job offers" on its site using an **API key**, and get notified through **HMAC-signed webhooks**.
3. **AI agents through MCP.** For example: "Find me a mentor in data science from the Enactus network." This is the bonus, and it's very "fresh and youthful".

## 3. Key design decisions (with my recommendations)

**a) One global account, many memberships.** A person has one `User` account and can belong to several communities, say their high school, their club and their bootcamp. Membership is the link between them. That opens the door to cross-community features in later releases.

**b) How communities are kept separate (multi-tenancy).** All communities share one database, and each row carries a `community_id`. The alternative is a separate schema or database per community, which is overkill for us. I'd justify it as simpler, cheaper on free hosting and the standard SaaS approach, and the professor may well ask about it.

**c) How the database "collects itself."** No pre-loaded data:
- Someone creates a community and becomes its owner.
- They invite members with an **invite code or link**.
- Anyone else who asks to join must be **vouched for** by 2 verified members, or approved by an admin.
That growth by trust is the Web 2.0 "read-write" idea from Chapter 1, and it also handles verification, so fake alumni can't get in.

## 4. Draft domain model (a first sketch of the class diagram)

| Entity | Key fields | Relations |
|---|---|---|
| **User** | email, name, avatar, 2fa_enabled, totp_secret | 1–N OAuthIdentity, 1–N Membership, 1–N Experience |
| OAuthIdentity | provider (google/linkedin/github), subject_id | N–1 User |
| **Community** | name, slug, type (club/bootcamp/school/NGO…), description, logo, visibility (public/private) | 1–N Membership, 1–N Cohort |
| **Membership** ⭐ | role (owner/admin/member), status (pending/verified/suspended), joined_at | User ↔ Community, N–1 Cohort |
| Cohort | label ("Class of 2022"), year | N–1 Community |
| Invitation | code, email, expires_at, uses | N–1 Community |
| Vouch | voucher → candidate | Membership ↔ Membership |
| Experience | title, organization, location, start/end, skills | N–1 User ("where are they now") |
| Skill | name | N–N User |
| **Mentorship** | mentor, mentee, topic, status (requested/accepted/done) | within one Community |
| **Opportunity** | type (job/internship/freelance), title, company, location, deadline | posted by a Member, in a Community |
| Event + RSVP | title, date, place/online link | Community; RSVP links User ↔ Event |
| ApiKey | hashed key, scopes, community | for third-party developers |
| Webhook | url, secret, subscribed events | HMAC-signed |

This also gives a nice **evolution story** for the presentation: *Student 1–N Report* (week 1) → *User N–N Community, through Membership*. The classroom diagram grows into the real one.

## 5. Release plan (for the roadmap slide and the report's conclusion)

| Release | Content |
|---|---|
| **R0 (what you submit)** | Communities, invitations and vouching, profiles and career timeline, mentorship with AI matching, opportunities board, events and RSVP with calendar export, alumni world map, OAuth + JWT + 2FA, API keys, webhooks, JSON/XML, HATEOAS, MCP server |
| R1 | Messaging, notifications, LinkedIn profile import |
| R2 | Analytics dashboard for community admins (the **paid tier**), white-label branding |
| R3 | Mobile app, fundraising and donations (Stripe) |
| R4 | Cross-community talent marketplace for recruiters (the **B2B revenue** engine) |

**Business model:** free for small communities, paid tiers for analytics, white-label and higher API limits, plus paid recruiter access later. That's the classic API-economy freemium model, and it links to Chapter 1's "Features of an API: helps you plan a business model."

⚠️ Release 0 as listed is ambitious for 4 weeks. If you're working alone, I'd make **events, the world map and webhooks optional** and cut them first if we run short.

## 6. Comparison-table candidates (I'll research them properly later)

Hivebrite, Graduway/Gravyty, Almabase, PeopleGrove, Fraternity/Vocal, LinkedIn Groups, Discord or WhatsApp communities, and Meetup's API. Columns could include open API, free tier, multi-community account, vouching, AI mentor matching, MCP and webhooks.

## 7. Questions I still need answered

1. **Team:** alone or in a group?
2. **Your level** in Python and in JavaScript/React?
3. **Backend:** stay on **Flask-smorest** (my recommendation: it shows continuity with the course and you know it) or move to FastAPI?
4. **2FA:** TOTP authenticator app (my recommendation), email code, or both?
5. **OAuth providers:** Google, LinkedIn, GitHub? (I'd suggest Google + LinkedIn.)
6. **Hosting:** can you add a credit card to a free tier that asks for one, or must everything work without a card?
7. **MCP bonus:** yes or no? (I recommend yes.)
8. **Report and presentation language:** English or French?
9. **Pilot community:** is there a real club or program you belong to that we could use as the demo community? Real names in the demo make a big difference.
10. **Name:** do you have one in mind, or should I propose a list?

---

## 🧑 Student

1) alone 
2) medium 
3)use REST API as the chapter mentions don't move to FastAPI, you may stay on Flask-smorest if it's the most appropriate
4) explain further so I can choose (which one is more applicable and simpler) 
5) explain further so I can choose (which one is more applicable and simpler) 
6)without a card
7) I would love to but I don't have the technical background to defend it, no MCP no Agentic AI
8)english
9)not exactly but suggest some 
10) Tunis Business School (TBS), INSAT those are the ones I have in mind but you can suggest other names

---

## 🤖 Claude

> _[tool: Edit]_ C:\Users\Sadak\.claude\projects\C--Users-Sadak-Desktop-web-service-project\memory\project-scope-alumni-as-a-service.md

Noted: you're working alone, staying on Flask-smorest, using no credit card, dropping MCP, and writing everything in English. Below are the explanations you asked for, then the last few choices.

---

## A quick Q&A trap on point 3

FastAPI **is also a REST framework**. REST is an architectural style (Chapter 2, from Fielding's thesis), not a library. Flask-smorest and FastAPI both build REST APIs. If the jury asks *"why Flask-smorest?"*, the right answer is:

> *"It's the stack we built on during the semester, so my project is a direct evolution of the course work. It generates OpenAPI/Swagger documentation automatically, and Marshmallow validates every input."*

Don't say "because FastAPI isn't REST." So yes, we stay on **Flask-smorest**. It's the right choice.

---

## Point 4: which second factor?

How login works in our project, using Chapter 3's *know / have / are* slide:
- **Factor 1** is the OAuth login with Google or LinkedIn. The user proves *something they know* (their password), checked by the provider.
- **Factor 2** is what you're choosing now.

### Option 1: Authenticator app (TOTP) ⭐ recommended
- **How it works:** the first time, the user scans a QR code with Google Authenticator or Microsoft Authenticator. The app and our server now share a secret. Every 30 seconds both compute the same 6-digit code from that secret and the current time. At login, the user types the code and we check that it matches.
- **Factor type:** *something you have* (the phone). It's a real second factor.
- **Course link:** the code is computed with **HMAC-SHA1** (RFC 6238), the HMAC concept from Chapter 3.
- **Pros:** no outside service, fully free, works offline, never ends up in a spam folder, and it's the standard used by GitHub, Google and banks.
- **Cons:** the user needs the app installed, and we must give **backup codes** in case the phone is lost.
- **Effort:** small, a Python library called `pyotp` plus a QR-code generator.

### Option 2: Code sent by email
- **How it works:** after OAuth login, the server generates a random 6-digit code, emails it, and the code expires after 5 minutes.
- **Pros:** the user doesn't need to install anything.
- **Cons:**
  - We depend on a free email service with limits and setup work. The code might land in spam **during your live demo**.
  - ⚠️ The big weakness: if the user signs in with Google and the code goes to their Gmail, both "factors" are the same Google account. Anyone who steals that account gets both. A sharp juror could catch this.

**Verdict:** TOTP is both **simpler to build** (no email service) and **easier to defend** (it's a real second factor, and it reuses HMAC from the course). For the demo, you show your phone on camera.

---

## Point 5: which OAuth provider?

| | **Google** ⭐ | **LinkedIn** | **GitHub** |
|---|---|---|---|
| Fits an alumni network | Neutral | ⭐ Perfect (professional) | Weak (developers only) |
| Setup difficulty | Easy (Google Cloud console, free, no card for this) | Medium (you must create a LinkedIn company page and attach the app to it) | Very easy |
| Standard | **OAuth 2.0 + OpenID Connect**: returns an **ID token**, exactly as in Chapter 3 | OAuth 2.0 + OpenID Connect | OAuth 2.0 only, no ID token |
| Data we get | Name, email, photo | Name, email, photo (**not** the career history: LinkedIn keeps that for paid partners) | Username, email, public repos |
| Who has an account | Everyone | Most students and graduates | Developers only |

**My recommendation:** **Google** as the main provider, because it's the easiest and it demonstrates the full Chapter 3 flow (authorization code, access token, ID token). Add **LinkedIn as a second button** if we have time, because it fits the theme. That also gives you a good Q&A point: *"LinkedIn doesn't share career data through its public API, which is exactly why my API exists."*

**Testing in Insomnia:** Insomnia has a built-in "OAuth 2.0" authentication mode, so you can show the real flow in your recording.

**What happens after OAuth:** Google proves who the user is. Our API then issues **its own** short-lived **JWT access token** and a **refresh token**, also straight from Chapter 3. So the demo shows OAuth, OIDC, JWT, refresh tokens and TOTP, which covers the whole chapter.

---

## Point 6: hosting with no credit card

This is what I know; **I'll double-check the current terms before we start building**, because free tiers change often.

| Piece | Service | Notes |
|---|---|---|
| Backend (Docker) | **Render**, free web service | Runs your Dockerfile. ⚠️ It sleeps after about 15 minutes idle and takes about 50 seconds to wake up. Fix: open it a minute before the demo, or use a free "pinger" service |
| Database | **Neon**, free PostgreSQL | No card, and it doesn't expire. (Render's own free database expires after 30 days, which is too risky before grading) |
| Frontend | **Vercel** or **Netlify** | Free, no card |
| Excluded | Google Cloud Run, Fly.io (need a card); PythonAnywhere free (blocks calls to external APIs, which breaks OAuth and the mashups) | |

---

## Point 7: no MCP, and AI more generally

That's fine; we'll mention MCP / AI-agent access only as a **future release** in the roadmap. Related to that, I'd also **replace "AI mentor matching" with a transparent matching score**: a simple formula based on shared skills, the same industry and the same city, e.g. *"87% match: 4 shared skills + same city."* It's easy to explain line by line in Q&A, needs no AI service, and costs nothing. "AI matching" then goes into release 2 of the roadmap.

---

## Points 9 and 10: demo communities and the product name

**About TBS and INSAT:** I suspect you read question 10 as asking which institutions to use. They work well as **demo communities**, but the **product name** has to be our own brand. Also, since the whole idea is that it is *not* a university's network, the demo should show **different kinds of communities**, because that diversity *is* the multi-tenancy demonstration.

Suggested demo communities:
1. **A university club:** e.g. "INSAT Robotics Club Alumni" or "TBS Business Analytics Club Alumni"
2. **A bootcamp:** e.g. "Tunis Code Bootcamp – all cohorts"
3. **An NGO / volunteering program:** e.g. "Green Volunteers Tunisia"
4. **A high school class:** e.g. "Lycée Pilote Ariana – Class of 2021"

⚠️ To be safe, I'd use **realistic but fictional** names, or keep TBS and INSAT only as the *schools* the clubs belong to. That avoids looking as if an official organization endorses the project. One user (you) belonging to two of these communities shows the "one account, many memberships" design live.

**Product name ideas** (I'll check none is already taken before we commit):
- **Alumnest**: alumni + nest, "where your alumni come home"
- **Homecoming**: an American tradition, friendly
- **Circle Back**: youthful, slightly playful
- **Reunio**: short and brandable
- **Roots**: "stay connected to where you started"
- **Kinship API**: about community and belonging

---

## Your remaining decisions

1. **2FA:** TOTP authenticator app (my recommendation) or email code?
2. **OAuth:** Google only, or Google now plus LinkedIn as a stretch goal?
3. **Matching:** transparent skill-based score in release 0 and AI later, as I suggest?
4. **Demo communities:** fictional, or real club names?
5. **Product name:** pick one from the list, or tell me what direction you like.

Once these are settled, I'll write the full plan as a single document: final scope, class diagram, endpoint list, architecture, a week-by-week timeline and the deliverables checklist. You approve it before any code gets written.

---

## 🧑 Student

1)TOTP authenticator app 
2)Google Only
3) yes 
4) you can merge between fictional and real names, the ones you sugeested are good


Suggested demo communities:

1. A university club: e.g. "INSAT Robotics Club Alumni" or "TBS Business Analytics Club Alumni"
2. A bootcamp: e.g. "Tunis Code Bootcamp – all cohorts"
3. An NGO / volunteering program: e.g. "Green Volunteers Tunisia"
4. A high school class: e.g. "Lycée Pilote Ariana – Class of 2021"


5) suggest more names

---

## 🤖 Claude

> _[tool: Edit]_ C:\Users\Sadak\.claude\projects\C--Users-Sadak-Desktop-web-service-project\memory\project-scope-alumni-as-a-service.md

All four decisions are recorded: **TOTP**, **Google only**, a **transparent matching score**, and **mixed real and fictional demo communities**. That leaves the name.

## More product name ideas

What makes a good name here: it's short, easy to say in a pitch, sounds like a startup rather than a university office, and suggests *coming back* or *staying connected*.

**About coming home or reconnecting**
- **Homecoming**: the classic alumni event; warm and instantly understood
- **Rebound**: "bounce back to your people"; sporty and youthful
- **Boomerang**: you always come back; easy to make a logo from
- **Circle Back**: slightly playful, a business expression too
- **Throwback**: Gen-Z flavour ("#TBT"); fun on social media

**About roots and belonging**
- **Roots**: "stay connected to where you started"
- **Alumnest**: alumni + nest; one word, unique, works well for a domain name
- **Kinship**: community and belonging; sounds premium
- **Tribe**: short and youthful (but very common)

**About the product (sounds like an API or SaaS)**
- **AlumniKit**: "everything a community needs to run its alumni network"
- **Alumnify**: verb-like ("alumnify your club"), Spotify/Shopify style
- **Alumio**: short and brandable
- **Gradlink**: graduates + link; very clear

**With a Tunisian or Mediterranean touch** (a good story for the motivation section)
- **Rja3**: Tunisian *"come back"* (رجع); memorable locally, but hard for foreigners to say
- **Jasmine Network**: the jasmine is Tunisia's symbol; elegant
- **Sbe7**: *"morning / a fresh start"*; youthful, but the spelling is a challenge
- **Medina**: the old town where everyone meets; nice "gathering place" metaphor

## My top 3

1. **Alumnest**: unique and easy to brand. The tagline writes itself: *"Every community deserves a nest."*
2. **Boomerang**: memorable, has an easy logo, and you can pitch it as *"Alumni always come back."*
3. **Homecoming**: the most instantly understood, but more generic, so harder to protect as a brand.

Pick one, or give me a shortlist of 2–3, and I'll check that none of them is already an existing alumni API or product, since that matters for the "doesn't already exist" requirement. After that I'll write the full plan document for your approval.

Which name do you want to go with?

---

## 🧑 Student

Alumnest

---

## 🤖 Claude

> _[tool: ToolSearch]_ select:WebSearch

> _[tool: WebSearch]_ Alumnest alumni platform

> _[tool: WebSearch]_ "Alumnest" app OR API OR startup

> _[tool: WebSearch]_ Render free web service limits spin down credit card required 2026

> _[tool: WebSearch]_ Neon Postgres free plan limits no credit card 2026

> _[tool: WebSearch]_ "Nestwork" app alumni OR community platform

> _[tool: WebSearch]_ "Boomerang" alumni network platform

I ran the availability check, and there's a problem with the name. I'm stopping here before writing the plan, because the name appears everywhere in it.

## ⚠️ "Alumnest" is already taken, in the same field

A company directory lists an **Alumnest** that is a *"mobile communication platform for universities to engage and connect with their students and alumni"*. It was founded in 2014 in Montreal and came out of an Oxford University incubator ([village.ai profile](https://village.ai/company/alumnest)). I couldn't find a live website for it, so it may be inactive. But if a juror googles the name, the first thing they'll find is *another alumni platform called Alumnest*. That hurts us on the one requirement the professor stresses most: *"your API must not already exist elsewhere."*

I also checked the runner-up: **Boomerang** is taken too. [Boomerangs.ai](https://g2.com/products/boomerangs-ai/reviews) is alumni-community software, and "boomerang" is a common term in corporate alumni tools.

## Alternatives that keep the "nest" idea

- **Nestwork** (nest + network): I found **no product** with this name ([search](https://apps.apple.com/app/id1634008031) returned only unrelated alumni apps). It keeps your "nest" idea and adds the networking meaning. Tagline: *"Every community deserves a Nestwork."* This is my recommendation.
- **Alumnest by another spelling** (e.g. "AlumNest.io"): technically different, but it still collides when someone searches. Not recommended.
- **Keep Alumnest anyway.** You could argue the other one is a dead 2014 mobile app and not an open API. It's defensible, but it's an avoidable fight in Q&A.

## Good news: hosting with no card is confirmed

- **Render** (backend): free web services need **no credit card**. They sleep after **15 minutes** without traffic and take **about 1 minute** to wake, and the free tier includes 750 free hours a month ([Render docs](https://render.com/docs/free), [Render free tiers article](https://render.com/articles/platforms-with-a-real-free-tier-for-developers-in-2026)). Render's own free Postgres **expires**, so we won't use it.
- **Neon** (database): the free plan includes **1 GB per project** and pauses after 5 minutes idle, with no overage charges ([Neon free plan limits](https://neon.com/faqs/free-plan-limits-and-quotas), [Neon pricing](https://neon.com/pricing)). 1 GB is far more than our demo needs. One Neon page says no card is required; I'll confirm that when you sign up.
- **Vercel/Netlify** (frontend): free, as planned.

Plan for the cold start: open the site a minute before the demo, or schedule a free ping every 10 minutes.

As soon as you pick the name, I'll write the full plan document: scope, class diagram, endpoints, architecture, timeline and deliverables checklist.

Do you want to go with **Nestwork**, keep **Alumnest** despite the conflict, or try another name?

Sources:
- [village.ai: Alumnest company profile](https://village.ai/company/alumnest)
- [G2: Boomerangs.ai](https://g2.com/products/boomerangs-ai/reviews)
- [Render: Deploy for Free](https://render.com/docs/free)
- [Render: Platforms with a real free tier in 2026](https://render.com/articles/platforms-with-a-real-free-tier-for-developers-in-2026)
- [Neon: Free plan limits](https://neon.com/faqs/free-plan-limits-and-quotas)
- [Neon: Pricing](https://neon.com/pricing)

---

## 🧑 Student

Nestwork

---

## 🤖 Claude

> _[tool: Edit]_ C:\Users\Sadak\.claude\projects\C--Users-Sadak-Desktop-web-service-project\memory\project-scope-alumni-as-a-service.md

> _[tool: Write]_ C:\Users\Sadak\Desktop\web service project\NESTWORK_PLAN.md

I wrote the full plan for **Nestwork** to [NESTWORK_PLAN.md](NESTWORK_PLAN.md). Nothing gets built until you approve it.

What it contains:

- **Sections 0–3:** your decisions with a one-line reason for each, the motivation story, exactly what is in and out of release 0, and who is allowed to do what.
- **Section 4:** a first class diagram, with User, Community and Membership at the centre and 15 classes in total. It also gives the story of how week 1's Student–Report diagram grew into this one.
- **Section 5:** about 50 REST endpoints. Each design rule is tied to a chapter, for example XML/JSON, HATEOAS and idempotent `PUT` for RSVP.
- **Sections 6–7:** the step-by-step login flow (Google, then our own tokens, then the authenticator code), plus API keys, signed webhooks and the mentor score formula.
- **Sections 8–11:** the outside services we call (all free), the tech stack and architecture, how the repo is laid out, the frontend pages, and the demo communities.
- **Sections 12–17:** the day-by-day timeline, the checklist of everything to hand in, an outline for the report and the presentation, the roadmap and business model, the accounts you need to create, risks, and 15 likely Q&A questions.

Two ideas in the plan worth reading closely:

1. **The first commit in the Git repo is the classroom code, unchanged.** Every later commit shows what you added on top, so the history itself shows the "50 g → 3 kg" growth the professor asked for.
2. **Hosting goes live on day 1.** The riskiest part, putting it online, is tested first rather than the night before the deadline.

Go through the plan, especially sections 2, 4 and 12, and tell me anything to add, cut or change. If you approve it as it stands, the first step is the setup: I check what's installed on your machine and you create the accounts listed in section 15.

Do you approve the plan, or do you want changes first?

---

## 🧑 Student

the plan is approved for now everything is fine, 
now prepare for me the NESTWORK_PLAN.md and an md file of this conversation ready to download because I'm moving to the computer I'll present on, so that if anything needs to be installed we'll do the work only once on the computer of the presentation

---

## 🤖 Claude

> _[tool: ToolSearch]_ select:mcp__ccd_session_mgmt__export_transcript

> _[tool: export_transcript]_
