# SWB-RL single-user AI match deployment

Public URL: **https://swb-rl.jkdv1.net/**

## Layout

| Component | Location / address |
| --- | --- |
| Upstream checkout | `/home/pm/workspace/swb-rl` |
| Deployment worktree (this directory's parent) | `/home/pm/workspace/swb-rl-deployment` |
| Python inference service | Docker `swb-rl-api-1`, `127.0.0.1:8765` |
| Production vinext UI | Docker `swb-rl-ui-1`, `127.0.0.1:3018` |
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

Both application ports listen only on loopback. nginx uses host networking to
reach them. The API and UI run as UID/GID 1000, have healthchecks, rotate logs,
and use `restart: unless-stopped`. The source tree is read-only in production;
only the match-history subdirectory is writable.

## Source and model versions

- Upstream: https://github.com/jacklee12312/SWB-RL
- Deployed source: `193e704` (`docs: add Simplified Chinese README`).
- Research release: `league-g001-resume`; `scripts.bootstrap` verifies every
  downloaded archive's size and SHA-256 against `releases/latest.json`.
- Six published generation-001 policies (`seed_20260903`–`seed_20260908`),
  defaulting to `seed_20260903` (1,251,592 learner decisions).
- Eight validated fixed-deck profiles are selectable in the existing UI.
- CPU-only PyTorch 2.10.0; no local training or GPU is required.

The release's league configs contain Windows-only external-opponent manifest
paths. The simulator constructs a `PPOTrainer` on load, even for human-vs-AI
inference. `prepare_inference.py` exports **separate inference-only files**
with training-opponent dependencies disabled. Every policy tensor is compared
with `torch.equal` after serialization, and experiment versions remain exact.
Source SHA-256 and learner-step provenance are embedded. The original release
files are preserved; the exports omit optimizer/trajectory state and cannot be
used to resume training. The simulator retains all upstream version checks.

## Recreate the environment

The paths below are the current server paths. Run as `pm` (UID/GID 1000), with
Docker Compose and Node.js 22+ available. `SWB_SOURCE` can override the source
mount location; set it consistently on every application Compose command.

```sh
# First checkout only; don't overwrite a checkout with local work.
git clone https://github.com/jacklee12312/SWB-RL.git /home/pm/workspace/swb-rl
git -C /home/pm/workspace/swb-rl checkout 193e704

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
docker compose -f swb-rl/compose.yaml build api
docker run --rm \
  -v /home/pm/workspace/swb-rl:/app \
  -v /home/pm/workspace/swb-rl-deployment/swb-rl:/deploy:ro \
  swb-rl-api:local python /deploy/prepare_inference.py
docker compose -f swb-rl/compose.yaml up -d --wait --wait-timeout 180
```

The empty `NEXT_PUBLIC_SWB_API_BASE` is **build-time configuration**. It makes
browser API and image requests use the same HTTPS origin as the UI. Rebuild
after changing it. Never use the development server for public serving.

## DNS, first certificate, and nginx

DNS A record: `swb-rl.jkdv1.net` → `210.131.219.238`.

The root Compose file mounts this deployment worktree's nginx configuration as
an additional `conf.d/swb-rl.conf`. Existing nginx sites keep their own config
and mounts. On a new server, before the certificate exists, use the HTTP-only
bootstrap configuration; it serves ACME challenges and returns 503 elsewhere:

```sh
SWB_NGINX_CONF=/home/pm/workspace/swb-rl-deployment/swb-rl/nginx-http.conf \
  docker compose -f /srv/compose.yaml run --rm --no-deps -T nginx nginx -t
SWB_NGINX_CONF=/home/pm/workspace/swb-rl-deployment/swb-rl/nginx-http.conf \
  docker compose -f /srv/compose.yaml up -d --no-deps nginx
docker compose -f /srv/compose.yaml run --rm -T certbot certonly \
  --webroot --webroot-path /var/www/certbot \
  --cert-name swb-rl.jkdv1.net -d swb-rl.jkdv1.net \
  --non-interactive --agree-tos --register-unsafely-without-email

# After successful certificate issuance, the default mount uses HTTPS:
docker compose -f /srv/compose.yaml run --rm --no-deps -T nginx nginx -t
docker compose -f /srv/compose.yaml up -d --no-deps nginx
```

Certificates stay in ignored `/srv/certbot/conf/`. The existing twice-daily
`/srv/scripts/renew-certificates.sh` cron handles renewal and nginx reload for
this certificate too. HTTP redirects to HTTPS after bootstrap.

Changing a **mount path** requires container recreation with `up -d`.
For ordinary in-place nginx config edits, validate and reload:

```sh
docker compose -f /srv/compose.yaml exec -T nginx nginx -t
docker compose -f /srv/compose.yaml exec -T nginx nginx -s reload
```

## Operations and verification

```sh
# From the deployment worktree:
docker compose -f swb-rl/compose.yaml ps
docker compose -f swb-rl/compose.yaml logs --tail 100 api ui
docker compose -f swb-rl/compose.yaml restart api ui
docker compose -f swb-rl/compose.yaml up -d --wait --wait-timeout 180

docker run --rm \
  -v /home/pm/workspace/swb-rl-deployment/swb-rl:/deploy:ro -w /deploy \
  swb-rl-api:local python -m unittest -v test_prepare_inference

# Starts and completes a NEW match: run when nobody is playing.
python3 swb-rl/smoke_api.py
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
Container healthchecks and automatic restart are verified without rebooting
the shared server.
