# Gotchas from real cleanup runs

Read the section for the area you are about to act on. Each entry is a trap that
cost a round-trip before; the fix is in bold.

## Judging "unused"

- **Shell history is a weak signal.** It only records what the person typed. Tools
  run by agents, editors, git hooks or CI show 0 hits but are in use. Cross-check
  with binary access time and with grep across rc files, hooks and project configs.
- **Access times reset on `brew upgrade`.** After an upgrade, every upgraded binary
  shows the same fresh atime. A cluster of identical timestamps means "upgraded",
  not "used". Trust only atimes older than the last upgrade.
- **Spotlight "last used" dates can be blank** (reindexing after an OS update, or
  disabled by MDM). Blank means unknown, not never.
- **Something may depend on it invisibly.** A CLI the person wrote may call a model
  server; a skill may call a binary. Before removing anything, grep for its name in
  `~/.claude`, `~/.codex`, shell rc files, LaunchAgents, and the person's projects.

## Disk space

- **`du` overstates shared files.** APFS clones and hard links are counted in full
  every time. Two copies of a game, container disks made from one image, or uv's cache
  and the environments built from it can look like tens of GB and free almost
  nothing. **Use `space.py --check`** and quote `frees>=`. Files shared only within the
  folder count as 0 there, so deleting the whole set can free more than it says.
- **`df /` shows the sealed system volume.** Its "used" percentage can say 9% on a
  nearly full disk. Read `/System/Volumes/Data`.
- **The Hugging Face cache can share one blob store.** With `hub/blobs`, a model folder
  holds only links, so `du` shows megabytes for a 100 GB model. Deleting that folder
  alone can leave the data behind. Use `hf cache rm model/<org>/<name>`, then confirm
  that free space went up.
- **A folder's access time is not its files' access time.** Listing a folder updates
  it. Judge by the newest access time among the big files inside.
- **An unfinished download can be sparse**: 5 GB on paper, 0.3 GB on disk.
- **Render output and proxies may be live.** Check for a running encoder before
  calling old rounds disposable.
- **`~/.npm/_npx` holds tools that running MCP servers may use.** `npm cache clean
  --force` clears only `_cacache`, which is the safe part.
- **A clean, pushed worktree can still hold the only copy of something.** Git doesn't
  mention ignored files, and `git worktree remove` deletes them without asking: `.env`
  files, renders, local databases, downloaded data. `space.py --repos` lists them.
- **Removing a worktree keeps its branch; deleting a clone loses every local branch
  and stash.** Never delete the main checkout while worktrees hang off it: they break.
- **"Pushed" is only as fresh as the last `git fetch`**, and a clean worktree may still
  belong to an open pull request or a running agent. Ask about anything recent.
- **Personal records are not clutter.** Large folders of family, legal, medical or work
  documents can turn up in the search. Don't suggest deleting them, and don't put their
  names in the report.

## Homebrew

- **Untrusted taps hide formulae.** Newer Homebrew refuses to load formulae from
  taps the user has not trusted, so `brew leaves` silently omits them and
  `brew uses` errors. Use `brew list --formula --full-name` grouped by tap to see
  everything. `brew trust <tap>` fixes it for taps they keep.
- **`brew untap` refuses while something from the tap is installed**, so it is a
  safe check. Uninstall the tap's formulae first (`--force` works even when the
  formula vanished upstream).
- **Retired taps**: a tap whose repo holds no `.rb` files (often just a
  `tap_migrations.json`) has moved its packages to homebrew-core/cask. The
  installed package keeps working from core; `brew untap` the old tap.
- **Removing a formula autoremoves its now-unused dependencies.** That can free
  gigabytes (llvm, icu). Show the list in the report.
- **Cask upgrades of apps with privileged helpers need sudo** and the agent cannot
  type a password. Worse: brew removes the app's launchd services *before* it hits
  the sudo step, leaving the app half-upgraded. Hand these to the user
  (`brew upgrade --cask <name>` in their own terminal), and ask them to quit the app
  first. Docker Desktop is the classic case.
