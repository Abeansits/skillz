#!/bin/bash
# Read-only macOS maintenance audit. Changes nothing on the machine.
#
# Usage: audit.sh [security] [startup] [packages] [upgrades] [disk] [repos] [all] [--deep]
#   no args = all areas. --deep also sizes every top-level folder in $HOME (slow).
#
# Output is plain text per section, meant to be read by an agent and then
# investigated further. Some checks print "(skipped: ...)" when a tool is absent.
#
# Compatible with the stock /bin/bash 3.2 on macOS (no associative arrays).

export HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_ENV_HINTS=1 LC_ALL=C
HERE=$(cd "$(dirname "$0")" && pwd)
AREAS=""; DEEP=0
for a in "$@"; do
  case "$a" in
    --deep) DEEP=1 ;;
    all) AREAS="security startup packages upgrades disk repos" ;;
    security|startup|packages|upgrades|disk|repos) AREAS="$AREAS $a" ;;
    *) echo "unknown area: $a" >&2; exit 2 ;;
  esac
done
[ -z "$AREAS" ] && AREAS="security startup packages upgrades disk repos"

has() { command -v "$1" >/dev/null 2>&1; }
# /usr/bin/python3 is a stub that opens an install dialog without developer tools
real_python() { has python3 && { [ "$(command -v python3)" != /usr/bin/python3 ] || xcode-select -p >/dev/null 2>&1; }; }
hdr() { printf '\n==================== %s ====================\n' "$1"; }
sub() { printf '\n--- %s ---\n' "$1"; }
# Run a command with a time limit (seconds) without needing GNU timeout.
limit() {
  local t=$1; shift
  ( "$@" ) & local pid=$!
  ( sleep "$t"; kill "$pid" 2>/dev/null ) >/dev/null 2>&1 & local w=$!
  wait "$pid" 2>/dev/null; local rc=$?
  kill "$w" 2>/dev/null; wait "$w" 2>/dev/null
  [ $rc -eq 143 ] && echo "(timed out after ${t}s)"
  return 0
}
size_of() { [ -e "$1" ] && limit 60 du -sh "$1" 2>/dev/null | awk -v p="$1" '{print $1"\t"p}'; }
signer() { # first signing authority + team id for a bundle or binary
  codesign -dvv "$1" 2>&1 | awk -F= '/^Authority=/{if(!a)a=$2} /^TeamIdentifier=/{t=$2} END{printf "%s [%s]", (a?a:"UNSIGNED/adhoc"), (t?t:"-")}'
}
plist_prog() { # program path a launchd plist runs ("UNREADABLE" if root-only)
  [ -r "$1" ] || { echo "UNREADABLE"; return; }
  local p
  p=$(/usr/libexec/PlistBuddy -c 'Print :Program' "$1" 2>/dev/null) ||
  p=$(/usr/libexec/PlistBuddy -c 'Print :ProgramArguments:0' "$1" 2>/dev/null)
  echo "$p"
}
plist_script() { # for jobs that run a shell interpreter, the script it runs
  /usr/libexec/PlistBuddy -c 'Print :ProgramArguments' "$1" 2>/dev/null \
    | sed -n '3,$p' | sed 's/^ *//' | grep -v -E '^(-c|-l|})$' | head -1
}

REMOTE_RE='screenconnect|connectwise|teamviewer|anydesk|splashtop|rustdesk|logmein|gotoassist|bomgar|beyondtrust|remotepc|atera|kaseya|ninjarmm|ninjaone|vnc|remoteutilities|meshagent|tacticalrmm|zoho.*assist'

