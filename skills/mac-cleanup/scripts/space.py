#!/usr/bin/env python3
"""Read-only disk space helper for the mac-cleanup skill. Changes nothing.

  space.py                 find big and unfinished files anywhere in $HOME
  space.py --check PATH... size up specific folders before recommending them
  space.py --repos         find git worktrees and extra checkouts of the same repo

Why not just `du`: APFS clones and hard links share storage, so du can report
gigabytes that deleting a folder would not give back. "frees" below is the sum
of each file's private bytes. It is a floor: files that share storage only with
each other inside the same folder count as 0, but do free up if all of them go.
"""
import concurrent.futures as cf
import ctypes
import os
import struct
import subprocess
import sys
import time

HOME = os.path.expanduser("~")
HUB = os.path.join(HOME, ".cache/huggingface/hub")
BIG = "+100M"
BUDGET = 100  # seconds for the whole search
UNFINISHED = (".incomplete", ".partial", ".part", ".crdownload", ".download", ".aria2")
# Cloud placeholders, photo libraries and other apps' sandboxes: not ours to size.
SKIP = [HOME + p for p in ("/Library/Containers", "/Library/Group Containers",
                           "/Library/Mobile Documents", "/Library/CloudStorage")]


class AttrList(ctypes.Structure):
    _fields_ = [("count", ctypes.c_ushort), ("reserved", ctypes.c_ushort)] + [
        (n, ctypes.c_uint32) for n in ("common", "vol", "dir", "file", "fork")]


LIBC = ctypes.CDLL(None, use_errno=True)
LIBC.getattrlist.argtypes = [ctypes.c_char_p, ctypes.c_void_p, ctypes.c_void_p,
                             ctypes.c_size_t, ctypes.c_ulong]


def private_bytes(path):
    """Bytes only this file holds (ATTR_CMNEXT_PRIVATESIZE), or None if unknown."""
    want = AttrList(5, 0, 0, 0, 0, 0, 0x8)
    buf = ctypes.create_string_buffer(64)
    # FSOPT_NOFOLLOW | FSOPT_ATTR_CMN_EXTENDED
    if LIBC.getattrlist(os.fsencode(path), ctypes.byref(want), buf, 64, 0x1 | 0x20):
        return None
    return struct.unpack_from("<q", buf, 4)[0]


class Group:
    def __init__(self):
        self.size = self.frees = self.read = self.written = 0
        self.unknown = False
        self.seen = set()

    def add(self, path):
        try:
            s = os.lstat(path)
        except OSError:
            return
        if (s.st_dev, s.st_ino) in self.seen:
            return
        self.seen.add((s.st_dev, s.st_ino))
        disk = s.st_blocks * 512
        own = private_bytes(path) if s.st_nlink == 1 else 0
        if own is None:
            self.unknown, own = True, disk
        self.size += disk
        self.frees += min(own, disk)
        self.read = max(self.read, s.st_atime)
        self.written = max(self.written, s.st_mtime)


def gb(n):
    return f"{n / 2**30:.1f}G"


def day(t):
    return time.strftime("%Y-%m-%d", time.localtime(t)) if t else "-"


def open_files():
    """[(path, command)] for files this user's processes have open."""
    try:
        out = subprocess.run(["lsof", "-nP", "-w", "-u", str(os.getuid()), "-Fcn"],
                             capture_output=True, timeout=40).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    found, cmd = [], "?"
    for line in out.decode(errors="replace").splitlines():
        if line[:1] == "c":
            cmd = line[1:]
        elif line[:2] == "n/":
            found.append((line[1:], cmd))
    return found


def users_of(folder, opened):
    root = os.path.realpath(folder)
    return sorted({c for p, c in opened or [] if p == root or p.startswith(root + "/")})


def line(g, label, used):
    flags = ""
    if used:
        flags += "  IN USE by " + ", ".join(used[:3])
    if time.time() - g.written < 86400:
        flags += "  WRITTEN IN LAST 24H"
    if g.unknown:
        flags += "  (shared storage unknown)"
    print(f"{gb(g.size):>8} {gb(g.frees):>8}  {day(g.read)}  {day(g.written)}  {label}{flags}")


def header(what):
    print(f"\n--- {what} ---")
    print("    size  frees>=  opened      written     path")


