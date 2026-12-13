#!/usr/bin/env python3
"""vault_links.py — turn backtick vault paths into Obsidian wikilinks, and verify links.

  vault_links.py scan   [--index | --files F...] [--samples N]     dry run: what apply would change, per file
  vault_links.py apply  (--index | --files F...) [--touch] [--expand-short]
  vault_links.py verify (--index | --files F...) [--obsidian]      every wikilink resolves; path links exactly
                                                                   (--obsidian: also ask Obsidian's own resolver)

Which vault: VAULT_LINKS_VAULT=<path>, else "vault" in ~/ricci-os/config/vault_links.json:
  {"vault": "~/path/to/vault", "skip_prefixes": ["4 - Archive/", "some/folder/"]}
skip_prefixes are vault-relative folders this tool must never rewrite (archives, round-trip folders, media).

Convention (Matt, 2026-12-13): a vault note is linked as [[full/path/from/root|Label]] (`\\|` inside a table).
Rules: https://github.com/ricci-os/ricci-context-public/tree/main/tools-and-frameworks/obsidian

What converts: a `backtick span` whose text resolves to an existing .md file in the vault (with or without the
.md, with or without the vault's own path as a prefix). Left alone: folders, anchors (# or §), placeholders
(<…>, *), fenced code, frontmatter, spans already inside a markdown link.

Never touched: the config's skip_prefixes, generated exports/, agent-facing files (CLAUDE.md, AGENTS.md,
SKILL*.md), dot-folders.

`apply` refuses a file with uncommitted changes, so a batch never folds someone else's pending edit into its
commit. `--touch` lifts that for the note you are already editing (the touch rule).
`--expand-short` also rewrites short wikilinks ([[Folder/Note]]) that resolve to exactly one note into the full
path, keeping the text Matt sees.
"""
import argparse
import json
import os
import re
import subprocess
import sys

CONFIG = os.path.expanduser("~/ricci-os/config/vault_links.json")
_cfg = json.load(open(CONFIG, encoding="utf-8")) if os.path.isfile(CONFIG) else {}
_vault = os.environ.get("VAULT_LINKS_VAULT") or _cfg.get("vault")
if not _vault:
    sys.exit("vault_links: which vault? Set VAULT_LINKS_VAULT=<path>, or {\"vault\": \"<path>\"} in " + CONFIG)
VAULT = os.path.realpath(os.path.expanduser(_vault))
VAULT_NAME = os.path.basename(VAULT)  # Obsidian names a vault after its folder
PREFIXES = ("~/" + os.path.relpath(VAULT, os.path.expanduser("~")) + "/", VAULT + "/", VAULT_NAME + "/")
SKIP_PREFIXES = tuple(_cfg.get("skip_prefixes", []))
SKIP_SEGMENTS = {"exports", ".git", ".obsidian", ".trash", ".scripts", "node_modules"}
SKIP_NAMES = {"CLAUDE.md", "AGENTS.md"}

SPAN_RX = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
WIKI_RX = re.compile(r"(!?)\[\[([^\]\n]+?)\]\]")
FENCE_RX = re.compile(r"^\s*(```|~~~)")


def code_ranges(line):
    """Inline-code spans on a line; Obsidian treats a [[link]] inside one as plain text."""
    return [m.span() for m in SPAN_RX.finditer(line)]


def in_code(pos, ranges):
    return any(a <= pos < b for a, b in ranges)


# ----------------------------------------------------------------------------- vault index
def all_notes():
    out = []
    for root, dirs, files in os.walk(VAULT):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for f in files:
            out.append(os.path.relpath(os.path.join(root, f), VAULT))
    return out


NOTES = None
BY_SUFFIX = None


def index():
    global NOTES, BY_SUFFIX
    if NOTES is None:
        NOTES = set(all_notes())
        BY_SUFFIX = {}
        for n in NOTES:
            parts = n.split("/")
            for i in range(len(parts)):
                BY_SUFFIX.setdefault("/".join(parts[i:]).lower(), []).append(n)
    return NOTES


def excluded(rel):
    if rel.startswith(SKIP_PREFIXES):
        return "excluded folder"
    if any(seg in SKIP_SEGMENTS for seg in rel.split("/")[:-1]):
        return "excluded folder"
    name = os.path.basename(rel)
    if name in SKIP_NAMES or name.startswith("SKILL"):
        return "agent-facing file"
    if not rel.endswith(".md"):
        return "not a note"
    return None


