# Step 23 — local service manager

Run in the existing classpulse-staging worktree; no new environment or data initialization.

## Migrate once from manual terminals

1. Keep original Flask 5000, original ngrok (if still running), and the current external Cloudflare quick tunnel pointing to 127.0.0.1:18080 running.
2. Stop only the previous manually launched tester Flask 5001, Streamlit 8502, Caddy 18080, official bridge 5002, and automatic worker. Do not kill processes by port or stop unrelated terminals.
3. Confirm data/friend-e2e.env and data/official-bridge.env are mode 600, select the same existing isolated data directory and HTTPS origin, and have different OA credentials but the same LINE Login channel. The launcher reads these files without rewriting them.
4. Run:

    bash classpulse.sh start

Keep this terminal open. The launcher verifies the original 5000 webhook with an empty signed event, validates Caddy, starts five owned staging services and verifies local HTTP readiness, the public run-specific readiness marker and both public signed empty webhook routes. If any managed child exits, the supervisor stops its other children. Existing legacy Flask and external tunnel are never terminated.

In a second terminal, from the same worktree:

    bash classpulse.sh status
    bash classpulse.sh logs
    bash classpulse.sh logs worker
    bash classpulse.sh stop

Ctrl+C or stop shuts down owned children only. No PID taken from disk is signalled. Logs and run state stay in ignored data/local-launcher; do not upload logs or environment files. Status is local HTTP/process readiness, not proof of phone delivery or OAuth success.

## When the old tunnel no longer exists

    bash classpulse.sh start --new-tunnel

The launcher owns this new tunnel and discovers its generated origin. It supplies the same origin to all managed services in memory, without modifying dotenv files. It prints the exact tester webhook, original official webhook and LINE Login callback. Update the appropriate LINE Developers settings, verify both webhooks, and test login with the new URL. Then, in a second terminal:

    bash classpulse.sh activate

This enables the automatic worker only after operator confirmation. The launcher cannot change LINE Console settings or independently verify that the operator did. Old URLs and host-only browser sessions cannot be reused at a new origin. A managed quick tunnel stops with its supervisor; a subsequent new-tunnel launch will require new Console settings again.

## Fixed ngrok endpoint — local recovery (2026-11-30)

The Mac recovery used the account's existing fixed ngrok developer domain instead of an expired Quick Tunnel. The local signed probe and Launcher startup passed. **The stock repository still restricts origins to trycloudflare.com.** The successful installation has a local exact-origin allowlist change in `deploy/local_service_manager.py` and matching private configuration; this is not a portable feature yet. See [Issue #26](https://github.com/joeuser-max/python-14-studybot/issues/26). Do not switch a working installation or pull over local changes merely to read this guide. No personal domain or credentials belong in Git.

Prerequisites: previously configured Legacy and staging worktrees, existing isolated data, Python environments, Caddy, ngrok account with an assigned HTTPS domain, and the reviewed local compatibility change. Preserve backups privately (restrict permissions) and stop the owned Launcher before changing configuration. The two private env files must use the same exact HTTPS origin, distinct OA credentials and the same Login channel. Do not disable origin validation, signature checks or LINE authentication. For a clean clone, use the supported Quick Tunnel procedure until fixed-origin support is implemented.

### Restart an already configured fixed-domain installation

Use separate Terminal windows; keep A, B and C running. Substitute your own assigned ngrok domain for the example placeholder below.

**A — Legacy Flask** (original project directory; adjust path to your installation):

```bash
cd "$HOME/Desktop/python-14-studybot"
env -u LINE_CHANNEL_SECRET \
    -u LINE_CHANNEL_ACCESS_TOKEN \
    -u LINE_BINDING_CODE \
    -u CLASSPULSE_DATA_DIR \
    .venv/bin/python -m flask --app line_bot:create_app run \
    --host 127.0.0.1 --port 5000
```

This avoids the observed inherited-variable conflict with dotenv's default non-overwrite behavior. The four variables are removed only for the new process. The original private .env and data are not edited. A successful HTTP health response alone does not validate the webhook secret.

**B — ngrok** (stop only an obsolete endpoint you own first, if one is already using the same domain):

```bash
ngrok http 127.0.0.1:18080 \
  --url=https://YOUR_ASSIGNED_DOMAIN.ngrok-free.dev --inspect=false
```

