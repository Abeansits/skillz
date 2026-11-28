---
name: Prove service live
description: >-
  Use this when claiming a web service, worker, or deploy is up, live, running,
  healthy, or deployed — before telling anyone it is. Also use after a merge
  that auto-deploys, a failed-then-retry deploy, or any miss where a build
  succeeded but the wrong process stayed live.
---
# Prove service live

## Incident that created this

Agents claimed a worker or web app was live from a green build or a merge-to-main auto-deploy. A new worker deploy then died (for example it held a lock, then received SIGTERM). The platform left the previous healthy deploy serving. The claim was wrong: the new code never ran. Build success ≠ process live.

## Rule

Proof-required done for any "up / running / live / deployed / healthy" claim must include a **live probe of the process that should be serving**, not only a green build, merge SHA, or dashboard BUILDING→SUCCESS for a different deployment.

Do not say it is live until the probe passes. Say "building", "deploy started", or "prior process still serving" when that is the truth.

## Before you claim live

1. Name the service and URL or health endpoint you expect (web site path, worker health, etc.).
2. Confirm which **deployment commit / deploy id** is actually current — not only that a build of the desired commit finished.
3. Probe the live surface:
   - Web: HTTP to the public URL and the specific path that proves the new code (status + a marker only the new commit has, when one exists).
   - Worker / background process: hit its health (or equivalent) and check fields that prove the new loop or version is active, not merely that *some* process answers.
4. If a new deploy failed and an older deploy is still SUCCESS, report that explicitly. Do not retry a lease/SIGTERM-style worker failure unless asked or a playbook says to.
5. Attach or quote the probe evidence (status code, body snippet, deploy id, commit) when you tell the user it is live.

## Done means

- The probe hit the process that should be serving the claimed commit.
- Evidence is in the message (or a linked artifact).
- If the probe fails or the old process is still up, the status is "not live yet" / "old process still up", never "live".

## Related

Pairs with a proof-required-done engineering rule. Prefer Cursor cloud agents for repo code; this skill is the gate after merge/deploy, not a substitute for tests.
