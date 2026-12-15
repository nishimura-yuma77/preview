# Publication withdrawal and dependency updates — 2026-12-13

> この文書は公開停止・依存修正・移行時点の履歴です。その後のユーザー依頼による日本語版の公開再開は [REPUBLISH.md](REPUBLISH.md)、現在の運用は [README.md](README.md) を参照してください。

Application source update: [private SWB-RL draft PR #1](https://github.com/nishimura-yuma77/swb-rl-private/pull/1),
commit `01a25cc`. Infrastructure changes update
[preview draft PR #17](https://github.com/nishimura-yuma77/preview/pull/17).

The source history and security branch have been copied to an independent
private repository and verified with a fresh clone. The old public fork's
deletion and the planned private-repository rename are pending `delete_repo`
authorization; the user deferred approval. See [README.md](README.md#repository-migration-status).

## Current state

**The application is not public.** HTTP and HTTPS requests for
`swb-rl.jkdv1.net` return **410 Gone**. This includes `/`, `/api/health`,
`/api/state`, `/api/new-match`, and `/api/history`. nginx no longer has proxy
routes to either application service. HTTP ACME challenges are retained for
certificate renewal.

API/UI containers were stopped and removed. Both services now require the
explicit `local` Compose profile and have `restart: "no"`; ordinary startup or
Docker daemon restart cannot bring the removed services back. Local checks
temporarily started loopback-only services, then removed them and the temporary
loopback reverse proxy. Public routing remained disabled throughout testing.
Downloaded models, source, images, and persisted history were retained.

## Dependency changes

| Component | Before | After |
| --- | --- | --- |
| Node container runtime | 24.22.2 | 24.24.0 (2026-12-07 security release) |
| Next.js / eslint-config-next | 16.3.0 | 16.5.1 |
| React / React DOM / react-server-dom-webpack | 19.2.8 | 19.3.1 |
| vinext | 0.0.50 | 1.4.8 |
| Vite | 8.2.0 | 8.4.2 |
| RSC plugin | 0.5.26 | 0.5.41 |
| Cloudflare Vite plugin | 1.51.0 | 1.72.2 |
| Wrangler | 4.119.0 | 4.173.1 |
| Undici overrides | global 7.29.0 | 7.30.1 / 8.14.1, preserving each consumer's major version |
| satori's fflate | 0.7.4 | scoped override 0.7.5 |
| CPU PyTorch | 2.10.0 | 2.13.0 |
| Pillow | 12.3.0 | 13.0.0 |
| filelock | 4.2.4 | 4.5.3 |
| setuptools | 78.1.0 | 84.2.1 |

Compatible transitive updates are recorded in `simulator-ui/package-lock.json`.
The fflate override uses a patched release on its existing 0.7 line, rather
than accepting npm's suggested vinext downgrade. Python project constraints
were also raised so the bootstrap path cannot retain the vulnerable versions.
The runtime image was rebuilt with the updated packages.

The vinext update changes the build target's output contract. Self-hosted
builds now default to Node and export a Web Request handler. The rendered-HTML
test exercises that handler directly. Workers builds explicitly select
`SWB_RUNTIME=cloudflare`; no Workers-only imports are included in the Node
build. The visible application UI was not changed.

## Audit results

- **npm audit: 31 findings → 0**, including Critical 3 → 0 and High 16 → 0.
  Verified again after clean `npm ci --ignore-scripts`, with development and
  production dependencies included. No advisories were ignored.
- The initial installed-package **pip-audit** reported **77 findings in three
  packages** (filelock, Pillow, setuptools). Updated-image audit reported no
  known vulnerabilities in those packages.
- That installed-package scan skips the `torch` CPU wheel because its local
  `+cpu` version is absent from PyPI. The old upstream `torch==2.10.0` release
  separately reported `PYSEC-2026-139` and `GHSA-rrmf-rvhw-rf47` in PyPI advisory
  metadata; the selected `torch==2.13.0` release did not.
- `audit_python.py` now audits **all installed distribution versions**, mapping
  only `torch 2.13.0+cpu` to upstream `torch==2.13.0`. This complete normalized
  scan also returned **No known vulnerabilities found**, with no torch skip
  and no ignored advisories. `pip check` reports no broken requirements.

Reproduce the Python audit in a disposable container:

```sh
docker run --rm --user root \
  -v /home/pm/workspace/swb-rl-deployment/swb-rl:/deploy:ro \
  swb-rl-api:local sh -c \
  'pip install --quiet --no-cache-dir pip-audit && python /deploy/audit_python.py'
```

These are npm/PyPI advisory checks of the dependency versions on this date,
not a claim that every OS package or custom CPU-wheel implementation has been
audited. The public endpoint remains disabled independently of audit results.

## Verification

- `npm ci --ignore-scripts`, `npm audit --audit-level=low`: passed (0 findings).
- `NEXT_PUBLIC_SWB_API_BASE='' npm test`: Node-target production build and
  both rendered-HTML tests passed.
- `npm run lint`: passed.
- Rendered-HTML tests also passed in the patched Node 24.24.0 container.
- Inference-export tests: 3 passed with PyTorch 2.13.0.
- Local real-AI smoke game: seed 7, completed at turn 13, 32 recorded actions,
  AI winner, no truncation. PNG delivery and illegal-action 400 verified.
  Record: `20261213T144816950578Z-4e560a41`.
- Chromium browser smoke against a temporary **loopback-only** proxy on 3019:
  new game, four actions, AI continuation, images, and history succeeded;
  no page errors or failed requests. Repeated with the patched Node image.
  Latest record: `20261213T145203114779Z-e0ae5ba0`.
- `nginx -t` and Compose configuration validation passed. The default Compose
  profile selects no application services.
- External-DNS HTTPS checks returned 410 for UI, health, state, and history.
  Existing `jkdv1.net` still returns 200.

The optional whole-template `npx tsc --noEmit` check does not pass: the
Cloudflare/D1 example scaffold references absent `cloudflare:workers` types,
Workers binding globals, and `drizzle-kit`. Those template files are not used
by the self-hosted app. This is recorded separately from the successful
production build, rendered-app tests, and lint.

The full Python suite was run with the updated runtime image:

```text
python -m unittest discover -s tests -v
Ran 3042 tests in 660.799s
FAILED (errors=6, skipped=3)
```

This is **3,033 passes, six errors, three skips, and no assertion failures**.
The six errors are the same Windows-style research-artifact paths observed
before the dependency update, listed in [VERIFICATION.md](VERIFICATION.md).
No new full-suite failures were observed. The suite is not reported as fully
passing. Logs remain in stopped container `swb-rl-security-tests`.
The Python compile check also passed.