def label_for(target):
    stem = os.path.basename(target)
    if stem.lower().startswith("readme - "):
        return stem[len("readme - "):]
    if stem.lower() == "readme":
        stem = os.path.basename(os.path.dirname(target)) or stem
    return stem.lstrip("-_ ") or stem


def resolve_span(text):
    """backtick text → vault-relative target without .md, or None."""
    t = text.strip()
    for p in PREFIXES:
        if t.startswith(p):
            t = t[len(p):]
            break
    if not t or t.startswith(("/", "~", "./", "../")) or any(c in t for c in "#§<>*|[]"):
        return None
    if "/" not in t:  # a bare name is too often a word, not a note
        return None
    t = t.rstrip("/")
    notes = index()
    if t.endswith(".md") and t in notes:
        return t[:-3]
    if t + ".md" in notes:
        return t
    return None


def resolve_wiki(target, note_rel):
    """Obsidian-style resolution → (vault-relative file or None, exact_from_root)."""
    notes = index()
    t = target.split("#")[0].split("^")[0].rstrip("\\").strip()
    if not t:
        return note_rel, True  # same-note heading link
    if t.startswith(("./", "../")):
        cand = os.path.normpath(os.path.join(os.path.dirname(note_rel), t))
        for c in (cand, cand + ".md"):
            if c in notes:
                return c, False
        return None, False
    for c in (t, t + ".md"):
        if c in notes:
            return c, True
    for key in (t.lower(), (t + ".md").lower()):
        hits = BY_SUFFIX.get(key, [])
        if len(hits) == 1:
            return hits[0], False
        if len(hits) > 1:
            # Obsidian picks the shortest path; flag it, a full path would be unambiguous
            return sorted(hits, key=len)[0], False
    return None, False


# ----------------------------------------------------------------------------- file selection
def dirty_set():
    r = subprocess.run(["git", "-C", VAULT, "status", "--porcelain", "-z", "-uall"],
                       capture_output=True, text=True, check=True)
    out = set()
    for entry in r.stdout.split("\0"):
        if len(entry) > 3:
            out.add(entry[3:])
    return out


def index_notes():
    out = []
    for n in sorted(index()):
        if excluded(n):
            continue
        b = os.path.basename(n).lower()
        if b.startswith("readme") or b.startswith("-") or "index" in b:
            out.append(n)
    return out


def norm_file(f):
    p = os.path.realpath(os.path.expanduser(f)) if (os.path.isabs(os.path.expanduser(f))
                                                     or os.path.exists(f)) else os.path.join(VAULT, f)
    p = os.path.realpath(p)
    if not p.startswith(VAULT + "/"):
        sys.exit(f"vault_links: not in {VAULT_NAME}: {f}")
    if not os.path.isfile(p):
        sys.exit(f"vault_links: no such file: {f}")
    return os.path.relpath(p, VAULT)


# ----------------------------------------------------------------------------- rewrite
def rewrite(text, note_rel, expand_short=False):
    """→ (new text, list of (before, after))."""
    changes = []
    lines = text.split("\n")
    in_fence = False
    in_front = bool(lines) and lines[0].strip() == "---"
    for i, line in enumerate(lines):
        if in_front:
            if i > 0 and line.strip() == "---":
                in_front = False
            continue
        if FENCE_RX.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        in_table = line.lstrip().startswith("|")
        pipe = "\\|" if in_table else "|"

        def span_sub(m):
            start, end = m.span()
            if line[max(0, start - 1):start] == "[" and line[end:end + 2] == "](":
                return m.group(0)  # already the text of a markdown link
            target = resolve_span(m.group(1))
            if not target:
                return m.group(0)
            new = f"[[{target}{pipe}{label_for(target)}]]"
            changes.append((m.group(0), new))
            return new

        line2 = SPAN_RX.sub(span_sub, line)

        if expand_short:
            ranges = code_ranges(line2)

            def wiki_sub(m):
                bang, inner = m.group(1), m.group(2)
                if bang or in_code(m.start(), ranges):
                    return m.group(0)
                tgt, _, lab = inner.partition("|")
                tgt_clean = tgt.rstrip("\\")
                if "#" in tgt_clean or "^" in tgt_clean:
                    return m.group(0)
                hit, exact = resolve_wiki(tgt_clean, note_rel)
                if not hit or exact or not hit.endswith(".md"):
                    return m.group(0)
                # unique match only
                key = tgt_clean.lower()
                if not tgt_clean.startswith(("./", "../")):
                    hits = BY_SUFFIX.get(key, []) or BY_SUFFIX.get(key + ".md", [])
                    if len(hits) != 1:
                        return m.group(0)
                shown = lab or label_for(hit[:-3])  # an explicit label stays; a bare link gets the short name
                new = f"[[{hit[:-3]}{pipe}{shown}]]"
                changes.append((m.group(0), new))
                return new

            line2 = WIKI_RX.sub(wiki_sub, line2)
        lines[i] = line2
    return "\n".join(lines), changes


