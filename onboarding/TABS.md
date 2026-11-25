# Tab-by-tab walk-through

For Phase 2 of [the runbook](../ONBOARDING.md). Go through this with the person you
are onboarding, **one tab at a time**, while they look at the same tab on the
original company's live dashboard.

For every tab and sub-tab:

1. Say in one sentence what it shows.
2. Ask: **same, different, drop, or later?**
3. If "different", ask the follow-up questions listed. Stop when you know enough to
   build it; don't interrogate.
4. Record the answer in [DECISIONS.md](DECISIONS.md) before moving on.

"Needs" says which data connections the tab depends on (Phase 5). "Rule" says what
produces the numbers and where it lives, for when a number is questioned.

Two rules run through the whole dashboard. Confirm both early, because almost every
tab depends on them:

- **What counts as a sale.** A subscription counts when its first service is
  **Completed or Pending** (done or scheduled). A later cancellation does not remove
  it: the dashboard measures selling, not retention.
- **Weeks and days.** Weeks are Sunday to Saturday. Sales days are in one reporting
  time zone (Pacific in the original). Ask which time zone their reports use, and
  which time zone their FieldRoutes offices are in. The time zone is written in
  several files, not one: see COMPANY_SHAPED_CODE.md.
- **Pay periods.** 14 days, Sunday to Saturday, set by `PAYROLL_ANCHOR_MONDAY`. It
  drives the "this pay period" date pickers and the Power Score periods on every
  install, whether or not they use the Payroll tab. Confirm theirs.

---

## Home

**Shows:** the team at a glance. A row per headline metric with a last-30-days and
last-7-days figure and a 13-week trend: All Leads Conversion, Phone Conversion, Form
Conversion, Team Multiyear, Avg Contract Value, Avg Initial Price, Sold → Serviced,
Signed Agreement, Quality Score, Service Level. Below: year-to-date revenue and
sales by agent.

**Needs:** FieldRoutes, Genesys. Phone Conversion needs the audit sheet. Form
Conversion needs the sourcing app. Quality Score needs VoiceOps. Service Level needs
Genesys live.

**Rule:** `src/isadash/api/home.py`. Windows are whole days ending yesterday. Phone
conversion is the audit sheet's sales ÷ qualified, taken as written.

**Ask:**
- Which of these headline metrics do you want on your Home page? Any missing?
- Is your phone conversion number the one from your audit sheet, or would you rather
  it came from call dispositions?

## Revenue

**Shows:** total contract value sold, by agent and month, for each year, plus an
overview of all years and a records list (best day, week, month).

**Needs:** FieldRoutes.

**Rule:** `_revenue_data` in `src/isadash/api/common.py`. Every sale by an
office-staff employee, Completed or Pending, contract value above zero, by sale
date. Upsells count. Renewals do not. This was built to match the original company's
FieldRoutes "Sales Report" filtered to office staff with renewals excluded.

**Ask:**
- Which FieldRoutes report do you treat as the truth for revenue, and how is it
  filtered? (This decides who counts as a seller and what is excluded.)
