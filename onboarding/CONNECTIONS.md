# Connecting your data

For Phase 5 of [the runbook](../ONBOARDING.md). One source at a time, in this order.
The order matters: several later steps need the agent roster, and the roster can
only be built once a year of sales is loaded.

**Where this happens.** Phases 5 and 6 run on the user's own computer, with a local
`.env` and a local database in `data/`. The server comes later (Phase 7), and the
finished `.env` and database are copied up to it. One exception: the sourcing app's
files live on its server, so section 10 is done on the server after Phase 7.

The pattern for every source:

1. The user creates a **read-only** key in that system.
2. The user puts it in `.env` themselves (copy `.env.example` to `.env` first).
   Claude never asks for a secret in the chat and never prints one.
3. Claude runs a small read-only check and reports what it saw (counts and names,
   never raw responses).
4. The result goes in [DECISIONS.md](DECISIONS.md).

Every setting name below is a key in `.env`, read in `src/isadash/config.py`.

Leave `APP_URL` and `APP_PASSWORD` blank while working locally: with no password the
local site has no sign-in, which is what you want on your own computer and nowhere
else. See section 5.

---

## 1. FieldRoutes / PestRoutes (required)

**Gives:** sales (subscriptions), customers, employees, signed agreements.

**Settings:** `PESTROUTES_BASE_URL`, `PESTROUTES_AUTH_KEY`, `PESTROUTES_AUTH_TOKEN`,
`PESTROUTES_OFFICE_IDS`. The dashboard refuses to start without the first two, and
gets no data without the other two. **Blank office IDs store zero sales with no
error.**

**Where the key comes from:** in FieldRoutes, Settings → API, create a key pair with
**read** access (customer, subscription, employee, appointment, contract, office).
No write access is needed. The base URL is `https://SUBDOMAIN.pestroutes.com/api`,
where the subdomain is what shows in the browser when signed in to FieldRoutes.

**Check:** there is no ready-made "list offices" helper. Write a few lines with the
client in `src/isadash/fieldroutes.py` that search offices and count employees, and
print names and counts only. Never print a raw response: FieldRoutes echoes the key
and token back in its `params` field.

**Record:** every office ID and name. Put all of them in `PESTROUTES_OFFICE_IDS`.

**Also find out here** (needed for the counting rules):
- The exact **source names** used on sales, and which are renewals and upsells.
- The employee **type** that marks office staff versus field technicians (the code
  assumes type `0` is office staff).
- Which **time zone** the offices' dates are in. FieldRoutes returns office-local
  times and the code reads them as Pacific (`OFFICE_TZ` in `fieldroutes.py`).
- The API rate limit and what else shares it (a sourcing app, a Podium sync).

## 2. Genesys Cloud (required)

**Gives:** every inside-sales call: who took it, the caller, the number dialled, the
wrap-up code; plus talk time and missed-call figures per agent.

**Settings:** `GENESYS_REGION`, `GENESYS_CLIENT_ID`, `GENESYS_CLIENT_SECRET`,
`GENESYS_INSIDE_SALES_QUEUE_IDS`, and the three `DISPO_*` lists. The dashboard
refuses to start without the client ID and queue IDs, and gets no calls without the
region and secret.

**Where the key comes from:** Genesys Admin → Integrations → OAuth → add a client
with the **Client Credentials** grant and a role that can read analytics,
conversations, users, queues and wrap-up codes. Read-only.

**Check:** `src/isadash/genesys.py` can list users and wrap-up codes. It has no
"list queues" call: read the queue IDs from the Genesys admin screens, or add a
small read-only call to list them by name.

**Record:**
- The inside-sales queue ID or IDs (include a Spanish queue if there is one).
- Which wrap-up code **names** mean Closed, Follow Up and Unqualified. These go in
  `DISPO_CLOSED`, `DISPO_FOLLOWUP`, `DISPO_UNQUALIFIED`, exactly as spelled.
- The agents to track, as their Genesys display names, in `ISA_ROSTER`.

