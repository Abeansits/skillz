# Provenance (hand-installed, reviewed)

- Source: Cloudflare security-audit skill, copied by hand (not via `npx skills add`).
- Pinned commit: c1c8a8c1471069fb0e188eeaff69b8e8db6564a8
- Reviewed 2026-10-22: every file read; no telemetry, network calls, or hidden instructions found.
- Rule: do not auto-run `validate-*.cjs`. Ask the user before running them (they are local, read-only validators), or skip them.
- Full-audit mode fans out to many agents; ask before running a full audit.
- To update: re-review the new commit's files in full before replacing this copy.