Do not pool the old 5000 endpoint with the new 18080 endpoint. Caddy routes POST /webhook to Tester and POST /webhook/classpulse to the Official Bridge, which forwards legacy events as appropriate to the original Flask. Keep the original Flask running. A brief 502 before Caddy starts is expected.

**C — staging Launcher**:

```bash
cd "$HOME/classpulse-staging"
.venv/bin/python - <<'PY'
from deploy.local_service_manager import load_configs, signed_probe
_, official = load_configs()
ok = signed_probe("http://127.0.0.1:5000/webhook", official["LINE_CHANNEL_SECRET"])
print("Signed probe:", "PASS" if ok else "FAIL")
raise SystemExit(0 if ok else 1)
PY
```

Only after PASS:

```bash
bash classpulse.sh start
```

Do not add --new-tunnel; it requests another Quick Tunnel. External mode does not require activate. On first migration, coordinate a brief service interruption, update the LINE Console before starting the worker: Tester /webhook, Official /webhook/classpulse, LINE Login /auth/line/callback, all on the same fixed origin. After startup, verify both Webhooks, actual LINE Login and reminders. Subsequent restarts on the unchanged origin do not require URL changes. Browser users may see an ngrok free-tier warning; test actual login rather than bypassing security controls.

### Diagnosis before restarting

| Symptom | Check / action |
| --- | --- |
| 5000 returns 403, Server: AirTunes | `lsof -nP -iTCP:5000 -sTCP:LISTEN`; start original Flask; if bind fails, disable AirPlay Receiver in macOS settings. Do not kill system processes. |
| 5000 /health returns 200 but signed probe fails | Check actual signed HTTP response; 401 from Werkzeug means the signature was rejected. Verify both private configurations without displaying secrets, then restart Legacy with clean environment (A). Do not change tokens blindly. |
| pytest fixture raises "Unset tester allowlist for internal mode" | Run `env -u CLASSPULSE_FRIEND_INTERNAL -u CLASSPULSE_STAGING_TEST_USERS .venv/bin/python -m pytest -q`. Do not remove the safety guard. |
| ERR_NGROK_334 | Existing endpoint owns the domain. Stop the owned old ngrok process, verify it is gone, then start B. |
| LINE 502 | Check `bash classpulse.sh status`, then local 18080 /health and fixed public /health. Confirm ngrok forwards to 18080; do not repeat Verify before backend readiness. |
| Quick Tunnel process running but DNS fails / Unauthorized: Tunnel not found | Local health is not public health; inspect logs and stop stale managed launcher. |
| Quick Tunnel provisioning 429 | Avoid repeated requests; exact limit and reset time are not established. Prefer a configured fixed endpoint when available. |
| Managed service exited | Inspect `bash classpulse.sh logs` and foreground error before another attempt; preserve relevant diagnostics locally. |

For public health testing with ngrok, use `curl -i -H "ngrok-skip-browser-warning: true" https://YOUR_ASSIGNED_DOMAIN.ngrok-free.dev/health`. This diagnostic does not prove real browser OAuth or message delivery. Keep raw logs private. Check `status` from a separate window and verify the three prerequisites remain running.

Recovery evidence: the actual local signed probe passed, the Launcher printed its fixed web origin and "Managed services running". This covers startup readiness, signed empty public webhook checks and worker startup; full real LINE/OAuth, reboot persistence and dual-account acceptance are still pending. The 234-pass/7-error test run was traced to an environment guard; a later user confirmation did not include the full pytest count.

## Limits

This manages local internal staging only. Existing legacy Flask 5000 is an external prerequisite, because its exact source directory, credentials, storage and launch command are not part of staging. The stock default mode depends on an externally running Quick Tunnel. An already configured local ngrok compatibility installation can use a fixed endpoint as documented above; portable support is pending. No cloud deployment, public rollout or always-online guarantee. Flask remains the existing local development server; Mac sleep/network loss interrupts reminders. Forced OS termination may leave orphaned processes; the launcher refuses occupied ports instead of killing them. JSON remains nontransactional across files. Per-owner opt-in is preserved; seeded fixtures are excluded by the existing worker. The launcher does not rotate keys, alter data, or merge main.

## Acceptance

Run syntax checks and full pytest first. Verify existing LINE login, official note/AI flow, tester route, worker, status and logs. Stop and restart in default reuse mode; verify the original Flask and external tunnel stay running, the original public URL stays unchanged, edits and reminder opt-in persist, and no reminders duplicate. A new-tunnel test is optional and changes LINE Console configuration; do not invalidate a working tunnel just to test it.