def short(path):
    return "~" + path[len(HOME):] if path.startswith(HOME + "/") else path


def check(paths):
    opened = open_files()
    header("Checked folders")
    for p in paths:
        p = os.path.abspath(os.path.expanduser(p))
        if not os.path.lexists(p):
            print(f"  missing: {p}")
            continue
        g = Group()
        if os.path.isdir(p) and not os.path.islink(p):
            for root, _, files in os.walk(p):
                for f in files:
                    g.add(os.path.join(root, f))
        else:
            g.add(p)
        line(g, short(p), users_of(p, opened))
    if opened is None:
        print("(could not list open files: check for running users of these folders by hand)")


def search_units():
    """Folders two levels down, so slow ones do not hold up the rest."""
    units, loose = [], []
    for top in os.scandir(HOME):
        if not top.is_dir(follow_symlinks=False):
            loose.append(top.path)
            continue
        try:
            for e in os.scandir(top.path):
                (units if e.is_dir(follow_symlinks=False) else loose).append(e.path)
        except OSError:
            pass
    return [u for u in units if u not in SKIP and not u.endswith(".photoslibrary")], loose


def is_unfinished(path):
    return path.lower().endswith(UNFINISHED)


def search():
    end = time.time() + BUDGET
    names = [a for s in UNFINISHED for a in ("-o", "-iname", "*" + s)][1:]

    def run(unit):
        left = end - time.time()
        if left <= 0:
            return unit, None
        cmd = ["find", "-x", unit, "-name", "*.photoslibrary", "-prune", "-o", "-type", "f", "(",
               "-size", BIG, "-o", "(", "-size", "+1M", "(", *names, ")", ")", ")", "-print0"]
        try:
            out = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                 timeout=left).stdout
        except subprocess.TimeoutExpired:
            return unit, None
        return unit, [os.fsdecode(p) for p in out.split(b"\0") if p]

    units, loose = search_units()
    files, missed = [], []
    for p in loose:
        try:
            s = os.lstat(p)
        except OSError:
            continue
        if s.st_size > 100 * 2**20 or (s.st_size > 2**20 and is_unfinished(p)):
            files.append(p)
    with cf.ThreadPoolExecutor(4) as pool:
        for unit, got in pool.map(run, units):
            if got is None:
                missed.append(unit)
            else:
                files += got

    opened = open_files()
    rollup, folders = {}, {}
    for f in files:
        parts = f[len(HOME) + 1:].split("/")
        rollup.setdefault("/".join([HOME] + parts[:-1][:2]), Group()).add(f)
        if not f.startswith(HUB + "/"):  # listed per model below
            folders.setdefault(os.path.dirname(f), Group()).add(f)

    def table(title, groups, n):
        header(title)
        rows = sorted(groups.items(), key=lambda kv: -kv[1].size)
        for path, g in rows[:n]:
            line(g, short(path), users_of(path, opened))
        if len(rows) > n:
            print(f"  ... and {len(rows) - n} more, {gb(sum(g.size for _, g in rows[n:]))}")
        if not rows:
            print("  (none)")

    table("Where big files live (files over 100 MB, rolled up)", rollup, 20)
    table("Folders holding big files", folders, 30)
    table("Unfinished downloads", {f: g for f, g in ((f, Group()) for f in files if is_unfinished(f))
                                   if g.add(f) is None}, 20)
    if os.path.isdir(HUB):
        table("Hugging Face cache, per model (follows links into the shared blob store)", hub_models(), 20)
    if missed:
        print("\nNOT SEARCHED (ran out of time), size these separately:")
        for m in missed:
            print("  " + short(m))
    if opened is None:
        print("\n(could not list open files: IN USE flags are missing)")


def hub_models():
    models = {}
    for m in os.listdir(HUB):
        top = os.path.join(HUB, m)
        if not m.startswith(("models--", "datasets--")) or not os.path.isdir(top):
            continue
        g = models[top] = Group()
        for root, _, files in os.walk(top):
            for f in files:
                g.add(os.path.realpath(os.path.join(root, f)))
    return {k: g for k, g in models.items() if g.size > 50 * 2**20}