- `brew outdated` reflects the last `brew update`. Run `brew update` before
  upgrading (it only touches brew's own metadata).

## Uninstalling a tool cleanly

Before uninstalling a CLI or app, find everything that points at it:
1. Hooks and statusline in `~/.claude/settings.json` (a dangling hook breaks every
   session). Edit the JSON with a script, keep the person's other hooks.
2. Its LaunchAgents: `launchctl bootout gui/$(id -u)/<label>`, then move the plist
   out rather than delete, so it can be restored.
3. Shell rc lines that source or eval it.
4. Other agent configs (`~/.codex/config.toml`, etc.); trust entries are harmless.
5. Data folders: ask before deleting them. Scheduled jobs sometimes live inside
   another tool's data folder.
Back up each config next to the original (`<file>.bak-<reason>`) before editing.

## Shell PATH

- An **empty PATH entry** (`::`, or a leading/trailing `:`) means "current
  directory", so running a command in a hostile folder can run a planted binary.
  Usually caused by `export PATH="$PATH:$UNSET_VAR"`. Find it with
  `echo "$PATH" | tr ':' '\n' | grep -n '^$'` and fix the line that appends it.
- Entries a fresh **login** shell shows from `/etc/paths.d` or macOS itself
  (`/var/run/com.apple.security.cryptexd/...`) are system-owned; leave them. The
  audit already hides them.
- When verifying PATH changes, test a clean login shell
  (`env -i HOME=$HOME TERM=xterm zsh -lic ...`): the agent's own environment
  still carries the old PATH it started with.

## Language toolchains

- **Pick one version manager per language.** Prefer one already installed and
  active. mise covers Node/Python/etc., verifies downloads, and reads `.nvmrc`
  and `.node-version` once you set
  `mise settings add idiomatic_version_file_enable_tools node`.
- Before removing nvm/nodenv/etc., list each Node version's global packages and
  reinstall the ones still used (`mise use -g npm:<pkg>`). Old global
  `@anthropic-ai/claude-code` from npm is obsolete if the native install exists.
- Move `~/.nvm` / `~/.nodenv` to the Trash instead of `rm -rf`, and comment out
  their rc lines.
- **Check the result at a prompt.** `zsh -ic` never fires mise's prompt hook,
  so PATH looks wrong. Simulate it with
  `eval "$(mise hook-env -s zsh)"` inside a project folder.
- `mise prune --dry-run` first. It keeps every version that any tracked config
  pins (including `.nvmrc`), so it is safe once idiomatic files are enabled.
- **npm globals installed into Homebrew's node** live in
  `$(brew --prefix)/lib/node_modules` and link into `$(brew --prefix)/bin`. Brew does not
  track them, so they shadow other copies. Some (status lines, MCP servers) are in
  active use; do not bulk-remove.
- **Corepack shims** for pnpm/yarn also sit in brew's bin. `corepack disable pnpm
  --install-directory <dir>` removes only pnpm and keeps yarn. Node 25+ no longer
  bundles corepack.

## pnpm store

- Each pnpm major has its own store folder: `v3` (pnpm 9 and older), `v10`, `v11`.
  `pnpm store prune` only prunes the store of the version that runs it.
- In a repo whose `packageManager` pins pnpm 10, a newer pnpm hands *installs* to 10
  but answers `store` commands itself. **Prune each store with a matching
  version:** `mise x pnpm@10 -- pnpm store prune`.
- A store whose major no repo pins (check `packageManager` across projects) is a
  dead cache and can be deleted outright.

## Startup items and security

- `sfltool dumpbtm` is the full list behind System Settings › Login Items &
  Extensions. "enabled, disallowed" means blocked, often an updater the user or
  MDM switched off. If an app's own updater is blocked (e.g., Office AutoUpdate),
  that app stops getting security fixes; say so.
- **On a managed (MDM/EDR) Mac, do not remove security or management agents**
  (MDM, EDR, vulnerability scanners). Report them as expected.
- **Remote-access and RMM tools** (ScreenConnect, TeamViewer, AnyDesk, etc.) with
  persistent root daemons are a top attacker foothold. If the person didn't
  install it, or it predates the current management setup, flag it. On a Mac
  someone else manages, draft a note asking that admin whether it is still
  needed, and don't remove it yourself. On their own Mac, ask whether they
  remember installing it before suggesting removal.
- An app whose name does not match its signing team, or a bundle ID like
  `com.example.*`, is worth one question. It is often the user's own build or a
  new product, so ask before calling it malicious. Check `codesign -dvv`,
  `spctl -a -vv`, and the copyright string in Info.plist.
- **Empty plists are not orphans.** Google's updater leaves
  `com.google.keystone.*.plist` files with no content; they run nothing.
- **Orphaned launchd plists** (program path missing) are safe to remove, but root
  ones need sudo.

## Things the agent cannot do alone

- **sudo**: `sudo -n true` fails without a cached password. Collect every
  root-only step into one script in the scratchpad (with a verify block at the
  end), show it, and ask the user to run `sudo bash <path>` in their own
  terminal tab. Then verify from the agent side.
- **Emptying the Trash** may be blocked by the permission classifier even when the
  user approved "cleanup". Name it explicitly in the confirmation, and mention it
  if the Trash holds anything sensitive (tokens, keys) that should be gone for real.
- Long `du` runs over project folders can take 5+ minutes. Run them in the
  background, or skip them unless the user asks about disk space in their
  projects.
