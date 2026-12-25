#!/usr/bin/env python3
"""Generate the Docusaurus book hierarchy from the CatoBigato library catalog.

Reads the library catalog (the 155 PDF books published in the CatoBigato learning
app) and writes one Docusaurus doc page per book, organised as:

    Ontario Curriculum  (root)
      └─ Subject            (Mathematics, Science, …)
           └─ Level           (Ontario, French Immersion, IB, AP, …)
                └─ Book        (one page per PDF, with Read / Download / Course links
                                and a giscus comment thread)

Everything under docs/ontario-curriculum/ is regenerated on each run.

    python3 scripts/generate_books.py [--catalog /path/to/library/catalog.json]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DEFAULT_CATALOG = Path(
    "/home/whereq/git/catobigato.com/frontend/public/library/catalog.json"
)
OUT_ROOT = REPO / "docs" / "ontario-curriculum"

# The public learning app. Book PDFs/readers and interactive courses live here.
APP = "https://www.catobigato.com"

# Preferred subject order in the sidebar (anything else is appended alphabetically).
SUBJECT_ORDER = [
    "math", "science", "physics", "chemistry", "biology",
    "computer-science", "technology", "english", "languages",
    "history", "social-studies", "business", "arts",
    "physical-education", "guidance", "interdisciplinary", "competition",
]

# Preferred level order within a subject.
LEVEL_ORDER = [
    "Ontario", "French Immersion", "Foundations", "IB", "AP", "Competition",
]


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "item"


def yaml_quote(text: str) -> str:
    return '"' + str(text).replace("\\", "\\\\").replace('"', '\\"') + '"'


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def category(path: Path, label: str, position: int, *, collapsed: bool = True,
             description: str | None = None) -> None:
    data: dict = {"label": label, "position": position,
                  "collapsible": True, "collapsed": collapsed}
    if description:
        data["link"] = {"type": "generated-index", "description": description}
    write(path / "_category_.json", json.dumps(data, indent=2) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    args = ap.parse_args()

    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    books = catalog["books"]
    subject_labels = {s["key"]: s["label"] for s in catalog.get("subjects", [])}

    # Fresh start.
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    OUT_ROOT.mkdir(parents=True)

    # Root category + landing page.
    category(OUT_ROOT, "Ontario Curriculum", 1, collapsed=False)
    write(OUT_ROOT / "index.md", _landing(books, subject_labels))

    # Group: subject -> level -> [books]
    tree: dict[str, dict[str, list[dict]]] = {}
    for b in books:
        tree.setdefault(b["subject"], {}).setdefault(b["level"], []).append(b)

    def subject_rank(slug: str) -> tuple:
        return (SUBJECT_ORDER.index(slug) if slug in SUBJECT_ORDER else 999,
                subject_labels.get(slug, slug).lower())

    def level_rank(level: str) -> tuple:
        return (LEVEL_ORDER.index(level) if level in LEVEL_ORDER else 999, level.lower())

    n_pages = 0
    for s_pos, subject in enumerate(sorted(tree, key=subject_rank), start=1):
        subj_dir = OUT_ROOT / subject
        subj_label = subject_labels.get(subject, subject.replace("-", " ").title())
        category(subj_dir, subj_label, s_pos,
                 description=f"{subj_label} books in the CatoBigato Ontario Curriculum library.")
        levels = sorted(tree[subject], key=level_rank)
        # A subject that lives at a single level doesn't need a Level sub-tier —
        # the level is still shown as a chip on each book page.
        flatten = len(levels) == 1
        for l_pos, level in enumerate(levels, start=1):
            if flatten:
                level_dir = subj_dir
            else:
                level_dir = subj_dir / slugify(level)
                category(level_dir, level, l_pos,
                         description=f"{subj_label} — {level} level.")
            for b_pos, book in enumerate(
                sorted(tree[subject][level], key=lambda x: x["title"].lower()), start=1
            ):
                write(level_dir / f"{book['slug']}.mdx", _book_page(book, subj_label, b_pos))
                n_pages += 1

    print(f"Generated {n_pages} book pages across {len(tree)} subjects "
          f"into {OUT_ROOT.relative_to(REPO)}")


def _landing(books: list[dict], subject_labels: dict[str, str]) -> str:
    n = len(books)
    subjects = sorted({b["subject"] for b in books})
    levels = sorted({b["level"] for b in books})
    subj_list = ", ".join(subject_labels.get(s, s) for s in subjects)
    return f"""---
title: Ontario Curriculum
sidebar_label: Overview
slug: /
description: Printable PDF books for the Ontario K–12 curriculum, from CatoBigato.
---

# Ontario Curriculum

Printable, book-quality PDF editions of every course in the **CatoBigato**
learning library — **{n} books** across **{len(subjects)} subjects** and
levels including {", ".join(levels)}.

Each book page links to:

- ⬇️ a **downloadable PDF** edition,
- 📖 an **online reader**, and
- 🎓 the matching **interactive course** on the learning app.

Browse by subject in the sidebar, or search above. Every book page has a
comment thread — tell us about a typo, ask a question, or share how you used it.

:::info Where these come from
These books are generated from the open CatoBigato curriculum. The full
interactive experience — lessons, practice with instant feedback, and progress
tracking — lives at [www.catobigato.com](https://www.catobigato.com).
:::

**Subjects:** {subj_list}.
"""


def _book_page(book: dict, subject_label: str, position: int) -> str:
    title = book["title"]
    level = book["level"]
    program = book.get("program") or level
    slug = book["slug"]
    # PDFs are hosted by this site (static/library/…, the same paths the app
    # used under /library/…). A raw <a> in MDX stays a plain file link.
    pdf_url = f"/library/{book['pdf']}"
    reader_url = f"{APP}/library/{slug}"
    course = book.get("course")
    course_url = f"{APP}/curriculum/{course}" if course else None

    chips = [
        f'<span className="chip">Subject: {subject_label}</span>',
        f'<span className="chip level">{level}</span>',
    ]
    if program and program != level:
        chips.append(f'<span className="chip">Program: {program}</span>')

    actions = [
        f'<a className="button button--primary button--lg" href="{pdf_url}" '
        f'download>⬇️ Download PDF</a>',
        f'<a className="button button--secondary button--lg" href="{reader_url}" '
        f'target="_blank" rel="noopener noreferrer">📖 Read online</a>',
    ]
    if course_url:
        actions.append(
            f'<a className="button button--secondary button--lg" href="{course_url}" '
            f'target="_blank" rel="noopener noreferrer">🎓 Interactive course</a>'
        )

    desc = f"{title} — a {level} level PDF book from the CatoBigato Ontario Curriculum library."
    return f"""---
title: {yaml_quote(title)}
sidebar_label: {yaml_quote(title)}
sidebar_position: {position}
description: {yaml_quote(desc)}
comments: true
---

# {title}

<div className="book-meta">
{chr(10).join("  " + c for c in chips)}
</div>

A printable, book-quality PDF edition of **{title}**, matching the interactive
course in the CatoBigato learning app.

<div className="book-actions">
{chr(10).join("  " + a for a in actions)}
</div>

The PDF is a complete, self-contained study edition — chapters, worked examples,
and practice with full solutions — formatted for printing or reading offline.
For lessons with instant feedback and progress tracking, open the interactive
course on the learning app.
"""


if __name__ == "__main__":
    main()
