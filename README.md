# IS Dashboard: onboarding template

An inside-sales dashboard for a pest-control company that runs on **FieldRoutes
(PestRoutes)** and **Genesys Cloud**, with optional **VoiceOps**, **Podium**,
Google Sheets (marketing spend, call audit, history) and a lead-sourcing app.

This repository is a **template**. It is the code of a dashboard that runs in
production at a sister company, with every company-specific value removed: no
credentials, no sheet IDs, no server addresses, no staff names, no logos. Nothing
in it is connected to anything. You connect it to **your own** systems.

## Start here

Open this folder in Claude Code and say **"let's start the onboarding"**.
[CLAUDE.md](CLAUDE.md) tells it how to lead you through the whole thing, one
decision at a time, and to pick up where you left off in later sessions.

Prefer to read ahead? The runbook is [ONBOARDING.md](ONBOARDING.md). In short:

1. Get your own copy running on made-up data.
2. Walk every tab and decide: same, different, or drop ([onboarding/TABS.md](onboarding/TABS.md)).
3. Add your name, logo and colours ([onboarding/BRANDING.md](onboarding/BRANDING.md)).
4. Build the differences.
5. Connect your data ([onboarding/CONNECTIONS.md](onboarding/CONNECTIONS.md)).
6. Load history and check the numbers against reports you trust.
7. Put it on a server ([onboarding/SERVER.md](onboarding/SERVER.md)).
8. Invite your people.

You will need: admin access to your FieldRoutes and Genesys accounts (to create
read-only keys), a GitHub account, and a small Linux server for the last step.

Commissions and payroll run on a **separate program** with its own onboarding
repository, `is-payroll-onboard` (ask whoever gave you this one for access). Set up
this dashboard first: the payroll program reads its Commission Roster. The Payroll
tab shows its results once both are installed.

## What is here

| Folder | What it is |
|---|---|
| `src/isadash/` | The server: data sources, counting rules, sign-in, and the endpoints in `api/` (one file per tab) |
| `web/` | The page: `index.html`, `style.css`, `router.js` and one script per tab in `js/`; logos in `brand/` (placeholders) |
| `scripts/` | Running it (`serve.py`, `serve_sample.py`), the morning sync, and the history backfills |
| `config/` | Your lead-source lists (empty, with the format explained in each file) |
| `deploy/` | Push-to-deploy for a Linux server, and the optional Software Management agent |
| `tests/` | Every data feed checked against a made-up sample database |
| `docs/` | Two planning notes from the original build, kept as history |
| `onboarding/` | The guides above, and `DECISIONS.md`: the running record of your choices |
| `.env.example` | The settings the dashboard reads, blank |

## See it running on made-up data

Nothing needs to be connected for this. With Python 3.12:

```
pip install -r requirements-dev.txt
python scripts/serve_sample.py
```

Then open http://127.0.0.1:8378. Every agent, customer and number on it is invented.

## Checking the code

```
python -m pytest
```
