# Server, domain and deploys

For Phase 7 of [the runbook](../ONBOARDING.md). Read [deploy/DEPLOY.md](../deploy/DEPLOY.md)
first: it explains how push-to-deploy works once this is set up.

**Ask before each step that creates or exposes something.** Creating the server,
pointing the domain and the first deploy are the user's decisions.

**Honesty note for whoever runs this:** `deploy/isdash-deploy.sh`,
`deploy/setup-git-deploy.sh` and the GitHub workflow are the original installation's
own, in use in production. The unit files in `deploy/systemd/` and
`deploy/Caddyfile.example` were written for this template, because the original's
were never kept in git. Treat those as a starting point and test each one.

## What you end up with

- One small Linux server (Ubuntu 24.04; 1 vCPU and 2 GB of memory is enough to start)
  that allows **SSH sign-in as root with a key**. The deploy scripts and the GitHub
  workflow connect as root. A provider that disables root sign-in needs that
  switched on, or the scripts adapted.
- A user `isdash` that owns the app in `/home/isdash/is-dash`.
- `is-dash.service`: the web app on `127.0.0.1:8377`.
- `is-dash-sync.timer`: the morning sync.
- Caddy in front, serving your domain over HTTPS.
- GitHub Actions: a push to `main` runs the tests, then tells the server to update.

If the sourcing app is to feed this dashboard, it must be on the **same server**
(the dashboard reads its files directly).

**Running the commands.** Several commands below feed a script to the server with
`<`. Windows PowerShell cannot do that. Run them from Git Bash (Claude's Bash tool
is Git Bash on Windows).

## 1. The server

1. Create the server with the user's hosting provider. Add the user's SSH key.
2. Set the time zone to the one the business reports in:
   `timedatectl set-timezone America/Denver` (use theirs).
3. Firewall: allow SSH, 80 and 443 only.
4. Install what is needed:
   `apt update && apt install -y python3.12-venv git caddy`

## 2. The app user and folder

```
adduser --disabled-password --gecos "" isdash
install -d -o isdash -g isdash -m 700 /home/isdash/.ssh
install -d -o isdash -g isdash /home/isdash/is-dash
```

## 3. Get the code onto the server from GitHub

In `deploy/setup-git-deploy.sh`, set `REPO_SSH` to the user's own repository, commit
and push. Then, from the user's computer, one phase at a time:

```
ssh root@SERVER 'bash -s key' < deploy/setup-git-deploy.sh
```

This makes a read-only key on the server and prints its public half. Add that to the
GitHub repository under Settings → Deploy keys (read-only). Then:

```
ssh root@SERVER 'bash -s convert' < deploy/setup-git-deploy.sh
```

On an empty folder this checks out `main`.

## 4. Python packages, settings and data folder

```
sudo -u isdash python3 -m venv /home/isdash/is-dash/.venv
sudo -u isdash /home/isdash/is-dash/.venv/bin/pip install -r /home/isdash/is-dash/requirements.txt
install -d -o isdash -g isdash -m 700 /home/isdash/is-dash/data
```

Before copying `.env` up, set in it: `APP_URL` (the public address),
`APP_PASSWORD` and `ADMIN_PASSWORD` (long random values; an empty `APP_PASSWORD`
means no sign-in at all, and the app refuses to start that way with `APP_URL` set).

Copy the filled-in `.env` to `/home/isdash/is-dash/.env` and the Google
service-account key to `/home/isdash/is-dash/data/google_service_account.json`.
Copy them with `scp`; never through the chat, never into git.

The history loaded on the user's computer in Phases 5 and 6 goes up too. **Stop the
local dashboard first** (the database keeps recent writes in a side file while the
app is running), then copy `data/isadash.sqlite`.

Files copied as root belong to root. Hand them to the app's user and lock them:

```
chown -R isdash:isdash /home/isdash/is-dash/.env /home/isdash/is-dash/data
chmod 600 /home/isdash/is-dash/.env /home/isdash/is-dash/data/google_service_account.json
```

## 5. Services

```
cd /home/isdash/is-dash
cp deploy/systemd/is-dash.service deploy/systemd/is-dash-sync.service deploy/systemd/is-dash-sync.timer /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now is-dash.service
systemctl enable --now is-dash-sync.timer
```

Check:

```
systemctl is-active is-dash.service
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8377/robots.txt     # expect 200
journalctl -u is-dash.service --since -5min | tail
systemctl list-timers is-dash-sync.timer
```

Run the sync once by hand and watch it finish before trusting the timer:

```
systemctl start is-dash-sync.service
journalctl -u is-dash-sync.service -f
```

The web service and the sync run in **separate sandboxes**. Something that works
from the Sync button can still fail in the timer. If that happens, compare them:
`systemctl cat is-dash.service is-dash-sync.service`.

## 6. Domain and HTTPS

1. The user adds a DNS **A record** for the dashboard's address pointing at the
   server's IP.
2. Put `deploy/Caddyfile.example` at `/etc/caddy/Caddyfile` with their address in
   it, then `systemctl reload caddy`.
3. Open the address in a browser: the **sign-in page**, with a padlock and your
   logo. If the dashboard itself appears with no sign-in, stop: `APP_PASSWORD` is
   empty. Take the site down until it is set.

## 7. Push-to-deploy

1. On the user's computer, make a key pair for GitHub Actions:
   `ssh-keygen -t ed25519 -N "" -C github-actions-deploy -f deploy_key`
2. Authorize its public half on the server for the deploy command only:
   ```
   ssh root@SERVER "PUBKEY='<contents of deploy_key.pub>' bash -s install" < deploy/setup-git-deploy.sh
   ```
3. In the GitHub repository, Settings → Secrets and variables → Actions, add:
   - secret `DEPLOY_SSH_KEY`: the contents of `deploy_key` (the private half)
   - secret `DEPLOY_HOST`: the server's address
   - secret `DEPLOY_KNOWN_HOSTS`: the output of `ssh-keyscan -t ed25519 SERVER`
   - variable `DEPLOY_ENABLED`: `true`
4. Delete `deploy_key` from the computer once it is in GitHub.
5. Test: push a harmless change to `main`. The Actions tab shows the tests, then the
   deploy. `ssh root@SERVER /usr/local/bin/isdash-deploy status` shows what is live.

Until `DEPLOY_ENABLED` is `true`, pushes are tested but never deployed. That is the
safe state to stay in until everything above has been checked.

## 8. Connect the sourcing app

If the company runs a sourcing app, it is connected now, on the server:
CONNECTIONS.md section 10. Then check form leads and the by-source views against it.

## 9. Backups

The whole dashboard is three things that are not in git: `.env`, the Google key, and
`data/isadash.sqlite`. Set up a daily copy of the database off the server (the
hosting provider's snapshots are the simplest), and keep a copy of `.env` in the
company's password manager.

## Optional

- **Software Management tab:** list this server and its apps in `config/software.json`
  (in your copy of the repository, then commit and push: never edited on the server)
  (for example `isdash` and `sourcing`) and install the status agent on it
  (`deploy/SOFTWARE_MGMT.md`). Recommended: one page then shows the health of the
  dashboard, its morning sync and the sourcing app.
- **Unmapped form count:** `deploy/isdash-unmapped-forms.cron`. Only with a sourcing
  app installed the same way as the original's; check its paths first.
