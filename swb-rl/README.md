# SWB-RL single-user AI match deployment

**Publication withdrawn.** `https://swb-rl.jkdv1.net/` returns **410 Gone** for
the UI and all API paths. The API/UI containers are removed. Models, images,
source, and match history are retained. See [SECURITY.md](SECURITY.md) for the
dependency updates and verification results.

## Layout

| Component | Location / address |
| --- | --- |
| Private source checkout | `/home/pm/workspace/swb-rl` |
| Deployment worktree (this directory's parent) | `/home/pm/workspace/swb-rl-deployment` |
| Python inference service (local profile only) | `127.0.0.1:8765` |
| Production vinext UI (local profile only) | `127.0.0.1:3018` |
| HTTPS / reverse proxy | Existing `/srv/compose.yaml` nginx service |
| Images | Upstream checkout `data/card_images/` |
| Original release files | Upstream checkout `data/checkpoints/` |
| Inference-only policies | Upstream checkout `data/checkpoints/web_inference/` |
| Persisted match histories | Upstream checkout `data/match_history/` |

This is the existing upstream **single-user** simulator. All browsers share
one match. Refreshing the page reconnects to that in-memory match; starting a
new match abandons the previous one. Restarting the API loses the live match,
but saved history JSON remains on the host. There is no multi-user session
separation. The existing Chinese-language UI is used unchanged.

Both application ports listen only on loopback when explicitly started with
`--profile local`. The API and UI run as UID/GID 1000, have healthchecks, rotate
logs, and use `restart: "no"`. Ordinary Compose startup does not start them.
The source tree is read-only; only the match-history subdirectory is writable.
nginx contains no upstream/proxy routes for this application, so starting local
services does not restore public access.

## Source and model versions

- Upstream: https://github.com/jacklee12312/SWB-RL
- Original source baseline: `193e704`; security updates are on
  `fix/security-dependencies` at `01a25cc` in
  https://github.com/nishimura-yuma77/swb-rl-private (draft PR #1).
- Research release: `league-g001-resume`; `scripts.bootstrap` verifies every
  downloaded archive's size and SHA-256 against `releases/latest.json`.
- Six published generation-001 policies (`seed_20260903`–`seed_20260908`),
  defaulting to `seed_20260903` (1,251,592 learner decisions).
- Eight validated fixed-deck profiles are selectable in the existing UI.
- CPU-only PyTorch 2.13.0; no local training or GPU is required.

The release's league configs contain Windows-only external-opponent manifest
paths. The simulator constructs a `PPOTrainer` on load, even for human-vs-AI
inference. `prepare_inference.py` exports **separate inference-only files**
with training-opponent dependencies disabled. Every policy tensor is compared
with `torch.equal` after serialization, and experiment versions remain exact.
Source SHA-256 and learner-step provenance are embedded. The original release
files are preserved; the exports omit optimizer/trajectory state and cannot be
used to resume training. The simulator retains all upstream version checks.

## Repository migration status

The active development repository is the independent **private** repository
`nishimura-yuma77/swb-rl-private` (`isFork=false`). Its two branches and release
tag preserve the original 239-commit history, including security fix `01a25cc`.
A fresh bare clone passed `git fsck --full`; all branch/tag object IDs and the
reachable commit count match the original checkout. Draft security PR #1 was
recreated at https://github.com/nishimura-yuma77/swb-rl-private/pull/1.

Local `origin` points to the private repository; the public original remains
available as the read-source remote `upstream`. The old writable `fork` remote
was removed. Application code, models, and saved histories were not changed by
the migration.

Deleting the old public fork `nishimura-yuma77/SWB-RL` was rejected with HTTP 403
because the GitHub credential lacks `delete_repo`. The user deferred additional
authorization, so **the public fork still exists** and the private repository
has **not** been renamed to `SWB-RL`. Both actions are pending that approval.
The pending device-authorization process was stopped. Web publication remains
withdrawn independently of repository visibility.

## Recreate the environment

The paths below are the current server paths. Run as `pm` (UID/GID 1000), with
Docker Compose and Node.js 22+ available. `SWB_SOURCE` can override the source
mount location; set it consistently on every application Compose command.

```sh
# First checkout only; don't overwrite a checkout with local work.
git clone --branch fix/security-dependencies git@github.com:nishimura-yuma77/swb-rl-private.git /home/pm/workspace/swb-rl
git -C /home/pm/workspace/swb-rl checkout 01a25cc

# From /home/pm/workspace/swb-rl:
python3 -u -m scripts.bootstrap --release latest
python3 -u -m scripts.download_card_images --workers 4
mkdir -p data/match_history

# From /home/pm/workspace/swb-rl/simulator-ui:
npm ci
NEXT_PUBLIC_SWB_API_BASE='' npm run build
node --test tests/rendered-html.test.mjs
npm run lint

# From /home/pm/workspace/swb-rl-deployment:
docker compose -f swb-rl/compose.yaml --profile local build api
docker run --rm \
  -v /home/pm/workspace/swb-rl:/app \
  -v /home/pm/workspace/swb-rl-deployment/swb-rl:/deploy:ro \
  swb-rl-api:local python /deploy/prepare_inference.py
docker compose -f swb-rl/compose.yaml --profile local up -d --wait --wait-timeout 180
# Shut down again when local verification is finished:
docker compose -f swb-rl/compose.yaml --profile local down
```

The empty `NEXT_PUBLIC_SWB_API_BASE` is **build-time configuration**. It makes
browser API and image requests use the same HTTPS origin as the UI. Rebuild
after changing it. Never use the development server for public serving.

## Withdrawn public endpoint and nginx

DNS A record: `swb-rl.jkdv1.net` → `210.131.219.238`.

The root Compose file mounts this deployment worktree's nginx configuration as
an additional `conf.d/swb-rl.conf`. It returns 410 for HTTP and HTTPS and has no
application proxy. Existing sites retain their config and mounts. ACME requests
remain available on HTTP so the existing certificate-renewal cron still works.
Do not restore proxy routes or public access without a new user request.

If restoring this infrastructure on a server without a certificate, the
HTTP-only bootstrap config serves ACME challenges and returns 503 elsewhere:

```sh
SWB_NGINX_CONF=/home/pm/workspace/swb-rl-deployment/swb-rl/nginx-http.conf \
  docker compose -f /srv/compose.yaml run --rm --no-deps -T nginx nginx -t
SWB_NGINX_CONF=/home/pm/workspace/swb-rl-deployment/swb-rl/nginx-http.conf \
  docker compose -f /srv/compose.yaml up -d --no-deps nginx
docker compose -f /srv/compose.yaml run --rm -T certbot certonly \
  --webroot --webroot-path /var/www/certbot \
  --cert-name swb-rl.jkdv1.net -d swb-rl.jkdv1.net \
  --non-interactive --agree-tos --register-unsafely-without-email

# After successful certificate issuance, the default mount keeps HTTP/HTTPS 410:
docker compose -f /srv/compose.yaml run --rm --no-deps -T nginx nginx -t
docker compose -f /srv/compose.yaml up -d --no-deps nginx
```

Certificates stay in ignored `/srv/certbot/conf/`. The existing twice-daily
`/srv/scripts/renew-certificates.sh` cron handles renewal and nginx reload for
this certificate too. The certificate does not enable application access.

Changing a **mount path** requires container recreation with `up -d`.
For ordinary in-place nginx config edits, validate and reload:

```sh
docker compose -f /srv/compose.yaml exec -T nginx nginx -t
docker compose -f /srv/compose.yaml exec -T nginx nginx -s reload
```

## Operations and verification

```sh
# From the deployment worktree:
docker compose -f swb-rl/compose.yaml --profile local ps
docker compose -f swb-rl/compose.yaml --profile local up -d --wait --wait-timeout 180
docker compose -f swb-rl/compose.yaml --profile local logs --tail 100 api ui

docker run --rm \
  -v /home/pm/workspace/swb-rl-deployment/swb-rl:/deploy:ro -w /deploy \
  swb-rl-api:local python -m unittest -v test_prepare_inference

# Starts and completes a NEW match: run when nobody is playing.
python3 swb-rl/smoke_api.py --url http://127.0.0.1:8765
docker compose -f swb-rl/compose.yaml --profile local down
```

The smoke test checks API health, model/deck availability, hidden AI hand,
image PNG delivery, rejection of illegal actions, real AI inference through
match completion, and persisted history. For a local-only test use
`--url http://127.0.0.1:8765`.

For upstream Python verification (source mount writable for test artifacts):

```sh
docker run --rm -e PYTHONPYCACHEPREFIX=/tmp/pycache \
  -v /home/pm/workspace/swb-rl:/app swb-rl-api:local \
  python -m unittest discover -s tests -v
docker run --rm -e PYTHONPYCACHEPREFIX=/tmp/pycache \
  -v /home/pm/workspace/swb-rl:/app swb-rl-api:local \
  python -m compileall -q swb scripts tests
```

Back up `data/match_history/` for game records. Model and image files can be
downloaded again using the pinned source/release; they are not committed here.
Automatic application restart is disabled. The shared server has not been
rebooted as part of the verification.
