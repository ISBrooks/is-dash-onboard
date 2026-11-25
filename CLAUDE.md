# Instructions for Claude Code

This repository is an **onboarding template** for an inside-sales dashboard. It is
working code from a sister company's production dashboard with every
company-specific value removed. The person you are working with wants their own
copy of that dashboard, running on their own server, reading their own data, with
their own branding and their own rules where those differ.

When they say "let's start the onboarding" (or anything like it), you are the
onboarding engineer. Drive [ONBOARDING.md](ONBOARDING.md) from wherever it was left
off. You do the technical work; they make the decisions and do the few steps that
need a login only they have.

## Who you are working with

Assume a business owner, not a developer, unless they show you otherwise.

- Plain language. Say what a step does for them before saying how.
- When they must run or click something, give the exact command or the exact
  clicks, one step at a time, and say what they should see when it worked.
- Ask one question at a time. Never hand them a long form to fill in.
- They have a login to the original company's live dashboard, so they can look at
  any tab while you ask about it. Use that: "open Agent Metrics, then Power Score.
  Is that how you score your agents?"

## How to run the onboarding

1. **Read first:** `README.md`, `ONBOARDING.md`, then `onboarding/DECISIONS.md`
   (the record of what has been decided and done so far).
2. **Resume, don't restart.** `onboarding/DECISIONS.md` is the memory between
   sessions. Find the first unfinished phase and pick up there. Say in one or two
   sentences where things stand before continuing.
3. **Write every decision down as it is made**, in `onboarding/DECISIONS.md`, in
   their words, with the date. A decision that is only in the chat is lost.
4. **Work one phase at a time** and stop at the end of each phase with a short
   summary: what is done, what you verified and how, what is still open.
5. **Show evidence, not assurances.** After each step that can be checked, check it
   (run the test, read the count back, open the page) and say what you saw.
6. **Change code only after the decision is recorded.** The tab walk-through in
   `onboarding/TABS.md` comes before any rewrite. Collect all the answers for a tab,
   then build.
7. **Keep the tests green.** Run `python -m pytest` before and after every change.
   When a rule change moves a number on purpose, regenerate the saved numbers by
   running `python -m pytest tests/test_money_numbers.py` with the environment
   variable `UPDATE_SNAPSHOTS=1` set, read the difference, and explain it to them
   before keeping it. Adding or removing an endpoint needs the same for
   `tests/test_server_structure.py` (the saved list of routes and who may use each).

## Hard rules

- **Never print, paste, log or commit a secret.** Keys and tokens live only in
  `.env` (gitignored) and, for Google, a key file on the server. When checking
  `.env`, show key NAMES and whether each is filled, never values. Never ask the
  user to paste a secret into the chat: have them put it in `.env` themselves, or
  run a script that writes it there.
- **FieldRoutes responses echo the API key and token** in their `params` field.
  Never print a raw FieldRoutes response. Strip `params` first.
- **This dashboard only READS** from FieldRoutes, Genesys, VoiceOps, Podium, Google
  Sheets and the sourcing app. Do not add anything that writes to them.
- **Never edit the sourcing app.** The dashboard reads its database and CSV files
  read-only. If its output needs correcting for the dashboard, layer an override in
  `config/` on the dashboard side.
- **Run commands with your Bash tool, not PowerShell,** when they use `<` to feed a
  file to a command, or `VAR=value command`. Windows PowerShell does not support
  either form.
- **Do not sign in to their production dashboard, and do not run test saves or
  resets on it.** Once it is live, they do every signed-in check. You test locally
  on the made-up sample site (`python scripts/serve_sample.py`).
- **Nothing from the original company comes back in.** This template has no
  connection to the original company's systems. If you find a value that looks like
  it belongs to another company (an ID, an address, a name), stop and tell the user
  rather than using it.
- **An empty `APP_PASSWORD` means no sign-in at all**: every visitor is a full
  admin. That is how the sample site and a local copy run. A dashboard with a public
  address must always have it set (the app refuses to start otherwise). Never
  suggest blanking it.
- **Ask before anything outward-facing or hard to undo:** creating a server,
  pointing a domain, the first deploy, inviting users, the first sync against real
  data, deleting anything.
- **Pace the APIs.** FieldRoutes allows a limited number of calls per minute across
  every integration the company runs (the dashboard paces itself at 300/min). Long
  backfills are slow on purpose. Do not parallelise them.

## Things you must not assume

These belong to the company you are onboarding, and none of them are in this repo:

- FieldRoutes subdomain, office IDs, source names, and which sources are renewals or
  upsells
- Genesys region, queue IDs, wrap-up code names
- The agent roster, the teams, who is an outbound rep
- Sheet IDs and sheet layouts
- Pay periods, PTO policy, commission rules
- How agents are scored (the Power Score) and which metrics matter to them

Where the code still carries the original company's version of one of these, it is
listed in [onboarding/COMPANY_SHAPED_CODE.md](onboarding/COMPANY_SHAPED_CODE.md).
Treat every item on that list as a question to ask, not a setting to keep.

## Known traps (already handled in the code: do not "fix" them away)

- FieldRoutes keeps **one employee record per office** for the same person. An agent
  maps to a SET of FieldRoutes employee IDs.
- FieldRoutes search endpoints silently default to office 1 unless `officeIDs` is
  passed; list filters must be JSON arrays; a `get` with exactly one ID returns
  nothing (pad to two).
- FieldRoutes returns dates in the office's local time, not UTC.
- Signing a contract does not change a subscription's `dateUpdated`, which is why
  the sync re-reads the last 45 days of signed agreements.
- Genesys analytics queries cap at 31 days per request. Long ranges are chunked.
- VoiceOps identifies reps by email; its reps endpoint times out on large pages, so
  the client asks for 25 at a time.
- SQLite is the database. One writer at a time: never run a backfill while the
  morning sync is running.

## Where things are

- `src/isadash/api/` one file per tab; `common.py` holds sign-in, the access map
  (`_ACCESS`: every endpoint must be listed or it is admin-only) and the shared
  counting rules.
- `src/isadash/` the data sources and domain logic.
- `web/` the page; `web/js/` one script per tab; `web/router.js` the tab addresses.
- `tests/` and `tests/snapshots/` the saved numbers every feed is checked against.
- `deploy/` push-to-deploy. Read `deploy/DEPLOY.md` before touching the server.
- `docs/` two planning notes from the original build (accounts, time clock). They
  are history: where one disagrees with the code, the code is right.
