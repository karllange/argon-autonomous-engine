# 04: Tool Stack & Partner Link Reference Blueprint (Draft)

**Status:** Local draft — not published to GitHub Pages until Karl approves adding `funnel/stack.html` to `.github/workflows/deploy-funnel.yml`.  
**Target Web Asset:** `funnel/stack.html`  
**Shared Config Source:** `config.js` (`window.ARGON_CONFIG`)  
**Governance:** `PERSONAL_ZERO_PHI` (see `AGENTS.md`)

---

## 1. What This Asset Does (and Does Not Do)

**What `funnel/stack.html` does:**
- Provides a transparent, filterable reference page listing the tools used across the four workflow stages (**Research**, **Editor & Hosting**, **Automation & Email**, **Checkout & Scripts**).
- Displays a clear above-the-fold FTC disclosure distinguishing **Partner slot** links from **Direct** (non-affiliate) links.
- Keeps unconfigured partner slots (`TBD_AFFILIATE_URL_*`) safely guarded: clicking an unconfigured slot shows an inline notice with the vendor's official URL rather than navigating to a broken link.
- Reads `SUPPORT_EMAIL` and `leadWebhookUrl` exclusively from `config.js` (`window.ARGON_CONFIG`). No webhook URL or secret key is hardcoded inside `funnel/stack.html`.

**What `funnel/stack.html` does not do:**
- It is **not** copied to `gh-pages` by `.github/workflows/deploy-funnel.yml` today. Waitlist-only publishing stays intact until Karl decides to include it.
- It does **not** process payments, collect emails, or emit click telemetry when `config.js` `leadWebhookUrl` is blank (`""`).
- It does **not** invent conversion rates, income projections, or refund/guarantee terms.

---

## 2. Configuring Partner Links Safely

Open `funnel/stack.html` and locate `AFFILIATE_LINKS` inside the inline `<script>` block:

```javascript
var AFFILIATE_LINKS = {
  x_grok: {
    url: "TBD_AFFILIATE_URL_X_GROK",
    official_url: "https://x.ai/",
    is_placeholder: true
  },
  apify_scraper: {
    url: "TBD_AFFILIATE_URL_APIFY",
    official_url: "https://apify.com/",
    is_placeholder: true
  },
  cursor_ide: {
    url: "TBD_AFFILIATE_URL_CURSOR",
    official_url: "https://www.cursor.com/",
    is_placeholder: true
  },
  github_pages: {
    url: "https://pages.github.com/",
    official_url: "https://pages.github.com/",
    is_placeholder: false
  },
  n8n_automation: {
    url: "TBD_AFFILIATE_URL_N8N",
    official_url: "https://n8n.io/",
    is_placeholder: true
  },
  esp_nurture: {
    url: "TBD_AFFILIATE_URL_ESP",
    official_url: "https://kit.com/",
    is_placeholder: true
  },
  stripe_links: {
    url: "https://stripe.com/payments/payment-links",
    official_url: "https://stripe.com/payments/payment-links",
    is_placeholder: false
  },
  python_stdlib: {
    url: "https://www.python.org/",
    official_url: "https://www.python.org/",
    is_placeholder: false
  }
};
```

### Swap Checklist (Karl Approval Required Before Publishing)
1. Replace any `TBD_AFFILIATE_URL_*` string with your approved public referral URL and set `is_placeholder: false`.
2. Leave `is_placeholder: true` (or switch `linkKind` to `"Direct"` with the vendor's `official_url`) for any tool where you do not hold an active partner link.
3. Keep `rel="noopener noreferrer sponsored"` on active partner links (applied automatically by `funnel/stack.html` when `is_placeholder` is `false` and `linkKind === "Partner slot"`).
4. Never paste API keys, Stripe secret keys (`sk_live_` / `sk_test_` / `rk_`), or private webhook URLs into `funnel/stack.html`.

---

## 3. Optional Click Telemetry Contract

When `window.ARGON_CONFIG.leadWebhookUrl` in `config.js` is configured to a rotated, public-safe ingestion endpoint, clicking a tool link sends a non-blocking JSON `POST` payload:

```json
{
  "event": "tool_stack_click",
  "tool_id": "n8n_automation",
  "stage": "AUTOMATION",
  "timestamp": "2026-11-29T18:00:00.000Z",
  "utm_source": ""
}
```

- When `leadWebhookUrl` is `""`, no network request is sent.
- No personal email, name, or health data is included (`PERSONAL_ZERO_PHI`).

---

## 4. Publishing Gate & Verification

Because `funnel/stack.html` is a served HTML asset, publishing it requires Karl's explicit PR approval under `AGENTS.md` (Hybrid Auto-Merge Rule 2).

Before opening or approving a PR that publishes `funnel/stack.html`:
1. Run the repository check script:
   ```bash
   python controller/verify_repo.py
   ```
2. Preview locally from the repo root so `../config.js` resolves:
   ```bash
   python -m http.server 8000
   ```
   Open `http://localhost:8000/funnel/stack.html` and confirm filters, FTC disclosure, support email binding, and placeholder notices work with zero console errors.
3. Only if Karl wants `stack.html` publicly hosted on GitHub Pages, add `cp -f funnel/stack.html "$STAGE/funnel/stack.html"` (and optionally root `stack.html`) to `.github/workflows/deploy-funnel.yml` in a gated PR.
