# Deployment verification — 2026-12-13

**Historical record of the initial deployment.** Publication was subsequently
withdrawn, then resumed on user request. See [REPUBLISH.md](REPUBLISH.md) for
the current Japanese deployment and [SECURITY.md](SECURITY.md) for the earlier
dependency-update and withdrawal record.

## Result

The single-user AI simulator is deployed at **https://swb-rl.jkdv1.net/**.
Both application containers are healthy; the existing nginx site configuration
test passes. Source code and UI in the upstream SWB-RL checkout have no tracked
changes. Deployment code is maintained in this preview-repository worktree.

## Passed checks

| Check | Result |
| --- | --- |
| Release installation | All five `league-g001-resume` archives size/SHA-256 verified by upstream bootstrap |
| Image download | 1,912 PNG texture assets fetched, no download failures |
| Policy exports | Six generation-001 policies, every saved tensor unchanged and experiment versions preserved |
| Export behavior tests | 3 passed, including original-file preservation and unknown-schema rejection |
| Frontend | `NEXT_PUBLIC_SWB_API_BASE='' npm run build`, 2 rendered-HTML tests, `npm run lint` passed |
| Python syntax | `python -m compileall -q swb scripts tests` passed in the runtime image |
| Compose | Both application and `/srv` Compose configurations validate |
| nginx | `nginx -t` passed with the additional HTTPS server |
| DNS / public TLS | Cloudflare resolver returns `210.131.219.238`; a container using that resolver fetched the public HTTPS health endpoint with certificate validation (200) |
| Certificate | Let's Encrypt issued `swb-rl.jkdv1.net`, expiry 2027-03-13 |
| HTTP redirect | Public HTTP returns 301 to the HTTPS URL |
| Model selection | All six policies loaded without compatibility warnings; a real human action and AI continuation succeeded after every switch |
| API game | Seed 7, 7 human actions / 32 recorded actions, completed at turn 13 with AI winner, no truncation |
| API boundaries | AI hand hidden, real PNG served, illegal action -1 rejected with 400 |
| Browser | Chromium/Playwright: HTTPS load, new game, four human decisions, AI response, images, history drawer; no page errors or failed requests |
| Responsive display | Desktop 1440×1100 and mobile 390×844 screenshots inspected |
| Restart | Restarted API and UI; both returned healthy, completed history remained available (200) |
| Existing sites | `jkdv1.net` 200, `storybook.jkdv1.net` 200, professor preview still requires authentication (401) |

Browser screenshots are local verification artifacts:
`/tmp/opencode/swb-browser/desktop.png` and `mobile.png`.
The browser used an explicit hostname/IP mapping because this host's resolver
still cached the former negative DNS answer; the separate public HTTPS check
used normal DNS via Cloudflare, without a hostname/IP override.

The completed API smoke record is:
`data/match_history/20261213T140903739374Z-40053c02.json` in the upstream checkout.
The browser smoke record is:
`data/match_history/20261213T141045831153Z-80f6007f.json`.

## Upstream full-suite result

Executed in the final runtime image, with the release assets installed:

```text
python -m unittest discover -s tests -v
Ran 3042 tests in 649.775s
FAILED (errors=6, skipped=3)
```

There were **3,033 passes, six errors, three skips, and no assertion failures**.
All six errors are untouched upstream research-artifact checks that use Windows
backslashes as path separators on Linux:

1. `test_ppo_league_uniform_pool.PPOLeagueUniformPoolTests.test_saved_report_is_byte_stable`
2. `test_training_speed_stage_2_3.TrainingSpeedStage23Tests.test_checkpoint_and_profiler_artifacts_are_integrity_checked`
3. `test_training_speed_stage_2_6.TrainingSpeedStage26AForward001Tests.test_saved_sdpa_gate_proves_backend_and_rejection`
4. `test_training_speed_stage_2_6.TrainingSpeedStage26ANet001Tests.test_saved_micro_covers_all_batches_and_profiler`
5. `test_training_speed_stage_2_6.TrainingSpeedStage26ANet002Tests.test_saved_micro_is_exact_and_buffers_are_non_persistent`
6. `test_training_speed_stage_2_6.TrainingSpeedStage26ANet003Tests.test_saved_micro_is_exact_and_reduces_round_calls`

For example, the first error tries to open the literal Linux filename
`/app/data\checkpoints\league_smoke\uniform_10k_clustered_wait1.pt`.
These are not the exported production policies. Model loading, simulator tests,
and the live deployment checks passed. The complete suite is **not** reported
as passing. Logs remain in the stopped Docker container `swb-rl-tests-final`.

An earlier test run found that an unmapped UID caused PyTorch's username-based
cache initialization to fail and that the slim image lacked Git for audit
tests. The final image creates UID 1000 as a named user and installs Git;
neither error recurred in the final full-suite run.

## Boundaries / not verified

- Only single-user operation is provided; no separate browser/user sessions.
- The shared server was not rebooted. Container restart and persisted history
  were tested; Docker's restart policy is `unless-stopped` for API and UI.
- Certificate renewal is covered by the existing twice-daily Certbot cron;
  a renewal dry run was not performed.
- Long-duration AI-strength or training benchmarks were not run. These are the
  published research models; no new policy training was performed.
- `/srv` already had unrelated changes and divergent local commits. Only the
  new nginx mount was added to its live Compose file. Commit/PR work uses the
  independent `feat/swb-rl-deployment` worktree based on `origin/main`.
