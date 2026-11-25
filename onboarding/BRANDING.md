# Branding

For Phase 3 of [the runbook](../ONBOARDING.md). The template ships with placeholder
logos (a grey ring with "IS", and a box reading "YOUR LOGO HERE") and the original
company's colours as starter colours.

## Ask for

1. **The name** to show in the header, the browser tab and emails. The header has
   two parts: a company name ("Your Company" in the template) and an app name ("IS
   Dashboard").
2. **Logo files**, ideally a square mark (icon only) and a horizontal logo (icon and
   name), as PNG with a transparent background or SVG, in a dark and a light version.
3. **Brand colours** as hex codes: a main dark colour, a lighter accent, and a page
   background. A brand style guide has these.

## Logos: `web/brand/`

Replace each file with one of the **same name and size**. Nothing else needs
changing when the names stay the same.

| File | Size | Used for |
|---|---|---|
| `mark-sky.png` | 469 × 470 | the mark in the page header (sits on the dark header bar, so use the light version) |
| `mark-navy.png` | 469 × 470 | dark version of the mark |
| `mark-white.png` | 469 × 470 | white version of the mark |
| `login-logo.png` | 520 × 158 | the sign-in page |
| `logo-horizontal.png` | 1000 × 304 | full horizontal logo |
| `favicon.ico` | 16, 32, 48, 64 | browser tab icon |
| `favicon-16.png`, `favicon-32.png` | 16, 32 | browser tab icon |
| `apple-touch-icon.png` | 180 × 180 | phone home-screen icon |
| `icon-192.png`, `icon-512.png` | 192, 512 | app icons |

A short Python script with Pillow can produce every size from one source file.

## Name

| Where | What to change |
|---|---|
| `web/index.html` | `<title>`, the `brand-name` and `brand-app` spans in the header, the logo's `alt` text |
| `web/router.js` | `SITE` (the browser-tab title for each tab) |
| `src/isadash/api/common.py` | the app title, and the sign-in page (`_LOGIN_HTML`): title, logo `alt`, the email placeholder |
| `src/isadash/auth.py` | the sign-in code and invitation emails (subject, sender name, body) |
| `web/js/settings.js` | the email placeholder on the invite form |

Search the repository for `IS Dashboard`, `Your Company` and `example.com` to find
them all.

## Colours

| Where | What |
|---|---|
| `web/style.css`, the `:root` block at the top | the colour tokens: `--navy` (main dark), `--sky` (accent), `--cream` and `--bg` (background), `--accent`, `--thead` (table headers). Most of the page follows these. |
| `web/style.css`, further down | a few rules still use the dark colour's hex code directly (the schedule calendar, tooltips). Search for the old hex code and replace it. |
| `web/index.html` and `src/isadash/api/common.py` | `theme-color`, and the sign-in page's own inline styles |
| `web/js/core.js` `PALETTE`, `web/js/marketing.js` `MK_PAL` and `YEAR_PAL`, `web/js/revenue.js`, `web/js/home.js` | chart colours. The first colour in each list is the main brand colour; the rest are chosen to be told apart on a chart, so only change the first one or two. |

Starter colours in the template: dark `#1e3659`, accent `#97c3d8`, background
`#f3f1ee`, second chart colour `#6fa8c4`.

Keep the green / yellow / red used for goal bands and status. They carry meaning and
are not brand colours.

## Check

Run `python scripts/serve_sample.py` and look at:

- the header (mark and name), in a normal and a narrow window
- the browser tab icon and title
- a table header, a chart, and the schedule calendar
- the sign-in page: it only exists once sign-in is switched on, so it is checked in
  Phase 7, on the server

Text must stay readable on the dark colour. If the brand's main colour is light,
use it as the accent and pick a dark neutral for headers.
