#!/usr/bin/env python3
"""Install or update these themes in T3 Code on this machine.

    python3 install.py                   # every theme
    python3 install.py arctic deep-sea   # only these
    python3 install.py --list            # what is installed, and whether it is current

Without a clone of the repo, on any machine with Python 3:

    curl -fsSL https://raw.githubusercontent.com/doublezz10/t3_themes/main/install.py | python3 -

Each <theme>/theme.json is copied into T3's themes folder as <theme>.json
(~/.t3/userdata/themes, or $T3CODE_HOME/userdata/themes). T3 watches that
folder: open windows pick the new version up within a second, and whichever
theme is selected stays selected. Pick a theme under Settings > Appearance.

Things it takes care of:

  * Add-on blocks. If the installed copy of a theme has extra CSS between
    marker comments, like

        /* >>> my-tweaks */ ... /* <<< my-tweaks */

    those blocks are carried over to the new version, in order.
  * The old file is saved to userdata/theme-backups/ before it is replaced.
  * Files are written under a temporary name and renamed, so T3 never reads a
    half-written theme.

Only the standard library is used. Works on macOS, Linux and Windows.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request

REPO = "doublezz10/t3_themes"
THEMES = ["arctic", "aurora", "bioluminescence", "deep-sea", "deep-space", "night-rain", "night-sky"]
THEMES = sorted(THEMES + [t + "-calm" for t in THEMES])
CSS_LIMIT = 100000            # T3 rejects a theme whose css is longer
DIR_LIMIT = 2 * 1024 * 1024   # T3 stops reading the folder past this many bytes of theme JSON
FILE_LIMIT = 32               # ... or past this many theme files
ADDON = re.compile(r"/\* >>> ([^\s*]+)[^*]*\*/.*?/\* <<< \1 \*/", re.S)


def themes_dir():
    home = os.environ.get("T3CODE_HOME") or os.path.join(os.path.expanduser("~"), ".t3")
    return os.path.join(home, "userdata", "themes")


def load(theme_id, here, ref):
    """The theme's JSON text: from this clone if there is one, else from GitHub."""
    if here:
        path = os.path.join(here, theme_id, "theme.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                return fh.read()
    url = f"https://raw.githubusercontent.com/{REPO}/{ref}/{theme_id}/theme.json"
    req = urllib.request.Request(url, headers={"User-Agent": "t3-themes-installer"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8")


def merged(new_text, old_text):
    """new_text with the add-on blocks of old_text appended to its css."""
    theme = json.loads(new_text)
    if not isinstance(theme.get("css"), str):
        raise ValueError("not a theme: no css")
    blocks = []
    if old_text:
        try:
            blocks = [m.group(0) for m in ADDON.finditer(json.loads(old_text).get("css") or "")]
        except ValueError:
            blocks = []
    if not blocks:
        return new_text, []
    theme["css"] = theme["css"].rstrip("\n") + "\n" + "\n".join(blocks) + "\n"
    if len(theme["css"]) > CSS_LIMIT:
        raise ValueError(f"css would be {len(theme['css'])} characters with its add-on blocks; T3 allows {CSS_LIMIT}")
    return json.dumps(theme, indent=2) + "\n", [ADDON.match(b).group(1) for b in blocks]


def main():
    ap = argparse.ArgumentParser(description="Install or update the t3_themes themes in T3 Code.")
    ap.add_argument("themes", nargs="*", help="theme ids (default: all)")
    ap.add_argument("--dir", help="T3's themes folder (default: ~/.t3/userdata/themes)")
    ap.add_argument("--ref", default="main", help="branch or tag to download from when there is no local copy")
    ap.add_argument("--list", action="store_true", help="show what is installed and stop")
    ap.add_argument("--dry-run", action="store_true", help="say what would change without writing")
    ap.add_argument("--no-backup", action="store_true", help="do not keep the replaced files")
    args = ap.parse_args()

    here = None
    script = globals().get("__file__")
    if script and os.path.isdir(os.path.join(os.path.dirname(os.path.abspath(script)), "arctic")):
        here = os.path.dirname(os.path.abspath(script))
    dest = args.dir or themes_dir()
    wanted = args.themes or THEMES
    unknown = [t for t in wanted if t not in THEMES]
    if unknown:
        sys.exit(f"unknown theme(s): {', '.join(unknown)}. Known: {', '.join(THEMES)}")
    if not os.path.isdir(dest):
        if args.list or args.dry_run:
            sys.exit(f"{dest} does not exist. Is T3 Code installed for this user? (--dir to point elsewhere)")
        os.makedirs(dest, exist_ok=True)

    changed, same, failed = [], [], []
    for tid in wanted:
        target = os.path.join(dest, tid + ".json")
        old = None
        if os.path.exists(target):
            with open(target, encoding="utf-8") as fh:
                old = fh.read()
        try:
            text, kept = merged(load(tid, here, args.ref), old)
        except Exception as err:  # noqa: BLE001  report and carry on with the other themes
            failed.append((tid, str(err)))
            continue
        note = f" (kept add-on: {', '.join(kept)})" if kept else ""
        if text == old:
            same.append(tid)
            if args.list:
                print(f"  current   {tid}{note}")
            continue
        if args.list:
            print(f"  {'outdated' if old else 'missing '}  {tid}{note}")
            continue
        changed.append(tid)
        if args.dry_run:
            print(f"  would {'update' if old else 'install'} {tid}{note}")
            continue
        if old and not args.no_backup:
            bdir = os.path.join(os.path.dirname(dest.rstrip("/\\")), "theme-backups")
            os.makedirs(bdir, exist_ok=True)
            with open(os.path.join(bdir, f"{tid}.{time.strftime('%Y%m%d-%H%M%S')}.json"), "w", encoding="utf-8") as fh:
                fh.write(old)
        tmp = os.path.join(dest, f".{tid}.{os.getpid()}.partial")  # not *.json: T3 ignores it until the rename
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp, target)
        print(f"  {'updated  ' if old else 'installed'} {tid}{note}")

    for tid, err in failed:
        print(f"  FAILED    {tid}: {err}", file=sys.stderr)
    if not args.list:
        print(f"{len(changed)} {'to change' if args.dry_run else 'changed'}, {len(same)} already current, {len(failed)} failed  ->  {dest}")
    files = [f for f in os.listdir(dest) if f.endswith(".json")]
    total = sum(os.path.getsize(os.path.join(dest, f)) for f in files)
    if len(files) > FILE_LIMIT or total > DIR_LIMIT:
        print(f"warning: the themes folder holds {len(files)} themes, {total / 1e6:.1f} MB; T3 reads at most "
              f"{FILE_LIMIT} themes and {DIR_LIMIT / 1e6:.0f} MB. Remove some.", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
