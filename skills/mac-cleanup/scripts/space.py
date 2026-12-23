#!/usr/bin/env python3
"""Read-only disk space helper for the mac-cleanup skill. Changes nothing.

  space.py                 find big and unfinished files anywhere in $HOME
  space.py --check PATH... size up specific folders before recommending them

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


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--check" and len(sys.argv) > 2:
        check(sys.argv[2:])
    elif len(sys.argv) == 1:
        search()
    else:
        sys.exit(__doc__)