# ---------------------------------------------------------------- security
area_security() {
  hdr "SECURITY"
  sub "Third-party launchd jobs (label | runs | signer | file date)"
  for d in "$HOME/Library/LaunchAgents" /Library/LaunchAgents /Library/LaunchDaemons; do
    [ -d "$d" ] || continue
    for f in "$d"/*.plist; do
      [ -e "$f" ] || continue
      case "$(basename "$f")" in com.apple.*) continue ;; esac
      # Google's updater leaves empty plists behind on purpose: nothing runs
      if [ -r "$f" ] && ! plutil -convert xml1 -o - "$f" 2>/dev/null | grep -q '<key>'; then
        echo "$f | (empty plist: runs nothing, ignore)"; continue
      fi
      prog=$(plist_prog "$f")
      case "$prog" in
        UNREADABLE) s="(plist root-only: read with sudo)" ;;
        /bin/sh|/bin/bash|/bin/zsh|/usr/bin/env|*/python3|*/node)
          prog="$prog $(plist_script "$f")"; s="(script via interpreter)" ;;
        *) if [ -n "$prog" ] && [ -e "$prog" ]; then s=$(signer "$prog"); else s="(program missing: orphan?)"; fi ;;
      esac
      printf '%s | %s | %s | %s\n' "$d/$(basename "$f")" "${prog:-?}" "$s" "$(stat -f '%Sm' -t '%Y-%m-%d' "$f")"
    done
  done

  sub "Remote-access / RMM tools (installed or running)"
  { ls /Applications "$HOME/Applications" /Library/LaunchAgents /Library/LaunchDaemons "$HOME/Library/LaunchAgents" 2>/dev/null
    ps -axo comm= 2>/dev/null; pkgutil --pkgs 2>/dev/null; } | grep -i -E "$REMOTE_RE" | sort -u || echo "(none found)"

  sub "Listening TCP ports not bound to loopback"
  lsof -nP -iTCP -sTCP:LISTEN 2>/dev/null | awk 'NR>1 && $9 !~ /^(127\.0\.0\.1|\[::1\]|localhost):/ {print $1, $2, $9}' | sort -u

  sub "Processes running from unusual locations (tmp, Downloads, hidden dirs)"
  ps -axo pid=,user=,comm= 2>/dev/null | grep -E '/(tmp|private/tmp|private/var/folders)/|/Downloads/|/\.[^/]+/' \
    | grep -v -E '/\.(local|cache|cargo|rustup|nvm|bun|deno|vscode|cursor|docker|orbstack|npm|pnpm)/|/\.local/share/' | head -40 || true

  sub "Running app bundles: signer (UNSIGNED/adhoc or self-signed deserve a look)"
  ps -axo comm= 2>/dev/null | grep -o -E '^/.*\.app/' | sort -u | grep -v -E '^/(System|Library/Apple)/' | while read -r app; do
    printf '%s  %s\n' "$(signer "${app%/}")" "${app%/}"
  done | sort -u

  sub "System security posture"
  echo "SIP: $(csrutil status 2>/dev/null | sed 's/System Integrity Protection status: //')"
  echo "Gatekeeper: $(spctl --status 2>/dev/null)"
  echo "FileVault: $(fdesetup status 2>/dev/null | head -1)"
  echo "Firewall: $(/usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate 2>/dev/null)"
  profiles status -type enrollment 2>/dev/null | sed 's/^/MDM: /'
}

# ---------------------------------------------------------------- startup
area_startup() {
  hdr "STARTUP & BACKGROUND"
  sub "Login items (open at login)"
  osascript -e 'tell application "System Events" to get the name of every login item' 2>/dev/null || echo "(not readable)"

  sub "Background Task Management: enabled+allowed, non-Apple (name | developer | type | id)"
  if has sfltool; then
    sfltool dumpbtm 2>/dev/null | grep -E '^\s+(Name|Developer Name|Type|Disposition|Identifier):' | sed 's/^ *//' \
      | awk '/^Name:/{if(r)print r; r=$0; next}{r=r" | "$0} END{print r}' \
      | grep 'enabled, allowed' | grep -v -E 'Developer Name: Apple|quicklook|spotlight|dock tile|Type: developer' \
      | sed -E 's/(Developer )?Name: //g; s/ \| Disposition: [^|]*//; s/Type: //; s/Identifier: //' | sort -u
    sub "BTM entries that are DISALLOWED (blocked by user or MDM: often updaters)"
    sfltool dumpbtm 2>/dev/null | grep -E '^\s+(Name|Disposition|Identifier):' | sed 's/^ *//' \
      | awk '/^Name:/{if(r)print r; r=$0; next}{r=r" | "$0} END{print r}' \
      | grep 'enabled, disallowed' | sed -E 's/Name: //; s/ \| Disposition: [^|]*//; s/Identifier: //' | sort -u
  else echo "(skipped: sfltool not available)"; fi

  sub "Loaded user launchd jobs, non-Apple (pid | last exit | label)"
  launchctl list 2>/dev/null | awk 'NR>1 && $3 !~ /^com\.apple\./ && $3 !~ /^application\.com\.apple\./' | head -60

  sub "Top 15 non-system processes by memory (RSS MB | started | command)"
  ps -axo rss=,lstart=,comm= 2>/dev/null | grep -v -E ' /(System|usr/libexec|usr/sbin|sbin)/' \
    | sort -rn | head -15 | awk '{printf "%6d MB  %s %s %s %s  ", $1/1024, $3, $4, $5, $6; for(i=7;i<=NF;i++) printf "%s ", $i; print ""}'
}

