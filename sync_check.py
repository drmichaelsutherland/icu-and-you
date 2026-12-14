#!/usr/bin/env python3
"""sync_check.py — run this BEFORE build-index.py, every time.

Why this exists
---------------
This site is edited from more than one conversation, each with its own copy of
the repository and no knowledge of the others. A copy that has gone stale still
builds cleanly and audits cleanly: audit.py compares the manifest against the
files on this disk, so a page that exists on the server but not here is outside
everything it can see. Delivering page_topic.json or index.html from a stale
copy then deletes other sessions' entries, and the pages they describe go on
being served while appearing in no list on the site.

That happened twice. Screening Room No. 2 on 11 December 2026, and then
Mnemonic 61, In The News No. 1 and Superquiz 68, found on 15 December only
because Michael noticed a page missing.

What it checks
--------------
1. Every file here against the published copy: changed, missing from one side.
2. The published manifest against this one — specifically, entries that exist
   up there and not down here. Those are what an upload from here would
   silently delete, and they are the failure above.
3. The ledger (known_pages.json): every page file ever seen in any manifest.
   Anything in it that is still served but is in neither manifest is an orphan
   — live, reachable by URL, listed nowhere.

Exit status is 1 if anything would be lost by uploading from this copy, so it
can gate a build rather than merely inform one.

It needs the network. If GitHub cannot be reached it says so and exits 2,
which is not the same as "nothing to report" and must not be read as such.
"""
import concurrent.futures
import json
import pathlib
import subprocess
import sys

RAW = "https://raw.githubusercontent.com/drmichaelsutherland/icu-and-you/main"
HERE = pathlib.Path(__file__).resolve().parent
LEDGER = HERE / "known_pages.json"

# Files that live here but are deliberately not published: work in progress,
# and this script itself until it is uploaded.
UNPUBLISHED = set()


def fetch(path, binary=False):
    """Return the published file's bytes, or None if it is not there."""
    r = subprocess.run(["curl", "-sf", "--max-time", "25", "%s/%s" % (RAW, path)],
                       capture_output=True)
    if r.returncode != 0:
        return None
    return r.stdout if binary else r.stdout.decode("utf-8", "replace")


def exists(path):
    r = subprocess.run(["curl", "-sfI", "--max-time", "20", "-o", "/dev/null",
                        "-w", "%{http_code}", "%s/%s" % (RAW, path)],
                       capture_output=True, text=True)
    return r.stdout.strip() == "200"


def main():
    problems, notes = [], []

    # ---- reachability, before anything is concluded from silence -----------
    probe = fetch("page_topic.json")
    if probe is None:
        print("sync_check: cannot reach the published site. NOTHING HAS BEEN "
              "CHECKED — do not read this as a clean result.")
        return 2

    live_m = json.loads(probe)
    here_m = json.loads((HERE / "page_topic.json").read_text(encoding="utf-8"))

    # ---- 1. file-by-file ---------------------------------------------------
    mine = sorted(p.name for p in HERE.iterdir()
                  if p.suffix in (".html", ".json", ".js", ".py")
                  and p.name not in UNPUBLISHED)

    def compare(name):
        up = fetch(name, binary=True)
        if up is None:
            return ("only-local", name)
        if up != (HERE / name).read_bytes():
            return ("differs", name)
        return None

    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        results = [r for r in ex.map(compare, mine) if r]

    differs = sorted(n for k, n in results if k == "differs")
    only_local = sorted(n for k, n in results if k == "only-local")

    # ---- 2. the manifest comparison that matters ---------------------------
    live_files = {p["file"] for p in live_m["pages"]}
    here_files = {p["file"] for p in here_m["pages"]}
    would_delete = sorted(live_files - here_files)
    would_add = sorted(here_files - live_files)

    live_series = set(live_m["series"]) - set(here_m["series"])

    # ---- 3. the orphan ledger ----------------------------------------------
    ledger = set()
    if LEDGER.exists():
        ledger = set(json.loads(LEDGER.read_text(encoding="utf-8")))
    ledger |= live_files | here_files

    unlisted = sorted(f for f in ledger if f not in live_files | here_files)
    orphans = []
    if unlisted:
        with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
            for f, live in zip(unlisted, ex.map(exists, unlisted)):
                if live:
                    orphans.append(f)

    LEDGER.write_text(json.dumps(sorted(ledger), indent=1) + "\n",
                      encoding="utf-8")

    # ---- report ------------------------------------------------------------
    if would_delete:
        problems.append(
            "the published manifest has %d page(s) this copy does not know "
            "about. Uploading page_topic.json from here would delete them, and "
            "their pages would stay live and listed nowhere:\n     %s"
            % (len(would_delete), "\n     ".join(would_delete)))
    if live_series:
        problems.append(
            "the published manifest has series this copy does not: %s"
            % ", ".join(sorted(live_series)))
    if orphans:
        problems.append(
            "%d page(s) are served but are in neither manifest — live and "
            "listed nowhere:\n     %s"
            % (len(orphans), "\n     ".join(orphans)))
    if differs:
        notes.append("differ from the published copy (expected for work you "
                     "have not uploaded yet):\n     " + "\n     ".join(differs))
    if only_local:
        notes.append("here but not published yet:\n     "
                     + "\n     ".join(only_local))
    if would_add:
        notes.append("in this manifest and not the published one (new work):"
                     "\n     " + "\n     ".join(would_add))

    for n in notes:
        print("  note     " + n)
    for p in problems:
        print("\n  PROBLEM  " + p)

    print()
    if problems:
        print("sync_check: %d problem(s). Resolve these BEFORE building, or an "
              "upload from here will lose work done elsewhere." % len(problems))
        return 1
    print("sync_check: in step with the published site — %d file(s) compared, "
          "%d page(s) in the ledger." % (len(mine), len(ledger)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
