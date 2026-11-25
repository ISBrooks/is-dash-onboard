# Onboarding runbook

Eight phases, in order. Each says what it is for, what gets done, and what "done"
looks like. Progress and every decision are recorded in
[onboarding/DECISIONS.md](onboarding/DECISIONS.md), so the work can stop and resume
across as many sessions as it takes.

Nothing touches real data until Phase 5, and nothing is public until Phase 7.
Phases 1 to 6 happen on your own computer; the server arrives in Phase 7.

| Phase | What happens | Who does most of it |
|---|---|---|
| 1 | Get the template into your own repository and see it run on made-up data | Claude |
| 2 | Walk every tab: same, different, or drop | You decide, Claude records |
| 3 | Branding: name, logo, colours | You supply, Claude applies |
| 4 | Build the differences decided in Phase 2 | Claude |
| 5 | Connect your data, one source at a time | You create keys, Claude wires and tests |
| 6 | Load history and check the numbers against your own reports | Claude, you verify |
| 7 | Server, domain and push-to-deploy | Both |
| 8 | Accounts, agent logins, go-live | You |

---

## Phase 1: Your own copy, running on made-up data

**Why:** you need your own private repository (this template is only a starting
point and you will change it), and you should see the whole dashboard working
before deciding anything.

1. Create a new **private** GitHub repository under your own organisation.
2. Copy this template into it as a fresh start (no history carried over) and push.
3. Install Python 3.12, then `pip install -r requirements-dev.txt`.
4. `python -m pytest` and confirm everything passes.
5. `python scripts/serve_sample.py` and open http://127.0.0.1:8378.

**Done when:** the tests pass, and you have clicked through the sample site. Every
agent, customer and number on it is invented. The tabs that need Genesys or VoiceOps
live show "unavailable" there; that is expected.

## Phase 2: Walk every tab

**Why:** this is where your dashboard becomes yours. The original was built around
one company's rules. Some of yours are known to differ (how agents are scored, which
metrics you track, your teams).

Open the original company's live dashboard in one window (you have a login) and work
through [onboarding/TABS.md](onboarding/TABS.md) with Claude, one tab at a time. For
each tab and sub-tab the answer is one of:

- **Same**: keep it exactly as it is.
- **Different**: keep it, with changes. Claude asks the follow-up questions listed
  for that tab and records the answers.
- **Drop**: you don't want it. It is hidden for everyone (and can be brought back).
- **Later**: not for launch.

Then go through [onboarding/COMPANY_SHAPED_CODE.md](onboarding/COMPANY_SHAPED_CODE.md):
the list of rules and dates from the original company that are still in the code.
Each needs your answer.

**Done when:** every tab in `onboarding/DECISIONS.md` has an answer, and every item
in the company-shaped list has one. No code has changed yet.

## Phase 3: Branding

Follow [onboarding/BRANDING.md](onboarding/BRANDING.md): the dashboard's name, your
logo files, your colours, the sign-in page and the emails it sends.

**Done when:** the sample site shows your name, logo and colours on the header and
the browser tab, and nothing still says "Your Company". The sign-in page is not part
of the sample site; it is checked in Phase 7, when sign-in is switched on.

## Phase 4: Build the differences

Claude now makes the changes recorded in Phase 2, one tab at a time, smallest first.
After each: tests run, the sample site is checked, and you look at it.

Order that works well:

1. Drops (hide what you don't want).
2. Teams and roster shape.
3. Counting rules (which sources are renewals / upsells, conversion windows).
4. Agent metrics you want added or removed.
5. Power Score.
6. Everything else.

**Done when:** every "Different" in `onboarding/DECISIONS.md` is marked built and
you have seen each one on the sample site.

## Phase 5: Connect your data

Follow [onboarding/CONNECTIONS.md](onboarding/CONNECTIONS.md), one source at a time,
in its order. For each: you create a read-only key in that system, put it in `.env`
yourself, and Claude runs a read-only check that proves it works.

Required: **FieldRoutes** and **Genesys**. Everything else switches on a tab or a
column when connected and shows "unavailable" until then, so you can go live with
the core and add the rest.

Part of this phase is loading a year of calls and sales and then **building the
agent roster** in Settings (CONNECTIONS sections 3 and 4). Nothing creates the
roster for you, and most tabs are empty until it exists.

The sourcing app is the one source connected later, on the server (Phase 7).

**Done when:** each source you chose shows a passing read-only check, and every
inside-sales agent is on the roster with a team, recorded in
`onboarding/DECISIONS.md`.

## Phase 6: Load history and check the numbers

Calls, sales and employees were loaded in Phase 5. Claude now runs the remaining
backfills listed at the end of CONNECTIONS.md (customers, every subscription,
signed agreements, first-service dates, autopay, billing, quality scores). These
are slow by design: they pace themselves under FieldRoutes' rate limit. Expect the
full customer pull to take a while.

Then the part that matters: **compare the dashboard with reports you already trust.**
Pick one closed month and check, at minimum:

- Total sales and total contract value against your FieldRoutes sales report
- One agent's sales count and revenue against the same report
- Call counts for one day against Genesys
- Phone conversion against your audit sheet
- Marketing spend for one week against your spend sheet
- Form leads and form conversion against your sourcing app (after Phase 7, once it
  is connected on the server)

Every mismatch is either a rule that differs (go back to Phase 2 for that tab) or a
mapping that is missing (an agent's FieldRoutes IDs, a source name).

**Done when:** you have signed off each comparison in `onboarding/DECISIONS.md`.

## Phase 7: Server, domain, deploys

Follow [onboarding/SERVER.md](onboarding/SERVER.md): a small Linux server, the web
service, the morning sync timer, a domain with HTTPS, and push-to-deploy so that
pushing to `main` on GitHub tests and then releases.

Before the domain is pointed at the server, `APP_PASSWORD` and `ADMIN_PASSWORD`
must be set to long random values. With `APP_PASSWORD` empty there is no sign-in at
all and every visitor is a full admin; the dashboard refuses to start that way once
`APP_URL` is set.

**Done when:** your domain shows the sign-in page over HTTPS (with your logo), the
morning sync has run once on its own, the sourcing app is connected if you use one,
and a test change pushed to `main` went live by itself.

## Phase 8: Accounts and go-live

1. Sign in as the owner (`OWNER_EMAIL`) with an emailed code.
2. Set `PASSWORD_LOGIN=off`, so the two start-up passwords stop working as a way
   in. **Leave `APP_PASSWORD` itself set**: blanking it removes sign-in entirely.
3. Settings → Agents: review the roster built in Phase 5 (teams, who is scored).
4. Settings → Users: invite managers and choose what each can see.
5. Agent logins, if you want agents to have their own page.
6. Watch the first week: the morning sync each day, and the numbers against your
   own reports once more.

**Done when:** your managers are using it and the owner is the only person who had
to be told a password.

---

## If you get stuck

- A tab says "unavailable": its data source isn't connected or its check is failing.
  The morning sync's step list (the Sync button shows it) says which step was
  skipped or failed and why. Settings → Software Management shows the dashboard's
  own connection checks from the start, and the sourcing app and the rest once your
  server is listed in `config/software.json` (onboarding/SERVER.md).
- A number looks wrong: find the tab in `onboarding/TABS.md`; it says which rule
  produces that number and where the rule lives in the code.
- The tests fail after a change: the saved numbers in `tests/snapshots/` caught a
  rule change. If it was intended, regenerate and review; if not, it's a bug.
