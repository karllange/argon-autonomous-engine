# Agent workflow

Four agents share this repo: Google Antigravity (lead repo execution), Gemini, Cursor Composer, and Claude. Read `AI_HANDOFF.md` at the start of every session. Update it before the session ends.

## Master Project Blueprint Manager (Karl, Nov 1 2026; standardized Dec 16 2026)

Every agent that works in `argon-autonomous-engine` (Google Antigravity, Gemini, Cursor Composer, Claude) follows the same loop:

1. **Start of session:** read `AGENTS.md`, then `AI_HANDOFF.md`, before touching anything.
2. **During the session:** work only on an isolated branch (`antigravity/*`, `feat/*`, `fix/*`, `docs/*`, `cursor/*`; legacy `grok/*` branches are retired) and open a pull request targeting `master`. Never push directly to `master` or `gh-pages`. Never force-push.
3. **End of session:** update `AI_HANDOFF.md`: Completed Today (dated, with host tag `[Dell Windows]` or `[Mac Mini]`), Pending Tasks, the Next Immediate Micro-Step (tagged `[Phone-Friendly]` or `[Mac/PC Deep Build]`), and the Gemini Review Log when a review ran. Record facts only: what changed, which PR or commit, and what is still open.

## Agents

### Google Antigravity — Lead Repo Execution Agent

Leads repository maintenance, protocol and Agentic Web / GEO-First standardization, local verification, branch hygiene, and pull requests on `antigravity/*` branches. Never merges gated PRs without Karl's 1-tap approval.

Writes Section 0 and Section 1 of `AI_HANDOFF.md`.

### Gemini — Lead Architect & Conversion Strategist

Owns the blueprint, the architecture, the funnel and conversion strategy, and the task queue.

Writes Section 1 and Section 3 of `AI_HANDOFF.md`.

### Cursor Composer — Local Builder

Implements the blueprint on local branches (`cursor/*`, `feat/*`, `fix/*`). Does not invent a new offer or a new architecture.

Writes what was built into Section 1 of `AI_HANDOFF.md`.

### Claude — Technical Review & Content Partner

Assists with architecture review, copy compliance checks, documentation, and scoped fixes on isolated feature or docs branches.

Writes Section 0 and Section 1 of `AI_HANDOFF.md` when active.

*(Legacy Grok Bot audit history is preserved in Section 2 of `AI_HANDOFF.md`; `grok/*` branches are retired.)*

## Cross-Platform & Environment Conventions

- **Dell Windows (`[Dell Windows]`):** `C:\Development\argon-autonomous-engine` (PowerShell; in Windows PowerShell 5.1 avoid bash-only `&&`/`||` chaining—use `;` and check `$LASTEXITCODE` / `$?`).
- **Mac Mini (`[Mac Mini]`):** `~/Development/argon-autonomous-engine` (`zsh`).
- **OneDrive Ban:** Never store, clone, or run git repositories inside OneDrive-synced folders. Keep all active repos strictly under local `C:\Development\` (Windows) or `~/Development/` (macOS).
- **`PHI_Vault` Isolation:** Clinical or PHI-bearing materials belong strictly inside isolated, BAA-covered `PHI_Vault` storage outside this repository. Never copy, link, or reference `PHI_Vault` files in this public repo.
- **Environment Templates:** Keep `.env.example` as a placeholder-only reference (`LEAD_WEBHOOK_URL=` empty). `.env` and `.env.*` (except `.env.example`) are gitignored and never copied to GitHub Pages.

## Strict rules

### Zero-PHI / HIPAA boundary

No protected health information and no patient-identifiable data anywhere: the repo, commits, issues, pull requests, logs, test data, screenshots, or handoff notes.

Use placeholder data only.

If PHI is found: stop. Do not copy it. Flag only its location in `AI_HANDOFF.md`.

### Secrets

Never expose private API keys or Stripe secret keys.

Stripe secret keys (`sk_live_` / `sk_test_`) and restricted keys (`rk_`) must never go in the repo, the client code, commits, logs, or the handoff.

Only publishable keys and public Payment Links may appear client-side.

`config.js` in git must keep `leadWebhookUrl: ""` and zero `https://script.google.com/macros/s/` URLs. The GitHub Actions repository secret `LEAD_WEBHOOK_URL` is injected only into the ephemeral Pages artifact copy of `config.js`.

Secrets go in environment variables or a secret store.

If a secret is found: report the file path and recommend rotating it. Never paste the value.

### Branches

This repo's default branch is `master` (not `main`). Never push directly to `master`, `main`, or `gh-pages`. Never force-push.

All agents work only on isolated branches (`antigravity/*`, `feat/*`, `fix/*`, `docs/*`, `cursor/*`; legacy `grok/*` branches are retired) and open pull requests against `master`. Whether a PR waits for Karl is set in Hybrid Auto-Merge below.

