---
name: mac-cleanup
description: >-
  Audit and tidy a macOS machine: asks which areas to focus on (disk space,
  startup items and background processes, unused packages and toolchains,
  upgrades, suspicious software), runs a read-only audit, then recommends ranked
  next steps and only acts after confirmation. Use whenever someone wants to
  clean up, speed up, free disk space on, or check the health of their Mac, asks
  "what's running / installed that I don't need", wants to review brew packages,
  login items, LaunchAgents, version managers or caches, or asks whether anything
  on their Mac looks suspicious, even if they don't say "cleanup".
---
# Mac cleanup

A guided maintenance pass on a Mac: **ask → audit (read-only) → recommend → act on
what they approve → verify**. The bundled script gathers the facts quickly. Your
judgement does the rest: follow anything that looks odd, and don't stop at what
the script printed.

## 1. Ask what to focus on

Unless the request already names the areas, ask with one multi-select question:

- **Disk space**: caches, model files, package stores, Docker, Trash
- **Unused packages & toolchains**: brew formulae, casks, taps, duplicate version managers, dead PATH entries
- **Startup & background, incl. suspicious software**: login items, LaunchAgents/Daemons, remote-access tools, odd signatures, open ports
- **Upgrades**: brew, mise, App Store, macOS

If they pick everything, that's fine. Also ask whether this is a company-managed
Mac if `profiles status` doesn't already make that clear. It changes what you may
remove (see gotchas).

## 2. Audit (read-only)

Run the bundled script for the chosen areas:

```bash
bash <skill-dir>/scripts/audit.sh security startup packages upgrades disk   # or a subset; no args = all
bash <skill-dir>/scripts/audit.sh disk --deep    # also sizes every top-level folder in $HOME (slow: run in background)
```

The script never changes anything. Treat its output as leads, not verdicts, and
dig into whatever deserves it with your own commands, e.g.:
- `codesign -dvv` / `spctl -a -vv` on an unexpected app
- `cat` a LaunchAgent plist
- `brew uses --installed <f>`
- grep the person's configs for a tool before calling it unused

**Read `references/gotchas.md` before you judge "unused" or recommend removing
anything.** It lists the traps that produce wrong recommendations: history
blind spots, access times reset by upgrades, taps whose formulae brew won't
load, and hidden dependents.

Things the script doesn't cover that are often worth a look: browser
extensions, kernel/system extensions (`systemextensionsctl list`), `crontab -l`,
`/etc/hosts`, large `node_modules` or git worktrees in project folders, stale
SSH keys in `~/.ssh`.

## 3. Recommend

Lead with the single most important action. Then group findings so the person
can approve them in batches:

1. **Suspicious (ranked).** What it is, the evidence (signer, install date,
   persistence), and the likely innocent explanation. Recommend a next step; for
   company machines that's often "ask IT" with a ready-to-send draft. Also list
   what you checked and found fine, briefly, so they know it was looked at.
2. **Now: safe and reversible.** Missing-app casks, empty taps, rebuildable
   caches, dead PATH lines, duplicate version managers. Give sizes and one
   command block.
3. **Your call.** Large but possibly wanted: models, VMs, Docker images, old
   project copies. Size + last-used date, and what breaks if removed.
4. **Later / needs admin.** Items that need sudo or a person in the loop.

Put "kept on purpose" items in a short line (e.g., a tool unused in history but
accessed today). It shows you looked, and it prevents a bad deletion. Keep each
list to about five items and split it if it's longer. Be specific about time
("~2 min") and space ("frees ~10 GB").

## 4. Act on approval only

- Do exactly the approved items. If a related cleanup turns up (another dead PATH
  line next to the approved one), it's fine to include it when it's equally
  safe, and say so.
- **Prefer reversible moves**: Trash over `rm -rf`, move plists aside, back up
  configs to `<file>.bak-<reason>` before editing.
- **Before uninstalling a tool, find what points at it**: agent hooks,
  LaunchAgents, rc files, other configs (checklist in gotchas). A dangling hook can
  break every agent session.
- Dry-run first where it exists (`mise prune --dry-run`, `brew cleanup -n`).
- Batch root-only steps into one script for the person to run with sudo in
  their own terminal. Never ask for their password. Don't upgrade casks that need
  sudo yourself (see gotchas).
- Don't stop processes you didn't start; say which ones look stale and let them
  decide.
- Never remove MDM, EDR or vulnerability-scanner agents on a managed machine.
- If the person uses a memory or notes system and a removal breaks something
  noted there (e.g., a CLI that needed the deleted model server), update that
  note.

## 5. Verify and close

Re-check each change: the tool is gone, the shell still starts, versions
resolve in a project folder, and free space before → after. Finish with a
checklist of what's done, what's still open (with the exact command or
setting), and one concrete next step.
