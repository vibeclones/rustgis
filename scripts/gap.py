#!/usr/bin/env python3
"""Choose which upstream releases to host for a project that releases far faster than we can store.

Hosts the first release that has a browser build in each GAP_DAYS-day stretch. The stretches are fixed (counted from the
Unix epoch), so a choice never changes once it is made, however many releases come after it.

stdin:  the releases as `gh api repos/<owner>/<repo>/releases` gives them (several pages in a row are fine).
Env:    NAME (the browser build is <NAME>-web-<version>.zip), LEGACY_NAME (optional: an earlier name), ASSET (optional:
        the zip's name where that doesn't fit, with {v} for the version), GAP_DAYS (default 7).
stdout: one line per stable release, newest first: <tag> TAB host | noweb | skip
          host   the release to host
          noweb  the author published no browser build for it
          skip   another release in the same stretch is hosted instead
"""
import json
import os
import sys
from datetime import datetime

GAP_DAYS = max(1, int(os.environ.get("GAP_DAYS", "7")))


def pages(text):
    """Every JSON value in the text, one after the other (gh prints one list per page)."""
    decoder, at = json.JSONDecoder(), 0
    while True:
        while at < len(text) and text[at].isspace():
            at += 1
        if at >= len(text):
            return
        value, at = decoder.raw_decode(text, at)
        yield from value if isinstance(value, list) else [value]


def zips(version):
    names = [os.environ["NAME"]] + os.environ.get("LEGACY_NAME", "").split()
    wanted = {f"{n}-web-{version}.zip" for n in names}
    if os.environ.get("ASSET"):
        wanted = {os.environ["ASSET"].replace("{v}", version)}
    return wanted


def main():
    stable = [r for r in pages(sys.stdin.read()) if not r.get("draft") and not r.get("prerelease")]
    for r in stable:
        r["when"] = datetime.fromisoformat(r["published_at"].replace("Z", "+00:00"))
        version = r["tag_name"].lstrip("v")
        r["web"] = any(a["name"] in zips(version) for a in r.get("assets", []))
    stable.sort(key=lambda r: r["when"])  # oldest first, so the first one seen in a stretch is the one to host
    taken, verdict = set(), {}
    for r in stable:
        stretch = int(r["when"].timestamp() // (GAP_DAYS * 86400))
        if not r["web"]:
            verdict[r["tag_name"]] = "noweb"
        elif stretch in taken:
            verdict[r["tag_name"]] = "skip"
        else:
            taken.add(stretch)
            verdict[r["tag_name"]] = "host"
    for r in reversed(stable):
        print(f"{r['tag_name']}\t{verdict[r['tag_name']]}")


if __name__ == "__main__":
    main()
