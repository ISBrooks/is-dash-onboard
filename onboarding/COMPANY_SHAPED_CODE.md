# Where the code still carries the original company's rules

Secrets, IDs, names and addresses were removed from this template. **Rules were
not**, because the dashboard needs rules to work and theirs are the tested starting
point. Each item here is the original company's answer to a question. Ask the
company you are onboarding for theirs (Phase 2), record it in
[DECISIONS.md](DECISIONS.md), and change the code or setting to match (Phase 4).

Items marked **Settings** need no code: they are edited on the Settings tab once the
site is running. Items marked **.env** are a setting. The rest are code.

## Counting rules

| What | Where | The original's answer |
|---|---|---|
| Sources left out of every agent metric | `_EXCLUDED_SOURCES` in `src/isadash/api/common.py` | three FieldRoutes source names for upsells and fees |
| Sources treated as renewals (left out of revenue) | `_RENEWAL_SOURCES`, same file | an exact list of six FieldRoutes source names |
| Who counts as a seller for revenue | `_revenue_data`, same file | employees whose FieldRoutes type is office staff |
| What counts as a sale | throughout | first service Completed or Pending |
| Days a sale is credited to a call | **.env** `CONVERSION_WINDOW_DAYS` | 14 |
| Form dedup and conversion windows | **.env** `FORM_DEDUP_WINDOW_HOURS`, `FORM_CONVERSION_WINDOW_DAYS` | template defaults 72 hours and 30 days; the original ran 14 days and 90 days |
| What "multiyear" means | `api_scorecard` and team metrics | agreements of 18 months or more, with a separate 24-month figure |
| Time zone FieldRoutes dates are read in | `OFFICE_TZ` in `src/isadash/fieldroutes.py` | Pacific. **Wrong for offices elsewhere: every sale time shifts** |
| Reporting time zone for sales days | `PACIFIC` in `src/isadash/periods.py`, and written out again in `formleads.py`, `marketing.py`, `mastermetric.py`, `podium.py`, `software.py`, `scripts/unmapped_forms_watch.py`, `web/js/core.js`, `web/js/schedule.js`, `web/js/agent-page.js` | Pacific. Search the repository for `America/` to find every one |
| Time zone agents' shifts are in | `CLOCK_TZ` in `src/isadash/periods.py` | Mountain |
| Business hours for call-volume views | `OPEN_HOUR, CLOSE_HOUR` in `src/isadash/marketing.py` | 8 to 20 |
| Employee type that means office staff | the literal `'0'` in `src/isadash/api/common.py` and `api/settings.py` | FieldRoutes type 0 |
| First year shown on Revenue and Lead Volume | the literal `2023` in `src/isadash/api/common.py`, `api/revenue.py`, `marketing.py` | 2023 |
| Yearly revenue below which a seller is bundled into "Other" | `OTHER_MIN` in `src/isadash/api/common.py` and `api/revenue.py` | 12,000 |
| Pay period | **.env** `PAYROLL_ANCHOR_MONDAY` | 14 days Sunday to Saturday; used by date pickers and Power Score on every install |
| Start dates written into two backfills | `scripts/backfill_billing_freq.py`, `scripts/backfill_soldby.py` | dates in 2025 and 2026 |

The tests in `tests/test_rules.py` and the sample data in `tests/sample_data.py`
use the same source names. When the lists change, change them there too, and
regenerate the saved numbers.

## Goals and scoring

| What | Where | The original's answer |
|---|---|---|
| Green / yellow / red bands per metric | **Settings** → Agents (defaults: `_DEFAULT_SCORECARD_TIERS` in `src/isadash/api/common.py`) | their goals for conversion, contract value, multiyear, monthly billing |
| Power Score rules | **Settings** → Agents (defaults: `_LEGACY_POWER_SCORE`, same file) | points for conversion, contract value, multiyear and autopay; penalties for quality, 24-month share and monthly billing; a bonus for the top three by revenue |
| Power Score rounding | `computePowerScores` in `web/js/agent-metrics.js` | each metric rounded half-up to a whole number first |
| ROAS colour bands | `web/js/marketing.js` | green from 2.5×, yellow from 2× |

Replace the defaults in code too, not only the saved values, so that "Reset to
defaults" in Settings gives this company's numbers.

## Teams and people

| What | Where | The original's answer |
|---|---|---|
| Number of teams | `src/isadash/api/team_metrics.py`, `api/agent_metrics.py`, `web/js/team-metrics.js`, `web/js/settings.js`, `web/js/agent-metrics.js`, `web/js/core.js`, `web/index.html` | exactly two, with internal keys `team1` and `team2` and labels "Team 1" / "Team 2" |
| Outbound reps | **.env** `OUTBOUND_AGENTS`, `MM_DEFAULT_HOURS_AGENTS` | a few contractor-staffed reps: on the scorecard, never on scheduling or the time clock, counted at 8 hours a weekday |
| Nicknames when matching sheet names to agents | `_NICKNAMES` in `src/isadash/schedule.py` | a short list (Dave/David, Ben/Benjamin...) |