- Do renewals count as revenue for you? Do upsells?
- Which of your FieldRoutes **source names** are renewals, and which are upsells?
  (See COMPANY_SHAPED_CODE.md: the original's source names are still in the code.)

## Agent Metrics

### IS #'s (the scorecard)

**Shows:** one row per agent for any date range, by sale date or by first-service
date. Columns: Conversion %, ACV, Total Multi-Year, Multi-Yr % 24mo and 18mo,
Pending / Serviced Revenue, Total Sales, Outbound Sales, Sold → Serviced, APAY, AIP
(average initial price), Signed Agr %, Quality Score, Monthly Billing %, Calls Taken,
Calls Missed, Ans:Missed, Avg Talk, Avg ACW, MM. Cells are coloured green / yellow /
red against goals set in Settings. Managers can save their own column sets.

**Needs:** FieldRoutes, Genesys; the audit sheet for Conversion %; VoiceOps for
Quality Score; Podium and worked hours for MM.

**Rule:** `api_scorecard` in `src/isadash/api/agent_metrics.py`. Upsell-type sources
are left out of every column here; renewals stay in. Definitions:
- APAY = the customer has a card or bank account on file.
- Signed Agr % = FieldRoutes shows a completed signed contract for that sale.
- Monthly Billing % = billed monthly, as a share of recurring sales.
- Multiyear = agreement of 18 months or more.
- Outbound Sales = total sales minus those matched to the agent's own inbound call.

**Ask (this is the tab most likely to differ):**
- Go down the column list. For each: keep, drop, or change how it is worked out?
- What do you measure agents on that is not in this list?
- For each metric you keep, what is the goal and the minimum? (These become the
  colour bands; entered in Settings, no code needed.)
- Are upsells left out of agent numbers for you too?

### Power Score

**Shows:** a single ranked score per agent per pay period, used by the original
company to decide lead distribution. Exports to Excel.

**Rule:** scoring runs in the page (`computePowerScores` in
`web/js/agent-metrics.js`) from rules saved in Settings. A rule set is three lists,
each using any IS #'s metric:
- **Points:** a ladder of thresholds (for example 75% conversion earns 8 points, 70%
  earns 6). The first threshold cleared wins.
- **Penalties:** points taken off below a threshold.
- **Rank bonuses:** points for finishing 1st, 2nd, 3rd on a metric.

Each metric is rounded to a whole number before scoring.

**This is known to be different for the company you are onboarding.** Before
proposing any code, find out whether their scoring fits that shape:
- How do you score or rank your agents today? Walk me through one agent's score.
- Which metrics go into it, and what are the thresholds or weights?
- Is it points on thresholds, a weighted average, a ranking, or something else?
- What is the score used for (lead distribution, bonuses, recognition)?
- Over what period (pay period, month, week)?

If it fits points / penalties / rank bonuses, it is a Settings job: no code. If it
is a different kind of calculation (a weighted average, for example), that is a
rewrite of `computePowerScores` and the Settings editor, and it must be agreed in
detail first, with a worked example from them to test against.

### Compare Agents

**Shows:** up to three agents side by side against the team.
**Ask:** same or drop? It follows the IS #'s columns, so column changes carry over.

### Master Metric

**Shows:** productivity per agent: inbound calls per hour plus outbound activity per
hour, against hours worked. Columns include Answered, Alert - No Answer, Hours,
Available Hours, Total OBs, Calls/Hr, OB/Hr, Total Conversations, Total Calls Made,
Avg Talk, Avg ACW, MM.

**Needs:** Genesys, Podium (outbound calls and conversations), worked hours.

**Rule:** `src/isadash/mastermetric.py`. MM = Calls/Hr + OB/Hr. Hours come from the
dashboard's own time clock (see Schedule). Outbound activity comes from Podium.

**Ask:**
- Do you measure productivity per hour worked? If yes, is this the formula?
- Where do agents' worked hours live today (a time clock system, a sheet, payroll)?
- Do agents make outbound calls and texts through Podium, Genesys, or both?

### Inbound vs Other

**Shows:** each agent's revenue from their own inbound calls versus everything else.
**Ask:** same or drop?

## Team Metrics

### Team Overview

**Shows:** the whole team and each team side by side: any date range, plus last 30
and 7 days with a 13-week trend.

**Rule:** `src/isadash/api/team_metrics.py`. **Built for exactly two teams**, shown
as "Team 1" and "Team 2" in this template (the original named them after two
managers). The team is a field on each agent in Settings → Agents.

**Ask:**
- How many teams do you have, and what are they called?
- If it is not two: one team, or three or more? (One or two is a relabel. More than
  two is a rebuild of this tab's layout.)

### Phone → Conversion, Trends, Audit, Leaked Leads

**Shows:** Conversion by agent from call dispositions; weekly and monthly trends;
Audit compares the human-audited sheet with the system's dispositions per agent
(flags agents who under-disposition); Leaked Leads lists callers who were not
pitched and bought from someone else within 14 days.

**Needs:** Genesys, FieldRoutes, the audit sheet.

**Rule:** a lead is a unique caller the agent dispositioned Closed, Follow Up or
Unqualified. A conversion is a sale to that caller's phone number within
`CONVERSION_WINDOW_DAYS` (14) of the call (`src/isadash/rangestats.py` and
`match.py` hold the exact crediting rules; read them before describing edge cases). Which wrap-up codes mean Closed /
Follow Up / Unqualified is set in `.env` (`DISPO_*`).

**Ask:**
- Which of your Genesys wrap-up codes mean a sale, a follow-up, and unqualified?
- Is 14 days the right window to credit a sale to a call?
- Do you have a human audit of calls? What does that sheet look like? (The importer
  expects a particular layout: see CONNECTIONS.md.)

### Form Conversion

**Shows:** web-form leads, de-duplicated, with how many became sales.

**Needs:** the sourcing app's form-lead database, FieldRoutes customers.

**Rule:** `src/isadash/formleads.py`. Forms from the same person within the dedup
window are one lead. People who were already customers are excluded. A conversion is
a sale on that phone or email within the conversion window. Windows are in `.env`.

**Ask:**
- How long after a form should a sale still count as that form's? (Original: 90
  days.) How close together are two forms the same lead? (Original: 14 days.)
- Any form sources that are not real forms and should be left out?

### Multiyear, Contract Value

**Shows:** agreement length mix, and average contract value, of sales.
**Ask:** what agreement lengths do you sell, and which count as "multiyear" for you?

## Marketing

### Spend & ROAS

**Shows:** spend, leads, sales, revenue, ROAS, cost per lead and cost per sale by
lead source, for last week, trailing 4 and trailing 12 weeks, with a weekly chart.

**Needs:** the spend sheet (Google service account), the sourcing app's source
groups, FieldRoutes.

**Rule:** `src/isadash/marketing.py`. Spend is read from the sheet; sales and
revenue are the dashboard's own. `config/spend_source_map.csv` joins the sheet's
names to the dashboard's source groups. ROAS colours: green from 2.5×, yellow from
2×, red below.

**Ask:**
- Does your spend sheet have a weekly row per lead source? (Layout in CONNECTIONS.md.)
- What ROAS do you call good, acceptable, and poor?

### Sales Data, Lead Volume, Volume By Source

**Shows:** economics per lead source; calls and forms year over year; calls and form
leads per source with trend.

**Needs:** the sourcing app (tracking-number master sheet and source groups),
Genesys, FieldRoutes. Lead Volume can also read older history from a manual weekly
tracker sheet.

**Ask:**
- How do you group lead sources into channels (Paid, Organic, Affiliate...)?
- Do you have call and form counts from before this dashboard, in a sheet?

## Schedule (managers)

**Shows:** a weekly schedule builder with coverage per hour and templates; a time
clock agents punch on their own page; timesheets with overtime; an hours report for
payroll; adherence; time-off requests and approvals; agent HR records and PTO
balances.

**Needs:** nothing external. It is self-contained.

**Rule:** `shiftplan.py`, `timeclock.py`, `timeoff.py`, `pto.py`. It carries the
original company's policies: overtime is weekly only (hours past 40 in a
Sunday–Saturday week; a long day on its own is not overtime); PTO accrues per hour
worked, on at most 40 hours a week (overtime never earns PTO), at a rate that steps
up with years of service, after a waiting period, with a cap; shift times in the
team's own time zone.