# ---------------------------------------------------------------- packages
area_packages() {
  hdr "PACKAGES"
  if has brew; then
    HIST=$(sed 's/^: [0-9]*:[0-9]*;//' "$HOME/.zsh_history" "$HOME/.bash_history" 2>/dev/null)
    sub "Homebrew formulae installed on request (name | shell-history hits | binary last access)"
    echo "(history misses agent/IDE/hook usage; access times reset on brew upgrade; treat both as hints)"
    brew list --formula --installed-on-request --full-name 2>/dev/null | while read -r f; do
      n=${f##*/}; bin="$(brew --prefix)/opt/$n/bin"; at="-"
      if [ -d "$bin" ]; then b=$(ls -1 "$bin" 2>/dev/null | head -1); [ -n "$b" ] && at=$(stat -L -f '%Sa' -t '%Y-%m-%d' "$bin/$b" 2>/dev/null); fi
      hits=$(printf '%s\n' "$HIST" | grep -c -E "(^|[ ;|&(])$n( |\$)")
      printf '%-45s hist=%-4s atime=%s\n' "$f" "$hits" "$at"
    done
    sub "Formulae per tap (leaves can hide formulae from UNTRUSTED taps; check here)"
    brew list --formula --full-name 2>/dev/null | grep / | awk -F/ '{print $1"/"$2}' | sort | uniq -c
    sub "Taps with nothing installed from them"
    # read package names from each tap's .rb files: works even for untrusted taps
    inst=$( { brew list --formula -1; brew list --cask -1; } 2>/dev/null)
    for t in $(brew tap 2>/dev/null); do
      case "$t" in homebrew/*) continue ;; esac
      names=$(find "$(brew --repo "$t")" -name '*.rb' -not -path '*/.git/*' -not -path '*/cmd/*' 2>/dev/null | sed 's|.*/||; s|\.rb$||')
      if [ -z "$names" ]; then echo "$t  (retired/empty tap: safe to untap)"
      elif ! printf '%s\n' "$names" | grep -qxF -f <(printf '%s\n' "$inst"); then echo "$t"; fi
    done
    sub "Casks whose app bundle is missing (installed record, app deleted)"
    brew list --cask 2>/dev/null | while read -r c; do
      app=$(brew info --cask --json=v2 "$c" 2>/dev/null | python3 -I -c 'import json,sys
d=json.load(sys.stdin)["casks"][0]
a=[x["app"][0] for x in d.get("artifacts",[]) if isinstance(x,dict) and "app" in x]
print(a[0] if a else "")' 2>/dev/null)
      [ -n "$app" ] || continue
      app=${app##*/}
      [ -d "/Applications/$app" ] || [ -d "$HOME/Applications/$app" ] || echo "$c -> $app MISSING"
    done
    sub "npm globals living in Homebrew's node prefix (unmanaged by brew)"
    for g in "$(brew --prefix)"/lib/node_modules/* "$(brew --prefix)"/lib/node_modules/@*/*; do
      [ -d "$g" ] || continue
      n=${g#"$(brew --prefix)"/lib/node_modules/}
      case "$n" in npm|corepack) ;; @*/*) echo "$n" ;; @*) ;; *) echo "$n" ;; esac
    done
  else echo "(skipped: Homebrew not installed)"; fi

  sub "Version managers present (more than one per language = redundancy)"
  for m in mise asdf nvm fnm volta nodenv n pyenv rbenv rvm chruby goenv jenv sdkman uv rye conda; do
    has "$m" && echo "on PATH: $m -> $(command -v "$m")"
  done
  for d in .nvm .nodenv .volta .fnm .pyenv .rbenv .rvm .asdf .sdkman .local/share/mise .conda miniconda3 anaconda3; do
    [ -d "$HOME/$d" ] && echo "dir: ~/$d ($(size_of "$HOME/$d" | cut -f1))"
  done
  if has mise; then sub "mise prune --dry-run (versions no tracked config uses)"; mise prune --dry-run 2>&1 | grep -E 'is prunable' | sed 's/:.*//' ; fi

  sub "Shell rc lines that source/eval managers (to update when removing one)"
  grep -n -E 'nvm|nodenv|pyenv|rbenv|asdf|volta|fnm|mise|conda|sdkman' "$HOME/.zshrc" "$HOME/.zprofile" "$HOME/.zshenv" "$HOME/.bashrc" "$HOME/.bash_profile" 2>/dev/null

  sub "Dead PATH entries in a fresh login shell (dir does not exist; system-owned ones left out)"
  env -i HOME="$HOME" TERM=xterm USER="$USER" zsh -lic 'for d in "${(@s.:.)PATH}"; do if [ -z "$d" ]; then echo "(EMPTY entry: means current dir, remove the stray colon)"; elif [ ! -d "$d" ]; then echo "$d"; fi; done' 2>/dev/null \
    | grep -v '^$' | grep -vxF -f <(cat /etc/paths /etc/paths.d/* 2>/dev/null | grep .) | sort -u
}

# ---------------------------------------------------------------- upgrades
area_upgrades() {
  hdr "UPGRADES"
  echo "(brew data is as of the last 'brew update'; run it first for fresh results)"
  if has brew; then
    sub "brew outdated (formulae)"; brew outdated --formula 2>/dev/null
    sub "brew outdated (casks)"; brew outdated --cask 2>/dev/null
    sub "brew outdated --greedy casks (self-updating apps brew normally skips)"; brew outdated --cask --greedy --quiet 2>/dev/null | head -30
    sub "Untrusted taps (brew refuses to load their formulae)"
    brew tap-info --json --installed 2>/dev/null | python3 -I -c 'import json,sys
for t in json.load(sys.stdin):
    if not t.get("official") and t.get("trusted") is False: print(t["name"], "(brew trust --tap", t["name"] + ")")' 
  fi
  if has mise; then sub "mise outdated"; limit 60 mise outdated 2>/dev/null; sub "mise self version"; mise --version 2>/dev/null; fi
  has mas && { sub "App Store (mas outdated)"; limit 60 mas outdated; }
  sub "macOS software updates"; limit 90 softwareupdate -l 2>&1 | grep -v -E '^Software Update Tool|^Finding available|^$'
}

# ---------------------------------------------------------------- disk
# du several folders at once; paths on stdin, one per line
du_all() { tr '\n' '\0' | xargs -0 -n 1 -P 4 du -sh 2>/dev/null | sort -h -r; }

area_disk() {
  hdr "DISK"
  # "/" is the small sealed system volume, so its "used" figure is misleading
  local vol=/System/Volumes/Data; [ -d "$vol" ] || vol=/
  df -h "$vol" | awk 'NR==2{print "Data volume: "$4" free of "$2" ("$5" full)"}'

  if real_python; then
    limit 170 python3 -I "$HERE/space.py"
  else
    sub "Big files anywhere in home"
    echo "(skipped: python3 is not installed. Use --deep, and find large files by hand)"
  fi

  sub "Known caches & heavy dirs (size | path): mostly rebuildable, sizes ignore shared storage"
  for p in "$HOME/Library/Caches" "$HOME/.cache/uv" "$HOME/.cache/pip" \
           "$HOME/.npm/_cacache" "$HOME/.npm/_npx" "$HOME/Library/pnpm/store" "$HOME/.local/share/pnpm/store" "$HOME/.yarn/berry/cache" \
           "$HOME/.bun/install/cache" "$HOME/.gradle/caches" "$HOME/.m2/repository" "$HOME/.cargo/registry" "$HOME/go/pkg/mod" \
           "$HOME/Library/Developer/Xcode/DerivedData" "$HOME/Library/Developer/Xcode/Archives" \
           "$HOME/Library/Developer/Xcode/iOS DeviceSupport" "$HOME/Library/Developer/CoreSimulator" \
           "$HOME/.ollama" "$HOME/.lmstudio" "$HOME/Library/Containers/com.docker.docker" "$HOME/.orbstack" \
           "$HOME/.local/share/mise" "$HOME/.Trash" "$HOME/Downloads" "$HOME/Library/Application Support/MobileSync/Backup"; do
    [ -e "$p" ] && echo "$p"
  done | du_all

  if [ -d "$HOME/Library/pnpm/store" ]; then sub "pnpm store by format (v3=pnpm<=9, v10=pnpm 10, v11=pnpm 11+)"; for s in "$HOME"/Library/pnpm/store/v*; do size_of "$s"; done; fi
  has ollama && { sub "Ollama models"; limit 20 ollama list; }
  if has docker && docker info >/dev/null 2>&1; then sub "Docker"; docker system df; else sub "Docker"; echo "(not running or not installed)"; fi
  has tmutil && { sub "Local Time Machine snapshots"; tmutil listlocalsnapshots / 2>/dev/null | tail -n +2 | wc -l | sed 's/^ */count: /'; }

  if [ $DEEP -eq 1 ]; then
    sub "Top-level folders in \$HOME by size (deep mode, may take minutes)"
    for d in "$HOME"/* "$HOME"/.[!.]*; do [ -d "$d" ] && [ ! -L "$d" ] && echo "$d"; done | du_all | head -20
  else
    echo; echo "(--deep also sizes every top-level folder in \$HOME, for space held by many small files)"
  fi
}

# ---------------------------------------------------------------- repos
area_repos() {
  hdr "GIT WORKTREES & EXTRA CHECKOUTS"
  if ! has git || ! real_python; then echo "(skipped: needs git and python3)"; return; fi
  limit 280 python3 -I "$HERE/space.py" --repos
}

echo "mac-cleanup audit · $(sw_vers -productName 2>/dev/null) $(sw_vers -productVersion 2>/dev/null) · $(date '+%Y-%m-%d %H:%M') · areas:$AREAS"
for a in $AREAS; do "area_$a"; done
echo; echo "audit complete (read-only; nothing was changed)"