# Ignored by git and brought back by the next build or install. Anything else that is
# ignored (data, renders, .env files) would be lost, and git gives no warning about it.
REBUILDABLE = {"node_modules", "build", "dist", "out", "target", "deriveddata", "pods", "vendor", "coverage",
               ".build", ".swiftpm", ".next", ".turbo", ".vite", ".cache", ".parcel-cache", ".gradle", ".venv", "venv",
               "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache", ".ds_store", "tmp", "log", "logs",
               ".bundle", "xcuserdata", "test-results", "playwright-report", ".astro", ".svelte-kit", ".wrangler", ".eslintcache"}
# Finder previews and Spotlight open files briefly; that is not someone using the folder.
PASSIVE = {"FontThumbnailExtension", "ThumbnailsAgent", "quicklookd", "mds", "mds_stores", "mdworker", "mdworker_shared"}


def git(path, *args):
    """Output of a git command, or None if it failed. Takes no locks, runs no hooks."""
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"}
    try:
        p = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", path, *args],
                           capture_output=True, timeout=45, env=env)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return p.stdout.decode(errors="replace") if p.returncode == 0 else None


def count(out):
    return None if out is None else len(out.splitlines())


def find_checkouts():
    """Every folder in $HOME with a .git, leaving out package caches and submodules."""
    skip = [os.path.join(HOME, d) for d in ("Library", ".Trash", ".cache", ".cargo", ".npm")]
    tops = [e.path for e in os.scandir(HOME) if e.is_dir(follow_symlinks=False) and e.path not in skip]
    units = []
    for top in tops:
        try:
            units += [e.path for e in os.scandir(top) if e.is_dir(follow_symlinks=False)]
        except OSError:
            pass
    units = [u for u in units if os.path.basename(u) != ".git"]
    found = {t for t in tops if os.path.lexists(os.path.join(t, ".git"))}
    end, missed = time.time() + BUDGET, []

    def run(unit):
        try:
            return subprocess.run(["find", "-x", unit, "(", "-name", "node_modules", "-o", "-name", ".venv",
                                   "-o", "-name", "DerivedData", ")", "-prune", "-o", "-name", ".git",
                                   "-prune", "-print0"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                  timeout=max(1, end - time.time())).stdout
        except subprocess.TimeoutExpired:
            missed.append(unit)
            return b""

    with cf.ThreadPoolExecutor(4) as pool:
        for out in pool.map(run, units):
            found |= {os.path.dirname(os.fsdecode(p)) for p in out.split(b"\0") if p}
    return found, missed


def inspect(path, linked, locked, opened, others):
    """What would be lost if this checkout went away."""
    g = Group()
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if os.path.join(root, d) not in others]  # nested worktrees count once
        for f in files:
            g.add(os.path.join(root, f))
    status = git(path, "status", "--porcelain", "--ignored")
    lines = (status or "").splitlines()
    changed = sum(not x.startswith("!!") for x in lines)
    ignored = [x[3:].strip('"').rstrip("/") for x in lines if x.startswith("!!")]
    local = [x for x in ignored if os.path.realpath(os.path.join(path, x)) not in others
             and not (os.path.basename(x).lower() in REBUILDABLE or x.endswith((".log", ".pyc", ".tsbuildinfo")))]
    # Removing a worktree keeps its branch in the main repo; removing a clone loses every branch.
    detached = git(path, "symbolic-ref", "-q", "HEAD") is None
    unpushed = count(git(path, "log", "--oneline", *(["HEAD"] if linked else ["HEAD", "--branches"]), "--not", "--remotes"))
    stashes = 0 if linked else count(git(path, "stash", "list"))
    using = [u for u in users_of(path, opened) if u not in PASSIVE]
    why = []
    if status is None or unpushed is None or stashes is None:
        why.append("git could not read it: check by hand")
    if using:
        why.append("in use by " + ", ".join(using[:3]))
    if locked:
        why.append("locked")
    if changed:
        why.append(f"{changed} uncommitted changes")
    if unpushed:
        kept = linked and not detached
        why.append(f"{unpushed} unpushed commits" + (" (branch stays in the main repo)" if kept else ""))
    if stashes:
        why.append(f"{stashes} stashes")
    if local:
        more = f" and {len(local) - 3} more" if len(local) > 3 else ""
        why.append("files git ignores: " + ", ".join(local[:3]) + more)
    branch = (git(path, "branch", "--show-current") or "").strip() or "(no branch)"
    last = (git(path, "log", "-1", "--format=%cs") or "").strip() or "-"
    if last >= day(time.time() - 2 * 86400):
        why.append("recent commits")
    return g, branch, last, why