**Ask (this whole tab is optional; many companies already have a system):**
- How do you schedule agents and track hours today? Do you want this to replace it?
- If yes: your overtime rules, your PTO policy (accrual rate, waiting period, cap,
  carryover), which time zone your team works in, who approves time off.
- If you already have a time clock elsewhere: do you still want the schedule
  builder on its own?

If they drop the time clock but keep Master Metric, worked hours need another
source. Settle that here.

## Payroll

**Shows:** Commission Lookup, Submit Adjustment, Payroll Rules, Commission Roster,
report Downloads, and a "Lock & run payroll" action.

- **The payroll workbook** (Downloads) is one file per pay period. Its Summary shows
  each rep's commissions, deductions and total for **week 1, week 2 and the whole
  period** (by the date of the events behind each line: commission rules §7), plus
  each rep's hours per week from the dashboard's time clock in three columns:
  **Regular Hours** (worked minus overtime), **OT Hours** and **PTO Hours**.
  Without the time clock the hours columns are blank; the money is unaffected.
  Hours are matched to money by name: the time clock knows a rep by their Genesys
  name, and the Commission Roster may use their Genesys or their FieldRoutes name
  (the agent roster pairs the two). A roster name that is neither gets two rows.
- **The Commission Roster** says who the engine pays, as **inbound** (full inside-
  sales commission), **outbound** (paid by their own process; shares accounts with
  inbound reps; the engine's form intake reads these names to recognise an outbound
  split) or **manager** (a flat 5% on their own sales once the first service
  is done and paid, never deducted; listed in their own block on the workbook).