**Smoke test:** `python scripts/backfill.py --weeks 1` pulls one week of calls and
sales. It proves both connections work. It is **not** enough to build the roster.

A very busy queue can exceed what one request window returns (40,000 conversations
per 30 days). The pull logs a warning when that happens. If you see it, tell the
user: the chunks need to be made smaller in `genesys.py`.

## 3. Load a year of calls and sales

The roster in the next step is built from people who appear as the seller on a
stored sale, so the history comes first.

```
python scripts/backfill.py --trailing-12mo
python scripts/backfill_employees.py
```

The first is slow by design (it paces itself under the FieldRoutes rate limit). Both
are safe to re-run.

## 4. Build the roster

Nothing creates the scored roster automatically. Until this is done, IS #'s, Power
Score, Master Metric, Team Overview, the schedule, agent logins, the audit import
and VoiceOps all show nobody.

1. Start the site locally: `python scripts/serve.py`, then open
   http://127.0.0.1:8377.
2. Settings → Agents starts **empty**. Its "add" list shows every office-staff
   seller from FieldRoutes with their revenue. Add each inside-sales agent, choosing
   their team and whether they are scored in the Power Score.
3. For each added agent, check they show one or more FieldRoutes IDs (one per office
   they have a record in).

**When Genesys and FieldRoutes spell a name differently:** adding matches the two by
exact name. A mismatch creates the agent with no link to their Genesys calls. For
those people, put the Genesys display name and the FieldRoutes employee IDs in
`config/name_overrides.json`, re-run `python scripts/backfill.py --weeks 1`, and then
mark that existing row as scored directly in the database (`agent_map.scorecard = 1`,
plus `team` and `powerscore`), showing the user the row before and after. Do not use
"add" for them.

To see the whole agent list at any point, query the `agent_map` table directly; no
screen shows the un-scored rows.

## 5. Sign-in email (Resend)

**Gives:** the one-time sign-in codes and invitations.

**Settings:** `OWNER_EMAIL`, `APP_URL`, `RESEND_API_KEY`, `RESEND_FROM`,
`APP_PASSWORD`, `ADMIN_PASSWORD`, `PASSWORD_LOGIN`.

**Where the key comes from:** a Resend account with the company's sending domain
verified. `RESEND_FROM` must be an address on that domain.

**How sign-in is switched on, and the trap in it:**

- `APP_PASSWORD` **is** the sign-in wall. While it is empty there is no sign-in at
  all and every visitor is a full admin. That is fine on the user's own computer.
- Before the site gets a public address (Phase 7), set `APP_PASSWORD` and
  `ADMIN_PASSWORD` to long random values, and **never blank them again**. The
  dashboard refuses to start with `APP_URL` set and `APP_PASSWORD` empty.
- The owner account (`OWNER_EMAIL`) is created when the web service starts, so
  restart it after setting that key.
- Once the owner has signed in with an emailed code, set `PASSWORD_LOGIN=off`. That
  stops the two passwords working as a way in, while the wall stays up.

**If email is ever down:** `scripts/auth_rescue.py <email>` prints a one-time code
on the server.

## 6. The audit sheet (phone conversion)

**Gives:** the headline phone conversion (sales ÷ qualified calls, human-audited),
Conversion % on IS #'s, and the Audit tab. Needs the roster from section 4.

**Setting:** `AUDIT_SHEET_URL`.

**Sharing:** the importers download the sheet's public CSV export with no
credentials, so the sheet must be shared as **"Anyone with the link: Viewer"**.
Sharing it with the service account does not work for this one. Tell the user
plainly, because the sheet holds agent names and results; if that is not acceptable,
the importer must be changed to read through the service account instead.

**Layout matters.** The morning sync always runs `scripts/import_audit_matrix.py`,
which reads the **first tab** and expects the original company's layout: a header
row of agent first names, each over a pair of columns (sales, then qualified), and
one row per day with the date as M/D. `scripts/import_audit.py` reads a simpler
layout: one row per agent per day with date, agent, qualified, sales columns.

