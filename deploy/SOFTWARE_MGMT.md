# Software Management tab — how the dashboard reaches the other droplets

> **Template note.** This describes the original company's three-server setup. The
> addresses shown (192.0.2.x) are reserved example addresses. The tab is optional:
> decide during onboarding whether you want it. Your servers and the apps on each
> go in `config/software.json` (no code change; the format and the app keys are at
> the top of `src/isadash/software.py`). With none listed, the tab shows only the
> dashboard's own connection checks. Change that file in your own copy of the
> repository, then commit and push it like any other change. Never edit it on the
> server: a deploy refuses to run while a tracked file differs there.

The Settings → Software Management tab shows the status of every company app and
runs a few allow-listed actions. It works by SSH from the dashboard box to each
droplet, **on demand only** (when the tab is opened — nothing runs on a timer).

## Pieces

| Where | What |
|---|---|
| every droplet | `/usr/local/bin/isdash-agent` (this repo: `deploy/isdash-agent.py`) — returns JSON facts; runs allow-listed actions |
| every droplet | a line in `/root/.ssh/authorized_keys` that **forces** the dashboard's key to that agent |
| dashboard box | `/home/isdash/.ssh/isdash_agent` (private key, owned by `isdash`, mode 600) + `known_hosts` |
| dashboard | `config/software.json` (which servers and apps), `src/isadash/software.py` (verdicts, SSH), `/api/software`, `/api/software/run` |

The forced-command line looks like this — `restrict` turns off pty, forwarding
and rc files, and `command=` means the key can run the agent and nothing else:

```
restrict,command="/usr/local/bin/isdash-agent" ssh-ed25519 AAAA... isdash-agent
```

## Provisioning (done 2026-09-14; repeat for a new droplet)

```bash
# 1. dashboard box, as isdash — the private key never leaves this host
sudo -u isdash mkdir -p /home/isdash/.ssh && chmod 700 /home/isdash/.ssh
sudo -u isdash ssh-keygen -t ed25519 -N "" -C isdash-agent -f /home/isdash/.ssh/isdash_agent
PUB=$(cat /home/isdash/.ssh/isdash_agent.pub)

# 2. each droplet (including the dashboard's own, for the sourcing app)
scp deploy/isdash-agent.py root@<ip>:/usr/local/bin/isdash-agent
ssh root@<ip> 'chmod 755 /usr/local/bin/isdash-agent; grep -q isdash-agent /root/.ssh/authorized_keys || echo "restrict,command=\"/usr/local/bin/isdash-agent\" '"$PUB"'" >> /root/.ssh/authorized_keys'

# 3. dashboard box: pin every host key so the client never prompts or writes
sudo -u isdash bash -c 'ssh-keyscan -t ed25519 192.0.2.10 192.0.2.20 192.0.2.30 > /home/isdash/.ssh/known_hosts'
chmod 600 /home/isdash/.ssh/known_hosts

# 4. test from the dashboard box
sudo -u isdash ssh -i /home/isdash/.ssh/isdash_agent root@<ip> status | head -c 300
```

Optional `.env` overrides (defaults shown): `SOFTWARE_SSH_KEY=/home/isdash/.ssh/isdash_agent`,
`SOFTWARE_KNOWN_HOSTS=/home/isdash/.ssh/known_hosts`, `SOFTWARE_SSH_USER=root`.

## Updating the agent

Edit `deploy/isdash-agent.py`, then `scp` it to every droplet again. Adding an
action = adding it to `ACTIONS` in the agent **and** to that app's `actions`
in `software.py`; the dashboard refuses anything not in both lists.

## Things the verdict logic deliberately knows

- Red Note only runs 06:00–20:00 PT; overnight it reads **idle**, not down.
- The Podium sync logs `ERROR` for every "contact not found" — that is its
  designed skip path, so health reads the DB counters, not the log.
- GCLID's pending/failed upload counts include the deliberately held backfill.
- Sourcing channel thresholds (18/18/30/36 h) mirror its own hourly check.


## Agent v3 — Missed Call Texter (2026-10-19)

`app_mct()` reports `/home/mctext/missed-call-texter` on 192.0.2.20: service state,
the running mode from the app's own start line (`starting — LIVE` / `DRY RUN`),
config.yaml's `dry_run`, last poll ("Tick complete"), outcome counts for 24h / 7d,
stuck/retrying errors, send problems, last alert, and the 12 newest calls with the
phone cut to the last 4 digits.

Actions: `mct.pause` / `mct.resume` flip only the `dry_run:` line of config.yaml
(owner/mode kept, atomic replace), restart the service and confirm the mode from
the new start line — the app's own documented pause. Paused = still detecting and
recording who it WOULD text; resuming never texts those (the app's `catch-up`
command can, from the server). `mct.restart` restarts the unit.

## A Podium client secret was changed

Every app that signs in with the same Podium developer app breaks at once when a new
client secret is generated in Podium's developer portal: Podium answers
`401 invalid_client`. Give the dashboard its own Podium developer app so that no one
else's change can do this. If it happens: put the new secret in
`PODIUM_CLIENT_SECRET` in the `.env` of each app that uses that Podium app and restart
each. Anything missed while Podium was refused is not caught up by itself.

## Agent v4 — a dead Podium sign-in is visible (2026-11-20)

During that outage this tab said the Podium sync was OK for 28 hours. Three causes, three fixes:

- **Sync card.** The sync records a failed Podium lookup as its normal "not in Podium"
  skip, so errors stayed 0. The agent now reports customers *found* in Podium vs skipped
  for the last 2 hours (`recent_2h`), the last time one was found (`last_reached`),
  `skipped_24h`, and the newest sign-in refusal in the journal (`auth_fail`).
  `software.py` warns when ≥ 20 were skipped with under a fifth as many found
  (normal is ~50 found per skip), or on a refusal in the last 30 minutes.
- **24-hour counts.** `audit_log.ts` is ISO text; the old `ts >= datetime('now','-1 day')`
  compared a `T` with a space and counted the whole of yesterday. Cutoffs are ISO now.
- **Texter card.** "Gave up after 5 tries" counts the last 7 days only (`stuck_errors_7d`),
  and the newest failure's text (`last_error`, phones cut to 4 digits) lets the card say
  "Podium is rejecting this app's sign-in" until a text goes out again.

The dashboard's own row ("Podium — calls & conversations") now signs in to Podium for
real when the tab opens (`podium.auth_problem`) instead of judging by stored data, and
`podium.py` raises `PodiumAuthError` with Podium's reason rather than "kept failing".
`software.py` still reads a v3 agent (it falls back to the old facts).

GOTCHA: the agent must have LF line endings — a CRLF shebang
(`/usr/bin/env: 'python3'`) silently kills `status` on every box.