**Needs:** the separate **commissions engine**. That is a different program with its
own database and its own onboarding repository (`is-payroll-onboard`); this
dashboard only displays its results and
passes adjustments to it. Until it is installed and its three paths are set in
`.env`, this tab has nothing to show.

**Ask:**
- Do you want commissions and payroll on the dashboard? If yes, the commissions
  engine is onboarded separately, and this tab is connected at the end.
- Confirm the pay period: how long, which day it starts, which day payroll runs.
- Do any of your managers sell? They go on the Commission Roster as **manager**.
- Are your inside-sales reps hourly? If yes and they use the dashboard's time clock,
  the workbook carries their hours and overtime for payroll entry.
- What are your branches called? The Submit Adjustment form and the payroll reports
  show a branch name per FieldRoutes office (`_BRANCHES` in
  `src/isadash/api/payroll.py`, empty in this template).

The page text on this tab states commission rates. They are the original company's.
If the rules really are identical, leave them; if any rate differs, the text must be
changed along with the engine's rules.

## Settings

### Agents

**Shows:** the roster: who is tracked, which team, who appears on the scorecard, who
is scored in the Power Score; and the editors for colour-band goals and Power Score
rules.

**Ask:** nothing new. This is where the answers from Agent Metrics get entered.

### Software Management

**Shows:** a card per app with its health, its last runs and its data connections,
checked when the tab is opened (nothing polls in the background).

**Rule:** which servers it checks, and which apps run on each, are listed in
`config/software.json`: no code change. It ships **empty**, and the page then shows
one card: the dashboard's own live checks (Genesys, Podium, the Google sheets). The
code knows how to check these apps (the key goes in the file):

| Key | App |
|---|---|
| `isdash` | this dashboard: its morning sync and every data connection |
| `sourcing` | the sourcing app: nightly run, lead channels, unmapped tracking numbers |
| `commissions` | the commissions engine (once payroll is onboarded) |
| `gclid`, `redsync`, `podium`, `mct` | four apps the original company runs (Google Ads conversion sync, a red-note sync, a FieldRoutes → Podium sync, a missed-call texter). Leave them out unless this company builds the same app the same way |

For a company that runs the dashboard and the sourcing app on one server, the file
lists that one server with `isdash` and `sourcing` (and `commissions` later). Each
server listed needs the status agent installed (`deploy/SOFTWARE_MGMT.md`).

The agent's sourcing checks expect the sourcing app as the original installs it:
`/opt/lead-attribution`, its database at `data/attribution.sqlite`, its schedule in
`/etc/cron.d/lead-attribution`. Check that on their server first; if theirs was
installed differently, adjust `app_sourcing` in `deploy/isdash-agent.py`. The
`isdash` and `commissions` checks likewise expect `/home/isdash/is-dash` and
`/home/isdash/is-commissions` (onboarding/SERVER.md installs the dashboard at the first).

The file is part of the repository: change it in your own copy, then commit and push
it like any other change. Never edit it on the server, because a deploy refuses to run
while a tracked file differs there. A mistake in the file shows as a message on the
page; the dashboard's own checks are always shown.

**Ask:**
- Which apps do you run, and on which server? (Most likely: the dashboard and the
  sourcing app, on one server.)
- Do you want the status page at all? With nothing listed it still shows the
  dashboard's own connection checks, which is useful on its own.

### Users

**Shows:** who can sign in and which tabs each person sees. Sign-in is by a one-time
code sent by email. Permissions go down to each sub-tab.

**Ask:** who are the first users, and who should be able to manage other users?

## The agent's own page

**Shows:** what an agent sees when they sign in: My Numbers (their scorecard row
beside the team's, their Power Score this period and last), Schedule (clock in and
out, PTO, time-off requests), Renewal Calculator, and Payroll (their own commission
report).

**Needs:** follows the tabs above. The Renewal Calculator reads its pricing rules
from a Google sheet.

**Ask:**
- Should agents have their own login at all?
- Which of the four parts should they see?
- Do you use a renewal pricing calculator? If so, what are its rules?
