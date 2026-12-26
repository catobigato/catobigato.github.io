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


# ---------------------------------------------------------------------------
# Languages. English pages go to docs/; Chinese and French copies of every page
# go to i18n/<locale>/docusaurus-plugin-content-docs/current/ (same paths), and
# the translated sidebar labels to i18n/<locale>/…/current.json. Book titles and
# the PDFs themselves stay as published (they are the original editions).
# ---------------------------------------------------------------------------
LOCALES = {"zh-CN": "zh", "fr": "fr"}  # Docusaurus locale → table key below

SUBJECTS = {
    "zh": {"arts": "艺术", "biology": "生物", "business": "商科", "chemistry": "化学",
           "competition": "竞赛", "computer-science": "计算机科学", "english": "英语",
           "guidance": "指导与生涯规划", "history": "历史", "interdisciplinary": "跨学科",
           "languages": "世界语言", "math": "数学", "physical-education": "体育",
           "physics": "物理", "science": "科学", "social-studies": "社会研究",
           "technology": "技术"},
    "fr": {"arts": "Arts", "biology": "Biologie", "business": "Affaires", "chemistry": "Chimie",
           "competition": "Concours", "computer-science": "Informatique", "english": "Anglais",
           "guidance": "Orientation et carrière", "history": "Histoire",
           "interdisciplinary": "Interdisciplinaire", "languages": "Langues du monde",
           "math": "Mathématiques", "physical-education": "Éducation physique",
           "physics": "Physique", "science": "Sciences", "social-studies": "Études sociales",
           "technology": "Technologie"},
}
LEVELS = {
    "zh": {"Ontario": "安大略", "French Immersion": "法语沉浸", "Foundations": "基础",
           "IB": "IB", "AP": "AP", "Competition": "竞赛"},
    "fr": {"Ontario": "Ontario", "French Immersion": "Immersion française",
           "Foundations": "Fondements", "IB": "IB", "AP": "AP", "Competition": "Concours"},
}


def program_label(program: str, lang: str) -> str:
    """'Grade 9' / 'Grades 1–3' / 'IB Diploma' / level names, per language."""
    if lang == "en":
        return program
    m = re.fullmatch(r"Grades? (\d+)(?:–(\d+))?", program)
    if m:
        a, b = m.groups()
        if lang == "zh":
            return f"{a}–{b} 年级" if b else f"{a} 年级"
        ordinal = lambda n: f"{n}re" if n == "1" else f"{n}e"
        return f"{ordinal(a)}–{ordinal(b)} année" if b else f"{ordinal(a)} année"
    if program == "IB Diploma":
        return {"zh": "IB 文凭课程", "fr": "Diplôme de l'IB"}[lang]
    return LEVELS[lang].get(program, program)


TEXT = {
    "en": {
        "root": "Ontario Curriculum", "overview": "Overview",
        "subject_desc": "{s} books in the CatoBigato Ontario Curriculum library.",
        "level_desc": "{s} — {l} level.",
        "chip_subject": "Subject: {s}", "chip_program": "Program: {p}",
        "download": "⬇️ Download PDF", "read": "📖 Read online", "course": "🎓 Interactive course",
        "intro": "A printable, book-quality PDF edition of **{t}**, matching the interactive\ncourse in the CatoBigato learning app.",
        "outro": ("The PDF is a complete, self-contained study edition — chapters, worked examples,\n"
                  "and practice with full solutions — formatted for printing or reading offline.\n"
                  "For lessons with instant feedback and progress tracking, open the interactive\n"
                  "course on the learning app."),
        "original": "",
        "desc": "{t} — a {l} level PDF book from the CatoBigato Ontario Curriculum library.",
    },
    "zh": {
        "root": "安大略课程", "overview": "概览",
        "subject_desc": "CatoBigato 安大略课程书库中的{s}书籍。",
        "level_desc": "{s} —— {l}。",
        "chip_subject": "学科：{s}", "chip_program": "适用：{p}",
        "download": "⬇️ 下载 PDF", "read": "📖 在线阅读", "course": "🎓 互动课程",
        "intro": "**{t}** 的可打印精排 PDF 版，与 CatoBigato 学习应用中的互动课程内容一致。",
        "outro": ("PDF 是一本完整、独立的学习版本——包含章节讲解、例题详解和附完整答案的练习——"
                  "适合打印或离线阅读。如需即时反馈和学习进度跟踪，请在学习应用中打开互动课程。"),
        "original": ":::note\n本书 PDF 为原版，未翻译成中文。\n:::",
        "desc": "{t} —— CatoBigato 安大略课程书库中的{l} PDF 书籍。",
    },
    "fr": {
        "root": "Curriculum de l'Ontario", "overview": "Aperçu",
        "subject_desc": "Livres de {s} de la bibliothèque CatoBigato du curriculum de l'Ontario.",
        "level_desc": "{s} — niveau {l}.",
        "chip_subject": "Matière : {s}", "chip_program": "Niveau : {p}",
        "download": "⬇️ Télécharger le PDF", "read": "📖 Lire en ligne", "course": "🎓 Cours interactif",
        "intro": "Une édition PDF imprimable, de qualité livre, de **{t}**, conforme au cours\ninteractif de l'application d'apprentissage CatoBigato.",
        "outro": ("Le PDF est une édition d'étude complète et autonome — chapitres, exemples résolus\n"
                  "et exercices avec solutions complètes — mise en page pour l'impression ou la\n"
                  "lecture hors ligne. Pour des leçons avec rétroaction instantanée et suivi des\n"
                  "progrès, ouvrez le cours interactif dans l'application."),
        "original": ":::note\nLe PDF est l'édition originale ; il n'est pas traduit en français.\n:::",
        "desc": "{t} — un livre PDF de niveau {l} de la bibliothèque CatoBigato du curriculum de l'Ontario.",
    },
}