def verify_text(text, note_rel):
    bad, inexact = [], []
    in_fence = False
    for line in text.split("\n"):
        if FENCE_RX.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        ranges = code_ranges(line)
        for m in WIKI_RX.finditer(line):
            if in_code(m.start(), ranges):
                continue
            tgt = m.group(2).partition("|")[0]
            hit, exact = resolve_wiki(tgt, note_rel)
            if not hit:
                bad.append(m.group(0))
            elif "/" in tgt and not exact and not tgt.startswith(("./", "../")):
                inexact.append(m.group(0))
    return bad, inexact


# ----------------------------------------------------------------------------- commands
def main():
    ap = argparse.ArgumentParser(prog="vault_links.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["scan", "apply", "verify"])
    sel = ap.add_mutually_exclusive_group()
    sel.add_argument("--files", nargs="+")
    sel.add_argument("--index", action="store_true", help="every index / README note")
    ap.add_argument("--touch", action="store_true", help="allow a file with uncommitted changes (touch rule)")
    ap.add_argument("--expand-short", action="store_true")
    ap.add_argument("--samples", type=int, default=0)
    ap.add_argument("--obsidian", action="store_true",
                    help="verify: also list unresolved links per Obsidian's CLI (needs the app running, CLI on)")
    a = ap.parse_args()

    index()
    if a.files:
        files = [norm_file(f) for f in a.files]
    elif a.index:
        files = index_notes()
    elif a.cmd == "scan":
        files = [n for n in sorted(NOTES) if not excluded(n)]
    else:
        ap.error("apply / verify need --files or --index")

    dirty = dirty_set() if a.cmd != "verify" else set()
    obs_total = [0]
    total, touched, refused, rc = 0, 0, [], 0
    for rel in files:
        why = excluded(rel)
        if why:
            if a.files:
                print(f"skip ({why}): {rel}", file=sys.stderr)
            continue
        text = open(os.path.join(VAULT, rel), encoding="utf-8").read()
        if a.cmd == "verify":
            bad, inexact = verify_text(text, rel)
            for b in bad:
                print(f"UNRESOLVED  {rel}: {b}")
            for b in inexact:
                print(f"NOT-EXACT   {rel}: {b}")
            rc |= 1 if bad else 0
            total += len(bad)
            if a.obsidian:
                r = subprocess.run(["obsidian", "links", f"vault={VAULT_NAME}", f"path={rel}"],
                                   capture_output=True, text=True, stdin=subprocess.DEVNULL)
                if r.returncode != 0 or "not enabled" in r.stdout:
                    sys.exit("vault_links: Obsidian CLI unavailable (app closed, or Settings → General → Advanced → "
                             "Command line interface is off)")
                for ln in r.stdout.splitlines():
                    if ln.endswith(" (unresolved)"):
                        print(f"OBSIDIAN-UNRESOLVED  {rel}: {ln[:-len(' (unresolved)')]}")
                        obs_total[0] += 1
            continue
        new, changes = rewrite(text, rel, a.expand_short)
        if not changes:
            continue
        if rel in dirty and not a.touch and a.cmd == "apply":
            refused.append(rel)
            continue
        total += len(changes)
        touched += 1
        flag = "  (uncommitted changes)" if rel in dirty else ""
        print(f"{len(changes):4d}  {rel}{flag}")
        for before, after in changes[:a.samples]:
            print(f"        {before}\n     →  {after}")
        if a.cmd == "apply":
            with open(os.path.join(VAULT, rel), "w", encoding="utf-8") as fh:
                fh.write(new)
    if a.cmd == "verify":
        print(f"verify: {len(files)} files, {total} unresolved"
              + (f"; Obsidian reports {obs_total[0]} unresolved" if a.obsidian else ""))
        return rc
    print(f"{a.cmd}: {total} links in {touched} files" + (" (dry run)" if a.cmd == "scan" else ""))
    if refused:
        print("REFUSED (uncommitted changes; commit first, or --touch if you are editing it):", file=sys.stderr)
        for r in refused:
            print(f"  {r}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