def repos():
    found, missed = find_checkouts()
    checkouts, groups, dead = {}, {}, []
    for path in sorted(found):
        common = git(path, "rev-parse", "--path-format=absolute", "--git-common-dir")
        if common is None:
            try:  # a worktree whose main repo is gone
                with open(os.path.join(path, ".git"), errors="replace") as f:
                    if f.read(8) == "gitdir: ":
                        dead.append(path)
            except OSError:
                pass
            continue
        common = os.path.realpath(common.strip())
        if "/.git/modules/" in common + "/":
            continue
        checkouts[os.path.realpath(path)] = common
    linked, locked, gone, holds = set(), set(), [], {}
    for common in set(checkouts.values()):
        for i, block in enumerate((git(common, "worktree", "list", "--porcelain") or "").strip().split("\n\n")):
            rows = block.splitlines()
            if i == 0 or not rows:
                continue
            path = os.path.realpath(rows[0][len("worktree "):])
            if any(x.startswith("prunable") for x in rows):
                gone.append((path, common))
                continue
            linked.add(path)
            holds[common] = holds.get(common, 0) + 1
            checkouts.setdefault(path, common)
            if any(x.startswith("locked") for x in rows):
                locked.add(path)
    for path, common in checkouts.items():
        url = (git(common, "config", "--get", "remote.origin.url") or "").strip()
        name = url.rstrip("/").removesuffix(".git").replace(":", "/").split("/")[-2:] if url else None
        groups.setdefault("/".join(name) if name else short(common), []).append(path)
    groups = {k: v for k, v in groups.items() if len(v) > 1}
    opened = open_files()
    flat = [p for v in groups.values() for p in v]
    with cf.ThreadPoolExecutor(6) as pool:
        info = dict(zip(flat, pool.map(lambda p: inspect(p, p in linked, p in locked, opened, set(checkouts) - {p}), flat)))

    print("\n--- Repos checked out more than once (keep at least one of each) ---")
    print("    size  frees>=  last commit  kind      path")
    ready, small = 0, 0
    for name, paths in sorted(groups.items(), key=lambda kv: -sum(info[p][0].size for p in kv[1])):
        if sum(info[p][0].size for p in paths) < 100 * 2**20:
            small += 1
            continue
        print(f"\n{name}: {len(paths)} checkouts, {gb(sum(info[p][0].size for p in paths))}")
        for p in sorted(paths, key=lambda p: -info[p][0].size):
            g, branch, last, why = info[p]
            kind = "worktree" if p in linked else "main" if holds.get(checkouts[p]) else "clone"
            if kind == "main":
                why = [f"holds {holds[checkouts[p]]} worktrees: do not delete"] + why
            ready += 0 if why else g.frees
            print(f"{gb(g.size):>8} {gb(g.frees):>8}  {last:<11}  {kind:<8}  {short(p)}  [{branch}]")
            print(f"{'':>21}{'KEEP OR CHECK: ' + '; '.join(why) if why else 'looks removable: clean, pushed, not in use'}")
    if not groups:
        print("  (none)")
    else:
        print(f"\nLooks removable in total: at least {gb(ready)}" + (f". Left out {small} repos under 0.1G." if small else ""))
    if gone:
        print("\n--- Worktree records whose folder is gone (clear with: git -C <repo> worktree prune) ---")
        for p, c in gone:
            print(f"  {short(p)}  (repo: {short(c)})")
    if dead:
        print("\n--- Worktree folders whose main repo is gone (git cannot tell what is unsaved: look inside) ---")
        for p in dead:
            print("  " + short(p))
    if missed:
        print("\nNOT SEARCHED (ran out of time): " + ", ".join(short(m) for m in missed))
    print("\n(pushed is judged by each repo's last fetch)")
    if opened is None:
        print("(could not list open files: check for running users by hand)")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--check" and len(sys.argv) > 2:
        check(sys.argv[2:])
    elif sys.argv[1:] == ["--repos"]:
        repos()
    elif len(sys.argv) == 1:
        search()
    else:
        sys.exit(__doc__)
