# GoaJobs Platform — Feature Guide

*A plain-language guide for clients, evaluators, and end users.*
*No technical background required.*

**Version:** 0.1.0 (Proof of Concept) · **Last updated:** 2026-05-31

---

## 1. What is GoaJobs?

GoaJobs is a single website that **collects government job postings from across
Goa and shows them all in one place.** Today, a job seeker has to visit many
different government websites (CBES, GPSC, GSSC, NHM, and more), each with a
different layout, to find openings. GoaJobs gathers them automatically and
presents them in one clean, modern, searchable interface.

Think of it as a **"one window" for every Goa government job** — kept up to date
automatically, with tools to filter exactly the jobs you care about.

---

## 2. Who is it for?

| Audience | What they get |
|----------|---------------|
| **Job seekers** | One place to discover every government opening, filtered by their education and interests. |
| **The business (you)** | A scalable, monetizable platform with usage dashboards and AI-readiness built in. |
| **Administrators** | Visibility into what data was collected, when, and from where. |

---

## 3. The three main screens

The app has a simple left-hand menu with three sections.

### 🟦 Jobs (the home page)
This is where job seekers spend their time.

- **Browse** all current openings as easy-to-scan cards.
- **Search** by typing any keyword (e.g. "engineer", "nurse", "clerk").
- **Filter** by:
  - **Department** — e.g. Health, Education, Police, Revenue.
  - **Category** — e.g. Technical, Medical, Clerical, Teaching.
  - **Education level** — e.g. 10th, 12th, Graduate, Post Graduate.
  - **Job type** — e.g. Regular, Contract, Deputation.
  - **Source** — which official portal it came from.
- **See deadlines at a glance** — jobs closing soon are highlighted; expired
  jobs are clearly marked.
- **Click any job** to open a detailed view with the full description, required
  qualifications, number of vacancies, and a **direct link to the official
  government posting** so the user can apply on the source site.

### 📊 Dashboard (insights & monitoring)
A control-room view of how the platform is performing.

- **Key numbers** at the top: total jobs, active jobs, how many times the system
  has refreshed its data, and how many AI tokens have been used.
- **Visual charts**:
  - Jobs grouped by **department**.
  - Jobs grouped by **source portal**.
  - **Jobs added over time**.
  - Jobs grouped by **type** (regular/contract/etc.).
- **Recent data-refresh history** — a table showing each automatic collection
  run, what it found, and whether it succeeded.
- The dashboard **updates itself every 30 seconds**, so it always reflects the
  latest state.

### ⚙️ Settings (configuration)
Where the platform is configured.

- **AI provider keys** — connect the platform to AI services (OpenAI, Anthropic
  Claude, Groq, or a local Ollama model). Keys are entered here and stored
  securely-masked, so they're never shown in full again.
- **Scraping configuration** — see how often data refreshes and which sources
  are being monitored.

> The AI keys are stored ready for the upcoming **AI-powered search and
> assistant** features. You can add them now; they'll be used automatically when
> those features go live.

---

## 4. How the data stays current

- The platform **automatically checks the government portals every 24 hours**
  and pulls in any new postings.
- It is smart enough to **avoid duplicates** — the same job is never shown twice.
- It automatically **figures out the department, required education, and job
  type** for each posting.
- There is also a **"Refresh Data" button** so an administrator can pull the
  latest postings on demand at any time, without waiting for the daily cycle.

> **Why 24 hours?** Government postings don't change minute-to-minute, so a daily
> refresh keeps the data fresh while keeping running costs low. This interval is
> configurable.

---

## 5. What's ready today vs. coming next

### ✅ Available now (v0.1.0 POC)
- Full job browsing, search, and filtering.
- Automatic daily data collection from CBES, GSSC, and NHM, plus seed data
  from GPSC.
- Insights dashboard with live charts and refresh history.
- Settings page with AI provider key management.
- Modern, responsive interface that works on desktop and mobile browsers.

### 🔜 On the roadmap
- **User accounts** with saved searches and **job alerts** (email / WhatsApp).
- **AI-powered search** — ask in plain language ("entry-level health jobs for a
  12th-pass candidate") and get the right results.
- **AI assistant** to answer questions about eligibility and how to apply.
- **Subscription tiers** for monetization (free + paid plans).
- Coverage of **every** Goa government portal with more robust collection.

---

## 6. Design philosophy

The interface is intentionally built to feel like a **modern, professional
product** — clean layout, clear typography, and a calm colour scheme — rather
than a traditional government website. The goal is that anyone can use it
immediately without instructions.

---

*For the technical design and how the system works internally, see
[TECHNICAL_ARCHITECTURE.md](TECHNICAL_ARCHITECTURE.md). For a full history of
changes, see [CHANGELOG.md](../CHANGELOG.md).*