**Do:** look at their sheet with them.
- Matrix layout: use it as is. Sheet names are matched to scored agents
  automatically; anything that does not match goes in the name map at the top of
  the matrix importer.
- Any other layout: the sync must be changed to call the right importer (the
  "Audit sheet" step in `src/isadash/sync.py`). Leaving the matrix importer pointed
  at a sheet it cannot read makes that step fail, and that failure stops the whole
  morning sync.

## 7. Google Sheets (spend, history, schedule, renewal pricing)

**One service account reads all of them.** Create a Google Cloud project, enable the
Sheets API, create a service account, download its JSON key. Share each sheet with
the service account's email address as **Viewer**.

**Where the key file goes:** `data/google_service_account.json` (`data/` is never in
git). During Phases 5 and 6 that is on the user's computer. In Phase 7 it is copied
to the server, readable by the app's user only; after that, delete the local copy
unless they keep running the dashboard locally.

| Setting | Sheet | Layout the reader expects |
|---|---|---|
| `SPEND_SHEET_ID` | marketing spend | tabs named `<year> CPA` (for example `2026 CPA`); one row per source per week: column A week-ending date (M/D/YYYY), C lead source, D leads, E sales, G spend, H revenue |
| `HISTORY_SHEET_ID` | weekly history from before the dashboard | tabs `Call Volume/Week` and `Forms/Week` |
| `SCHEDULE_SHEET_ID` | agents' shift schedule | a `Website Schedule` tab in two-week blocks (only if not using the schedule builder) |
| `RENEWAL_SHEET_ID`, `RENEWAL_SHEET_GID` | renewal calculator pricing | parsed by its row labels (`src/isadash/renewal.py`) |

The sheet ID is the long string in the sheet's address between `/d/` and `/edit`.

**Do:** for each sheet they have, compare its layout with the reader before
connecting it. A different layout means adapting the reader, not asking them to
rebuild their sheet. Then map the spend sheet's source names to the dashboard's
source groups in `config/spend_source_map.csv`; anything unmatched shows as "not
matched" on the Spend & ROAS tab, which makes the gaps easy to find.

## 8. VoiceOps (call quality)

**Gives:** the Quality Score on Home, IS #'s and the Power Score. Needs the roster
from section 4: with no scored agents it finds nobody.

**Settings:** `VOICEOPS_CLIENT_ID`, `VOICEOPS_CLIENT_SECRET` (read-only client
credentials, from VoiceOps support or admin).

VoiceOps knows reps by **email address**, which has nothing to do with Genesys or
FieldRoutes. `python scripts/seed_voiceops_emails.py --dry-run` matches VoiceOps reps
to the roster by name and shows what it would store; run it without `--dry-run` once
the matches look right. Ambiguous names are reported, never guessed.

Then `python scripts/backfill_voiceops.py` for history.

## 9. Podium (outbound activity)

**Gives:** outbound calls and conversations for the Master Metric.

**Settings:** `PODIUM_CLIENT_ID`, `PODIUM_CLIENT_SECRET`, `PODIUM_REFRESH_TOKEN`.

1. In the company's Podium developer account, create an OAuth app with the redirect
   address `https://localhost:8765/callback`. If another program of theirs already
   uses Podium, the dashboard gets its **own** app.
2. The user puts that app's client ID and secret in `.env`.
3. The user runs `python scripts/podium_connect.py` on their own computer. It opens
   Podium's approval page in their browser, asks for read-only access, and writes
   the refresh token into `.env` itself. Nothing secret is shown.
4. If the server already exists, copy the three `PODIUM_*` values into its `.env`
   too and restart the web service.

Podium conversations are collected by the **morning sync only**, one day at a time.
`scripts/backfill_podium_conversations.py` fills in earlier days.

