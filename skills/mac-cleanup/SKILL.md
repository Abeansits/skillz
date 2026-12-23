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

## The live report

`assets/report.html` is a page that shows the whole run as it happens. During the
audit it shows each area being checked. After that it draws the disk as a chart: files
are land, free space is water, and every option with a `size` is a plot drawn to
scale. The person ticks plots or rows, and a bar at the bottom totals them. Next
steps, a done list and the findings follow. Empty sections and areas that were not
checked stay hidden, so leave out what you don't have.

**Use it when it earns its keep**: several areas, or more than about five things to
choose between. For a small job (one area, a couple of caches) skip it and list the
findings in chat. If you do use it, start it in step 1 and keep it current:

- The page reads `report.json` beside it. If it can't fetch that (opened as a
  local file), it uses the inline `<script id="report-data">` block. The schema
  is in the comment at the top of the template, and
  `assets/example-report.json` shows a mid-run example.
- **Publishing tool available** (e.g. an artifact or page server): create a
  private page from `report.html` + `report.json` at the start. At each phase
  change, re-upload only `report.json`. Share the link once, early.
- **No publishing tool**: copy the template somewhere durable (e.g.
  `~/mac-cleanup-report.html`), write the JSON inline, and `open` it.
  Refresh it at each phase.
- Set `run` once, at the start, to this run's start time, and keep it. Ticks are
  remembered per `run`, so updating the page doesn't lose them, and a new cleanup never
  starts with old ones. For the same reason keep each option's `item` and `pick`
  wording stable while the person is choosing.
- Set `updated` (ISO time with offset) and a one-line `now` every time. Mark
  areas `pending` → `running` → `done` during the audit; mark steps `doing` and
  `done` as you act.
- Use real measured numbers only. If two measurements disagree (e.g. per-item
  sizes vs. the change in free space), say so in `disk.note`.
- Give each step an `owner` ("You", "Claude", "Admin"…) instead of assuming who
  manages the machine.
- Give each option a different name, a numeric `size` (when it frees space), a `safety`
  label (`safe`, `check`, `admin`, `readonly`), and a `pick`: the one thing ticking it
  asks for, as a verb ("Delete", "Ask the admin"). "Tick all safe items" ticks every
  `safe` one, so use that label only for things that can be rebuilt or downloaded
  again. Remove an option once it is done.
- The person ticks options on the page, sees the total, and copies a ready-made request
  back to you. Treat that pasted list as their approval for exactly those items.
- Don't put free space in `figures`; the chart already shows it.
- Preview the empty phases with `#preview-focus`, `#preview-audit` or
  `#preview-recommend` on the page URL.

## 1. Ask what to focus on

Unless the request already names the areas, ask with one multi-select question:

- **Disk space**: caches, model files, git worktrees and extra checkouts, package stores, Docker, Trash
- **Unused packages & toolchains**: brew formulae, casks, taps, duplicate version managers, dead PATH entries
- **Startup & background, incl. suspicious software**: login items, LaunchAgents/Daemons, remote-access tools, odd signatures, open ports
- **Upgrades**: brew, mise, App Store, macOS

If they pick everything, that's fine. Also ask who manages this Mac (them, a
company, someone else) if `profiles status` doesn't already make that clear. It
changes what you may remove (see gotchas). If you are using the live report, start it
now with `phase: "focus"` and the chosen `focus` areas.

## 2. Audit (read-only)

Run the bundled script for the chosen areas. The areas are independent, so run them
as separate commands in parallel: it is faster and fills in the report's map live
(`phase: "audit"`).

```bash
bash <skill-dir>/scripts/audit.sh security startup packages upgrades disk repos   # or a subset; no args = all
bash <skill-dir>/scripts/audit.sh disk --deep    # also sizes every top-level folder in $HOME (slow: run in background)
python3 -I <skill-dir>/scripts/space.py --check PATH...   # real space, last use and open files for specific folders
```

The disk area searches all of `$HOME` for files over 100 MB and unfinished
downloads, not only the usual cache folders, because models and build output often
sit in project folders. It skips cloud drives, photo libraries and other apps'
sandboxed data. If it prints `NOT SEARCHED`, size those folders yourself.

Whenever disk space is in scope, also run `repos`. Coding agents leave worktrees and
clones behind, each with its own build output. It lists every repo that is checked out
more than once and what each copy would lose: uncommitted changes, unpushed commits,
stashes, files git ignores. For the larger ones, look inside the ignored folders (often
just build output) and, if `gh` works, check whether the branch's pull request is merged
or still open. Report these under disk space.

When you say what fills the disk, name the biggest folders, project folders included.
Don't leave most of it as "everything else".

The scripts never change anything. Treat their output as leads, not verdicts, and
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
`/etc/hosts`, large `node_modules` in project folders, stale
SSH keys in `~/.ssh`.

## 3. Recommend

**Check every deletion you are about to suggest** with `space.py --check`:

- `frees>=` is what you will get back at minimum; `size` is the most. When they
  differ, storage is shared (clones, hard links). Quote the lower number, or say why
  the real one is higher.
- `IN USE` or `WRITTEN IN LAST 24H` means leave it off the list, or say plainly that
  something is using it. Check sibling folders of the same project too.
- `opened` is a hint, not proof. Search the person's projects for the folder or
  model name before calling it unused.

Lead with the single most important action. Then group findings so the person
can approve them in batches:

1. **Suspicious (ranked).** What it is, the evidence (signer, install date,
   persistence), and the likely innocent explanation. Recommend a next step. When
   someone else manages the Mac (an employer, a family member), that's often
   "ask them", with a ready-to-send draft. Also list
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

If you are using the live report, set `phase: "recommend"` and fill `next` and `options`.

## 4. Act on approval only

In the live report, set `phase: "act"`, update each step's `state` as it starts and
finishes, and add finished work to `done`.

- Do exactly the approved items. If a related cleanup turns up (another dead PATH
  line next to the approved one), it's fine to include it when it's equally
  safe, and say so.
- **Match the method to the item.** Things that can be downloaded or rebuilt
  (caches, models, build output): delete directly once approved, since the Trash frees
  nothing until it is emptied. Say it is permanent when you ask. Everything else
  (documents, projects, app data, plists): move to the Trash or aside, and back up
  configs to `<file>.bak-<reason>` before editing.
- **Look again right before deleting**: list the folder and re-run `space.py --check`.
  Stop if it holds anything the person was not told about, or is now in use.
- **Before uninstalling a tool, find what points at it**: agent hooks,
  LaunchAgents, rc files, other configs (checklist in gotchas). A dangling hook can
  break every agent session.
- Dry-run first where it exists (`mise prune --dry-run`, `brew cleanup -n`).
- **Remove worktrees with `git -C <main repo> worktree remove <path>`**, never by deleting
  the folder, and never with `--force`: it refuses when there are changes, which is
  the point. Run `space.py --repos` again first.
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
resolve in a project folder, and free space before → after (read it from
`/System/Volumes/Data`, not `/`). If there is a live report, set it to
`phase: "verify"` while checking, then `"done"` with the final `figures`, `disk`
numbers and any steps still open for the person. Then finish with a short checklist of what's done, what's still open
(with the exact command or setting), and one concrete next step.
