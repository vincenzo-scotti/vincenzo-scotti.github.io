#!/usr/bin/env python3
"""Copy the shared <head>, header and footer of index.html into the other pages.

index.html is the template. Every other page keeps only its own <title>,
meta description and <main>…</main>; everything else is rebuilt from index.html.
Stdlib only. Usage:  python3 scripts/sync_layout.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["publications.html", "teaching.html"]


def grab(pattern: str, text: str, name: str) -> re.Match:
    m = re.search(pattern, text, re.S)
    if not m:
        raise SystemExit(f"{name}: pattern not found: {pattern[:40]}")
    return m


def main() -> None:
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    head_end = index.index("<main id=\"main\">")
    tail_start = index.index("</main>") + len("</main>")
    top, bottom = index[:head_end], index[tail_start:]

    for name in PAGES:
        path = ROOT / name
        page = path.read_text(encoding="utf-8")
        title = grab(r"<title>(.*?)</title>", page, name).group(1)
        desc = grab(r'<meta name="description" content="(.*?)">', page, name).group(1)
        main = grab(r'<main id="main">.*?</main>', page, name).group(0)

        t = re.sub(r"<title>.*?</title>", lambda _: f"<title>{title}</title>", top, count=1)
        t = re.sub(r'<meta name="description" content=".*?">', lambda _: f'<meta name="description" content="{desc}">', t, count=1)
        b = bottom
        # in-page anchors of the home page become links to it
        # (explicit index.html: "./" shows a folder listing when the files are opened locally)
        t = re.sub(r'href="#(?!main")', 'href="index.html#', t)
        b = re.sub(r'href="#', 'href="index.html#', b)
        t = t.replace(f'href="{name}"', f'href="{name}" aria-current="page"')
        path.write_text(t + main + b, encoding="utf-8")
        print(f"synced {name}")


if __name__ == "__main__":
    main()