Search for `team1` to find every place the two-team shape is assumed.

## Hours, time clock and PTO

| What | Where | The original's answer |
|---|---|---|
| Where worked hours come from, by date | `src/isadash/hours.py` (`HOMEBASE_THROUGH`, `CLOCK_FROM`) and `HOURS_SHEET_FROM` | scheduled hours, then a third-party time-clock export, then the dashboard's own time clock, each from a fixed date in 2026 |
| First date the Master Metric is trusted | `MM_RELIABLE_FROM` in `src/isadash/mastermetric.py` | a date in 2026; earlier ranges show blank |
| Overtime | `_overtime` in `src/isadash/timeclock.py` | weekly only: hours past 40 in a Sunday–Saturday week; no daily overtime |
| Which worked hours earn PTO | `WEEKLY_CAP_HOURS`, `WEEKLY_CAP_FROM` in `src/isadash/pto.py`; the help text agents and managers see in `web/js/agent-page.js` and `web/js/schedule.js` names the date | only the first 40 hours of a week, from a fixed date in 2026 (harmless for a new install: all its clock days are later) |
| PTO accrual, waiting period, cap, full-time test | `src/isadash/pto.py` | their written PTO policy, including a cap that starts on a fixed date |
| Late and early thresholds | `src/isadash/timeclock.py` | 5 minutes |

**For a new install these dates are wrong by definition.** If the company uses the
dashboard's time clock, every hour comes from it from day one: set the cutover dates
to before their first day of data, or simplify `hours.py` to the time clock alone.
If they do not use it, worked hours need a new source. Decide this with the Master
Metric and Schedule tabs.

## Pay periods and payroll

| What | Where | The original's answer |
|---|---|---|
| Branch name per FieldRoutes office | `_BRANCHES` in `src/isadash/api/payroll.py` | **empty in this template**: fill in office id → branch name |
| First period paid from the commissions engine | **.env** `PAYROLL_LIVE_FROM` | a date in 2026 |
| Roles on the Commission Roster | `commission_roster` in `src/isadash/store.py`, `src/isadash/api/payroll.py`, `web/js/payroll.js` | inbound, outbound, manager (flat 5%, never deducted) |
| Payroll workbook layout | `_week_summary` and `_hours_by_week` in `src/isadash/api/payroll.py` | each pay period split into its two weeks, with hours, overtime and PTO per week |
| Commission rates shown on the Payroll tab | `web/index.html` (Submit Adjustment options, Commission Roster note), `web/js/payroll.js`, `src/isadash/api/payroll.py` | their rates. Correct only if this company's rules are identical |
| Where a payroll run is detected so a deploy waits for it | `ISDASH_COMM_RUN` in `deploy/isdash-deploy.sh` | the commissions engine's folder beside the dashboard |

## Servers and sibling apps

| What | Where | The original's answer |
|---|---|---|
| Which servers and apps Software Management checks | `config/software.json` (format at the top of `src/isadash/software.py`) | **empty in this template**: list your own |
| What each app's check looks at | `deploy/isdash-agent.py` | the original's install paths (sourcing app at `/opt/lead-attribution`) |
| Unmapped form-lead count | `scripts/unmapped_forms_watch.py`, `deploy/isdash-unmapped-forms.cron` | reads the sourcing app's install at a fixed path on the same server |

Until a server is listed in `config/software.json` and the status agent is installed
on it, the Software Management tab shows one card: the dashboard's own five live
checks (Genesys, Podium, hours, spend sheet, history sheet). The FieldRoutes,
VoiceOps, audit and sync rows come from the agent. One of the five is still labelled
with the original's time-clock vendor.

## Names you will see in the code

Comments, labels and a few on-page notes still name the original's tools and
sheets: a third-party time clock ("Homebase", also a value in the `agent_hours`
table), a call-tracking vendor, sibling apps (a sourcing app at
`/opt/lead-attribution`, sync jobs, a missed-call texter), sheet titles ("IS
Scheduling", "IS Renewal Calculator", "IS Sourcing"), and dated "owner decision"
notes explaining why a rule is the way it is. None of them is a connection. Treat
the dated notes as the reasoning behind a rule, worth reading before changing it.

## Sheets

The readers expect the original company's sheet layouts. See
[CONNECTIONS.md](CONNECTIONS.md), sections 6 and 7.

## Brand

Starter colours and placeholder logos. See [BRANDING.md](BRANDING.md).
