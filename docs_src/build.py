#!/usr/bin/env python3
"""Builds MANUAL.md.

Each chapter lists (anchor, explanation) segments. A segment starts at the first
line (searching forward) whose stripped text starts with `anchor` and runs until
the next segment's anchor, so every source line is covered exactly once and the
code shown is copied from the real files (never retyped).
"""
import importlib, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

CHAPTERS = ["ch_dsa1", "ch_dsa2", "ch_files", "ch_repo", "ch_repo2", "ch_main_tests"]
LANG = {".h": "cpp", ".cpp": "cpp", ".sh": "bash", "Makefile": "makefile"}


def lang_of(path):
    base = os.path.basename(path)
    if base in LANG:
        return LANG[base]
    return LANG.get(os.path.splitext(path)[1], "")


def render_chapter(ch):
    path = os.path.join(ROOT, ch["path"])
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    segs = ch["segments"]
    starts, ptr = [], 0
    for anchor, _ in segs:
        i = ptr
        while i < len(lines) and not lines[i].strip().startswith(anchor):
            i += 1
        if i >= len(lines):
            raise SystemExit(f"anchor not found in {ch['path']}: {anchor!r} (after line {ptr})")
        starts.append(i)
        ptr = i + 1
    if starts[0] != 0:
        # allow leading blank lines only
        if any(l.strip() for l in lines[: starts[0]]):
            raise SystemExit(f"{ch['path']}: first anchor must be the first non-blank line")
        starts[0] = 0

    out = [f"## {ch['title']}", "", f"*File: `{ch['path']}` — {len(lines)} lines*", "", ch["intro"].strip(), ""]
    n = len(lines)
    width = len(str(n))
    for k, (anchor, expl) in enumerate(segs):
        a = starts[k]
        b = starts[k + 1] if k + 1 < len(starts) else n
        block = lines[a:b]
        while block and not block[-1].strip():
            block.pop()
        b = a + len(block)
        lo, hi = a + 1, b
        rng = f"Line {lo}" if lo == hi else f"Lines {lo}–{hi}"
        out.append(f"**{rng}**")
        out.append("")
        out.append("```" + lang_of(ch["path"]))
        for i, text in enumerate(block, start=lo):
            out.append(f"{str(i).rjust(width)} | {text}")
        out.append("```")
        out.append("")
        out.append(expl.strip())
        out.append("")
    if ch.get("outro"):
        out.append(ch["outro"].strip())
        out.append("")
    return "\n".join(out)


def main():
    parts = [open(os.path.join(HERE, "00_front.md"), encoding="utf-8").read()]
    for name in CHAPTERS:
        mod = importlib.import_module(name)
        for ch in mod.CHAPTERS:
            parts.append(render_chapter(ch))
            parts.append("\n---\n")
    parts.append(open(os.path.join(HERE, "99_back.md"), encoding="utf-8").read())
    text = "\n".join(parts)
    with open(os.path.join(ROOT, "MANUAL.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print("MANUAL.md written:", len(text.split("\n")), "lines")


if __name__ == "__main__":
    main()