**Why its own Podium app matters.** Generating a new client secret in Podium's
developer portal stops the old one at once, for every program using that app. The
original company lost Podium in three programs for over a day that way. If Podium
refuses the dashboard's sign-in, the dashboard now says so on Master Metric and in
Settings → Software Management; the fix is the new secret in `PODIUM_CLIENT_SECRET`
and a restart. Calls catch up by themselves; conversations from more than three days
back need `scripts/backfill_podium_conversations.py`.

## 10. The sourcing app (form leads and lead sources)

**Done on the server, after Phase 7.** Until then leave its three settings blank:
Form Conversion says it is not set up and the by-source views are empty.

**Gives:** Form Conversion, and every by-source view in Marketing.

**Settings:** `FORMLEADS_DB`, `SOURCING_MASTER`, `SOURCING_GROUPS`, plus the form
windows and exclusions.

The dashboard expects the sourcing app on the **same server** and reads three of its
files, read-only:

| Setting | File | What the dashboard reads |
|---|---|---|
| `FORMLEADS_DB` | its SQLite database | a `touches` table with `channel, source, occurred_at, phone_e164, email` (and `ingested_at` for change detection) |
| `SOURCING_MASTER` | its tracking-number master sheet, as CSV | columns `Pestroutes Source`, `Provider / Channel`, `DNIS` |
| `SOURCING_GROUPS` | its `dispute_groups.csv` | columns `source, provider, group` |

Two things to check that fail silently:

- **Channel names.** Only touches whose `channel` is `gmail`, `meta` or `lsa` count
  as form leads (`FORM_CHANNELS` in `src/isadash/formleads.py`). A sourcing app that
  names its channels differently gives zero form leads with no error. Compare the
  distinct channel values first.
- **The dashboard never runs the sourcing app.** It only reads. The morning sync's
  "Form touches" step just reports that the sourcing app is on its own schedule.

If their sourcing app names things differently, adapt the readers
(`src/isadash/formleads.py`, `src/isadash/marketing.py`); never change the sourcing
app.

**Then fill the dashboard's own lists in `config/`** (each file explains its format):
- `source_channels.csv`: generated by `scripts/build_source_channels.py` from an
  export of their sourcing master sheet (it reads a "Channel" column).
- `source_channel_overrides.csv` and `source_group_overrides.csv`: hand corrections.

## 11. The commissions engine (Payroll tab)

A separate program with its own onboarding repository, `is-payroll-onboard`. It is
set up after this dashboard (it reads the Commission Roster from this dashboard's
database) and its own guide (phase 2) says exactly what to set here:
`COMMISSIONS_DB`, `COMMISSIONS_APP_DIR`, `COMMISSION_RULES_PATH`, and the same
`PAYROLL_LIVE_FROM` and `PAYROLL_ANCHOR_MONDAY` as the engine. The engine requires
`PAYROLL_ANCHOR_MONDAY` to be the payroll Monday of the first period it calculates,
so if this dashboard already uses another Monday on the same 14-day grid, both
work; a Monday off that grid moves every pay period on this dashboard. The web
service also needs write access to the engine's `data/` and `logs/` folders
(`ReadWritePaths` in `deploy/systemd/is-dash.service`).

---

## The rest of the history (Phase 6)

Sections 3 loaded calls, sales and employees. The remaining backfills, one at a time
(SQLite allows one writer):

1. `python scripts/backfill_customers.py`: every customer (slow; needed for forms)
2. `python scripts/backfill_all_subs.py`: every subscription ever (for the "already
   a customer" test)
3. `python scripts/backfill_signed_agreement.py`
4. `python scripts/backfill_initial_service_date.py`
5. `python scripts/backfill_autopay.py`, `python scripts/backfill_billing_freq.py`
6. `python scripts/backfill_voiceops.py`, if VoiceOps is connected

Each is safe to re-run. Read the top of each script before running it: it says what
it pulls. Two of them start from a fixed date written in the script
(`backfill_billing_freq.py`, `backfill_soldby.py`): check that date suits this
company before running.