## Hybrid Auto-Merge (set by Karl, Oct 31, 2026; updated Dec 16, 2026)

1. **Auto-merge permitted (no need to wait for Karl).** Once the `gemini-3.5-flash` compliance/quality review (`/home/box/tools/gemini_review.py`) passes and its fixes that follow Karl's copy rules are applied, the agent may open the PR, Squash & Merge it, and delete the branch itself, for any PR that ONLY touches: `/marketing/`, `kit-draft/`, `AI_HANDOFF.md`, `AGENTS.md`, or documentation/README files. After merging, send Karl a brief summary.
2. **Manual approval required (wait for Karl's 1-tap approval).** Any PR that changes live public HTML pages (`index.html`, `funnel/index.html`, `guides/*.html`, or any other served HTML), live CSS/JS, `config.js` (pricing, Stripe links, webhooks), `controller/`, `engine_state.json`, or `.github/workflows/` must stay open until Karl approves it. If a PR mixes allowed and gated files, the whole PR waits.
3. Unchanged: never push directly to `main`/`master`/`gh-pages`; always work on isolated branches (`antigravity/*`, `feat/*`, `fix/*`, `docs/*`, `cursor/*`). The copy rules below (no invented refund/guarantee policies, cellular structure/function language only, no stats/testimonials) still apply to everything auto-merged.

## Pre-Production PHI Lockout Gate (Final-Stage Security Gate)

- Non-BAA and cloud coding agents have repo access only during the architecture, UI, and synthetic-data phases of development.
- **HALT condition.** Before any clinical or local Gemma project moves from synthetic test data to live clinical or PHI integration, or connects to any `@physioworks.clinic` BAA endpoint, all non-BAA/cloud agents (including Antigravity, Gemini, Cursor Composer, Claude, and any legacy Grok access) must **stop work** and tell Karl to revoke non-BAA access or switch to a Fine-Grained Token that excludes that repo. No agent continues on that repo until Karl confirms the access change.
- **Zero-PHI, always.** No protected health information and no patient-identifiable data in the repo, commits, branches, issues, pull requests, logs, test fixtures, screenshots, or handoff notes. That includes names, dates of birth, contact details, record or claim numbers, referral documents, and diagnoses tied to a person. Use synthetic or placeholder data only.
- If PHI is found: stop. Do not copy it anywhere. Record only its location (file path or URL) in `AI_HANDOFF.md` and tell Karl.

## Secrets (all agents, in addition to the Stripe rule above)

- Never commit, paste, or log secrets: Stripe secret or restricted keys, `GEMINI_API_KEY`, GitHub or other access tokens, private keys, passwords, or webhook URLs.
- Secrets live in environment variables or a secret store, never in the repo or in `AI_HANDOFF.md`.
- If a secret is found, report the file path only and recommend rotating it. Never paste the value.

## gemini-3.5-flash API Audit

1. Save the PR diff to a file and run `python3 /home/box/tools/gemini_review.py <diff-file> gemini-3.5-flash`.
2. Apply only the fixes that follow Karl's rules in this file. Do not add prices, guarantees, refund terms, discounts, or claims because a reviewer suggested them. Those are Karl's decisions.
3. If the review flags a real compliance or safety issue that cannot be fixed within these rules, leave the PR open and tell Karl why.
4. Log the result in `AI_HANDOFF.md` (Gemini Review Log) as **"Gemini API Compliance Approved (gemini-3.5-flash)"** with the date, the PR, the verdict, what was applied, and what was skipped and why.

## Copy and identity rules

- Always "Karl Lange, PT". Never "Dr.".
- Realistic Solutions, Inc. Kitchen Table Tech pages are a free waitlist only and do not show a price or checkout button (do not add pricing, guarantees, or Stripe buttons).
- Keep `index.html` and `funnel/index.html` byte-for-byte identical.
- No treat, cure, diagnose, or prevent claims. Cellular structure/function language only when health topics come up. No invented stats or testimonials.
- Never invent refund, guarantee, trial, or risk-free policies. Those are Karl's decisions.
- No "pain" in section headers.
- This repo is **public**. GitHub Pages deploys from `master` via `.github/workflows/deploy-funnel.yml` (legacy `gh-pages` is not the active build source). Anything committed here can be read by anyone. Keep only `master` and `gh-pages` as long-lived branches.
- Hybrid Auto-Merge allowlist for this repo: `/marketing/`, `kit-draft/`, `AI_HANDOFF.md`, `AGENTS.md`, and documentation/README files. Served HTML (`index.html`, `funnel/`, `guides/`), `config.js`, `controller/`, `engine_state.json`, and `.github/workflows/` are gated.

### Clipboard

Every agent reads `AI_HANDOFF.md` at the start of a session and updates it at the end of every session, with the date, the agent, host tag (`[Dell Windows]` or `[Mac Mini]`), and what changed.