def subject_name(slug: str, lang: str, labels: dict[str, str]) -> str:
    en = labels.get(slug, slug.replace("-", " ").title())
    return en if lang == "en" else SUBJECTS[lang].get(slug, en)


def level_name(level: str, lang: str) -> str:
    return level if lang == "en" else LEVELS[lang].get(level, level)


def i18n_docs_dir(locale: str) -> Path:
    return REPO / "i18n" / locale / "docusaurus-plugin-content-docs" / "current"


def category(path: Path, label: str, position: int, *, key: str, collapsed: bool = True,
             description: str | None = None) -> None:
    # `key` makes each category's translation key unique: many subjects have a
    # level category with the same label ("Ontario").
    data: dict = {"label": label, "key": key, "position": position,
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

    # Fresh start (English tree + every translated tree).
    roots = {"en": OUT_ROOT}
    roots.update({LOCALES[loc]: i18n_docs_dir(loc) / OUT_ROOT.name for loc in LOCALES})
    for root in roots.values():
        if root.exists():
            shutil.rmtree(root)
        root.mkdir(parents=True)
    # Sidebar label translations, per language: key -> {message, description}.
    labels: dict[str, dict] = {lang: {} for lang in LOCALES.values()}

    def add_label(key: str, en_label: str, tr: dict[str, str], descs: dict[str, str] | None = None):
        for lang in labels:
            labels[lang][f"sidebar.booksSidebar.category.{key}"] = {
                "message": tr[lang], "description": f"The label for category '{en_label}' in sidebar 'booksSidebar'"}
            if descs:
                labels[lang][f"sidebar.booksSidebar.category.{key}.link.generated-index.description"] = {
                    "message": descs[lang],
                    "description": f"The generated-index page description for category '{en_label}' in sidebar 'booksSidebar'"}

    # Root category + landing page.
    category(OUT_ROOT, TEXT["en"]["root"], 1, key="ontario-curriculum", collapsed=False)
    add_label("ontario-curriculum", TEXT["en"]["root"], {l: TEXT[l]["root"] for l in labels})
    for lang, root in roots.items():
        write(root / "index.md", _landing(books, subject_labels, lang))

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
        rel_subj = Path(subject)
        subj_en = subject_name(subject, "en", subject_labels)
        category(OUT_ROOT / rel_subj, subj_en, s_pos, key=subject,
                 description=TEXT["en"]["subject_desc"].format(s=subj_en))
        add_label(subject, subj_en,
                  {l: subject_name(subject, l, subject_labels) for l in labels},
                  {l: TEXT[l]["subject_desc"].format(s=subject_name(subject, l, subject_labels)) for l in labels})
        levels = sorted(tree[subject], key=level_rank)
        # A subject that lives at a single level doesn't need a Level sub-tier —
        # the level is still shown as a chip on each book page.
        flatten = len(levels) == 1
        for l_pos, level in enumerate(levels, start=1):
            if flatten:
                rel_level = rel_subj
            else:
                rel_level = rel_subj / slugify(level)
                key = f"{subject}/{slugify(level)}"
                category(OUT_ROOT / rel_level, level, l_pos, key=key,
                         description=TEXT["en"]["level_desc"].format(s=subj_en, l=level))
                add_label(key, level, {l: level_name(level, l) for l in labels},
                          {l: TEXT[l]["level_desc"].format(s=subject_name(subject, l, subject_labels),
                                                           l=level_name(level, l)) for l in labels})
            for b_pos, book in enumerate(
                sorted(tree[subject][level], key=lambda x: x["title"].lower()), start=1
            ):
                for lang, root in roots.items():
                    write(root / rel_level / f"{book['slug']}.mdx",
                          _book_page(book, subject_name(subject, lang, subject_labels), b_pos, lang))
                n_pages += 1

    for loc, lang in LOCALES.items():
        out = REPO / "i18n" / loc / "docusaurus-plugin-content-docs" / "current.json"
        write(out, json.dumps(dict(sorted(labels[lang].items())), ensure_ascii=False, indent=2) + "\n")

    print(f"Generated {n_pages} book pages x {len(roots)} languages across {len(tree)} subjects")


def _landing(books: list[dict], subject_labels: dict[str, str], lang: str) -> str:
    n = len(books)
    subjects = sorted({b["subject"] for b in books})
    levels = sorted({b["level"] for b in books})
    sep = "、" if lang == "zh" else ", "
    subj_list = sep.join(subject_name(s, lang, subject_labels) for s in subjects)
    lvl_list = sep.join(level_name(l, lang) for l in levels)
    T = TEXT[lang]
    head = f"""---
title: {yaml_quote(T["root"])}
sidebar_label: {yaml_quote(T["overview"])}
slug: /
description: {yaml_quote({"en": "Printable PDF books for the Ontario K–12 curriculum, from CatoBigato.",
                          "zh": "CatoBigato 出品的安大略 K–12 课程可打印 PDF 书籍。",
                          "fr": "Livres PDF imprimables pour le curriculum de l'Ontario de la maternelle à la 12e année, par CatoBigato."}[lang])}
---

# {T["root"]}

"""
    if lang == "zh":
        return head + f"""**CatoBigato** 学习书库中每门课程的可打印精排 PDF 版——共 **{n} 本书**，
涵盖 **{len(subjects)} 个学科**，级别包括{lvl_list}。

每本书的页面都提供：

- ⬇️ 可下载的 **PDF** 版本，
- 📖 **在线阅读**，以及
- 🎓 学习应用中对应的 **互动课程**。

可在侧边栏按学科浏览，或使用上方的搜索。每本书的页面都有反馈区——
发现错别字或答案错误、有疑问或改进建议，都欢迎告诉我们。

:::info 书籍来源
这些书由开放的 CatoBigato 课程生成，PDF 为原版（未翻译）。完整的互动体验——
课程讲解、即时反馈练习和学习进度跟踪——请访问 [www.catobigato.com](https://www.catobigato.com)。
:::

**学科：** {subj_list}。
"""
    if lang == "fr":
        return head + f"""Des éditions PDF imprimables, de qualité livre, de chaque cours de la bibliothèque
d'apprentissage **CatoBigato** — **{n} livres** dans **{len(subjects)} matières**, aux niveaux
{lvl_list}.

Chaque page de livre propose :

- ⬇️ une édition **PDF téléchargeable**,
- 📖 une **lecture en ligne**, et
- 🎓 le **cours interactif** correspondant dans l'application.

Parcourez par matière dans la barre latérale, ou utilisez la recherche ci-dessus. Chaque
page de livre a un fil de commentaires — signalez une coquille, posez une question ou
proposez une amélioration.

:::info D'où viennent ces livres
Ils sont générés à partir du curriculum ouvert CatoBigato ; les PDF sont les éditions
originales (non traduites). L'expérience interactive complète — leçons, exercices avec
rétroaction instantanée et suivi des progrès — se trouve sur [www.catobigato.com](https://www.catobigato.com).
:::

**Matières :** {subj_list}.
"""
    return head + f"""Printable, book-quality PDF editions of every course in the **CatoBigato**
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


def _book_page(book: dict, subject_label: str, position: int, lang: str = "en") -> str:
    T = TEXT[lang]
    title = book["title"]
    level = level_name(book["level"], lang)
    program_raw = book.get("program") or book["level"]
    slug = book["slug"]
    # PDFs are hosted by this site (static/library/…, the same paths the app
    # used under /library/…). A raw <a> in MDX stays a plain file link, so the
    # same /library/… URL works from every language (one copy, at the root).
    pdf_url = f"/library/{book['pdf']}"
    reader_url = f"{APP}/library/{slug}"
    course = book.get("course")
    course_url = f"{APP}/curriculum/{course}" if course else None

    chips = [
        f'<span className="chip">{T["chip_subject"].format(s=subject_label)}</span>',
        f'<span className="chip level">{level}</span>',
    ]
    if program_raw and program_raw != book["level"]:
        chips.append(f'<span className="chip">{T["chip_program"].format(p=program_label(program_raw, lang))}</span>')

    actions = [
        f'<a className="button button--primary button--lg" href="{pdf_url}" '
        f'download>{T["download"]}</a>',
        f'<a className="button button--secondary button--lg" href="{reader_url}" '
        f'target="_blank" rel="noopener noreferrer">{T["read"]}</a>',
    ]
    if course_url:
        actions.append(
            f'<a className="button button--secondary button--lg" href="{course_url}" '
            f'target="_blank" rel="noopener noreferrer">{T["course"]}</a>'
        )

    desc = T["desc"].format(t=title, l=level)
    original = f"\n{T['original']}\n" if T["original"] else ""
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

{T["intro"].format(t=title)}

<div className="book-actions">
{chr(10).join("  " + a for a in actions)}
</div>

{T["outro"]}
{original}"""


if __name__ == "__main__":
    main()
