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
# Special Topics: focused courses outside any grade or board programme, filed by sub-category
# ("math/trigonometry") under their own root: Special Topics → Subject → Topic → Book.
# English only (decision 2027-01-02); the translated trees get the same English pages.
SPECIAL = "Special Topics"
SPECIAL_ROOT = REPO / "docs" / "special-topics"
# The app's course data (chapters, strands, skills) — the books are generated
# from it, so a book's contents and practice links come from the same source.
DEFAULT_COURSES = Path(DEFAULT_CATALOG).parents[3] / "backend" / "app" / "data" / "curriculum" / "courses"
PDF_ROOT = REPO / "static" / "library"
COVER_DIR = REPO / "static" / "covers"
COVER_MAP = REPO / "src" / "data" / "covers.json"
FIXES = REPO / "data" / "fixes.json"
SITE = "https://catobigato.github.io"
ONTARIO_CODE = re.compile(r"\b([A-Z]{3}[1-4][A-Z])\b")  # MPM2D, MTH1W, MHF4U …

# The public learning app. Book PDFs/readers and interactive courses live here.
APP = "https://www.catobigato.com"
SKILL_LABEL = re.compile(r"^(Q\d+)\s*·\s*(.+)$")   # "Q1 · How is …" → label + question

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


_GRADE_NUM = re.compile(r"grades?[- ](\d+)", re.I)


def book_rank(b: dict) -> tuple:
    """Grade order, not alphabetical ("Grade 2" before "Grade 10"): by the first grade number
    in the title or slug, a single grade before a band that starts at it (Grade 1, Grades 1–3,
    Grade 2, …); books with no grade (Pathways, AP, …) keep alphabetical order after them."""
    text = f"{b.get('title', '')} {b.get('slug', '')}"
    m = _GRADE_NUM.search(text)
    band = bool(re.search(r"grades", text, re.I))
    return (0, int(m.group(1)), band, b["title"].lower()) if m else (1, 0, False, b["title"].lower())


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
        "cover_alt": "Cover of {t}",
        "inside": "What's inside",
        "n_chapters": "{n} chapters", "n_sections": "{n} sections", "n_questions": "{n} practice questions",
        "n_skills": "{n} skills", "n_pages": "{n} pages",
        "inside_hint": "Each chapter opens in the learning app; the skills under it jump straight to the matching section.",
        "skills": "Skills",
        "teachers": "For teachers and parents",
        "code": "Ontario course code: **{c}**.",
        "strands": "Curriculum strands covered: {s}.",
        "extras": "Also in the book: a formula sheet ({f} entries) and a glossary ({g} terms).",
        "extras_g": "Also in the book: a glossary of {g} terms.",
        "use": ["**Assign a chapter.** Every chapter link above opens that chapter in the app, with worked examples and practice that gives hints and full solutions.",
                "**Target one skill.** The skill links jump to the exact section, which suits a warm-up, an exit ticket or homework on one idea.",
                "**Print for offline work.** The PDF has the same chapters, worked examples and fully solved practice, so it works where screens don't.",
                "**Check progress.** Students who sign in to the app keep their progress, and pick up where they stopped."],
        "use_nocourse": ["**Print for offline work.** The PDF is complete and self-contained.",
                         "**Little and often.** A few problems a day beats one long session a week."],
        "guide": "More ideas: [Using the books in class and at home](/books/ontario-curriculum/teachers).",
        "fixed": "Fixed in this edition",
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
        "cover_alt": "{t} 封面",
        "inside": "本书内容",
        "n_chapters": "{n} 章", "n_sections": "{n} 节", "n_questions": "{n} 道练习题",
        "n_skills": "{n} 项技能", "n_pages": "{n} 页",
        "inside_hint": "每一章都会在学习应用中打开；章节下方的技能链接会直接跳到对应的小节。",
        "skills": "技能",
        "teachers": "写给老师和家长",
        "code": "安大略课程代码：**{c}**。",
        "strands": "涵盖的课程板块：{s}。",
        "extras": "书中还包括：公式表（{f} 条）和术语表（{g} 个术语）。",
        "extras_g": "书中还包括：{g} 个术语的术语表。",
        "use": ["**布置一章。** 上面的每个章节链接都会在应用中打开该章，包含例题详解，以及带提示和完整解答的练习。",
                "**针对一项技能。** 技能链接会跳到具体的小节，适合课前热身、课堂小测或针对单一知识点的作业。",
                "**打印离线使用。** PDF 包含同样的章节、例题和完整解答的练习，没有屏幕也能用。",
                "**查看进度。** 学生登录应用后会保存学习进度，下次从中断处继续。"],
        "use_nocourse": ["**打印离线使用。** PDF 完整独立。",
                         "**少量而经常。** 每天做几道题，比一周一次长时间练习更有效。"],
        "guide": "更多建议：[在课堂和家中使用这些书](/books/ontario-curriculum/teachers)。",
        "fixed": "本版已修正",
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
        "cover_alt": "Couverture de {t}",
        "inside": "Contenu du livre",
        "n_chapters": "{n} chapitres", "n_sections": "{n} sections", "n_questions": "{n} exercices",
        "n_skills": "{n} compétences", "n_pages": "{n} pages",
        "inside_hint": "Chaque chapitre s'ouvre dans l'application ; les compétences en dessous mènent directement à la section correspondante.",
        "skills": "Compétences",
        "teachers": "Pour les enseignants et les parents",
        "code": "Code de cours de l'Ontario : **{c}**.",
        "strands": "Domaines du curriculum couverts : {s}.",
        "extras": "Le livre contient aussi un aide-mémoire de formules ({f} entrées) et un glossaire ({g} termes).",
        "extras_g": "Le livre contient aussi un glossaire de {g} termes.",
        "use": ["**Assignez un chapitre.** Chaque lien de chapitre ci-dessus ouvre ce chapitre dans l'application, avec des exemples résolus et des exercices accompagnés d'indices et de solutions complètes.",
                "**Ciblez une compétence.** Les liens de compétences mènent à la section exacte : idéal pour une mise en route, un billet de sortie ou un devoir sur une seule notion.",
                "**Imprimez pour travailler hors ligne.** Le PDF reprend les mêmes chapitres, exemples et exercices entièrement résolus, là où il n'y a pas d'écran.",
                "**Suivez les progrès.** Les élèves connectés à l'application conservent leur progression et reprennent là où ils s'étaient arrêtés."],
        "use_nocourse": ["**Imprimez pour travailler hors ligne.** Le PDF est complet et autonome.",
                         "**Peu mais souvent.** Quelques problèmes par jour valent mieux qu'une longue séance par semaine."],
        "guide": "D'autres idées : [Utiliser les livres en classe et à la maison](/books/ontario-curriculum/teachers).",
        "fixed": "Corrigé dans cette édition",
    },
}


TEACHERS = {
    "en": """---
title: "Using the books in class and at home"
sidebar_label: "For teachers and parents"
sidebar_position: 0
description: "How teachers and parents can use the free CatoBigato PDF books together with the learning app."
---

# Using the books in class and at home

Every book in this library is free to download. Each one is the printable edition of
a course in the [CatoBigato learning app](https://www.catobigato.com), so the paper
and the screen match chapter for chapter.

## What every book page gives you

- **The PDF** — chapters, worked examples and practice with full solutions.
- **What's inside** — the chapters, the curriculum strand each one belongs to, and
  the individual skills, each linked to the matching section of the app.
- **For teachers and parents** — the Ontario course code where there is one, the
  strands covered, and what else the book contains (formula sheet, glossary).
- **A feedback box** — tell us about a wrong answer or a typo, and see what others
  have reported.

## In class

- **Start from the chapter list.** Pick a chapter that matches your unit and share
  its link: students land on that chapter in the app.
- **Use a skill link for one idea.** It opens the exact section, which works well
  for a warm-up, an exit ticket, or homework on a single skill.
- **Print what you need.** The PDF works where screens don't — print one chapter as
  a packet, or keep a class set.
- **Project a worked example.** Walk through it together, then let students try the
  practice on their own.

## At home

- **Keep it short and regular.** Twenty minutes most days beats a long session once
  a week.
- **Try first, then check.** Full solutions are there to learn from after an honest
  attempt, not before.
- **Use the app for hints.** Practice in the app gives hints and keeps progress for
  students who sign in, so they pick up where they stopped.

## Choosing a book

- **By grade or course code** — the sidebar is organised by subject, then by level
  (Ontario, French Immersion, IB, AP, Foundations).
- **French Immersion** books are written in French.
- **Competition** books (the Trails) are for enrichment beyond the curriculum.

## Found a mistake?

Use the feedback box at the bottom of the book's page. Corrections are made in the
next edition, and the page lists what was fixed.
""",
    "zh": """---
title: "在课堂和家中使用这些书"
sidebar_label: "写给老师和家长"
sidebar_position: 0
description: "老师和家长如何将免费的 CatoBigato PDF 书籍与学习应用结合使用。"
---

# 在课堂和家中使用这些书

本书库中的每一本书都可以免费下载。每本书都是 [CatoBigato 学习应用](https://www.catobigato.com)
中某门课程的可打印版，纸质版和屏幕上的内容逐章对应。

## 每本书的页面提供什么

- **PDF** —— 章节讲解、例题详解，以及附完整解答的练习。
- **本书内容** —— 各章节、每章所属的课程板块，以及每一项技能，并链接到应用中对应的小节。
- **写给老师和家长** —— 安大略课程代码（如有）、涵盖的课程板块，以及书中的其他内容（公式表、术语表）。
- **反馈区** —— 告诉我们答案错误或错别字，也能看到其他读者的反馈。

## 在课堂上

- **从章节列表开始。** 选择与你的单元对应的章节并分享链接，学生会直接进入应用中的该章。
- **用技能链接讲一个知识点。** 它会打开具体的小节，适合课前热身、课堂小测或针对单一技能的作业。
- **按需打印。** 没有屏幕时 PDF 同样好用——可以打印单独一章作为讲义，或准备一套班级用书。
- **投影例题。** 先一起讲解例题，再让学生独立完成练习。

## 在家里

- **少量而规律。** 大多数日子练习二十分钟，比一周一次长时间学习更有效。
- **先尝试，再核对。** 完整解答是认真尝试之后用来学习的，而不是之前。
- **用应用获取提示。** 应用中的练习提供提示，登录后会保存进度，下次从中断处继续。

## 如何选书

- **按年级或课程代码** —— 侧边栏先按学科，再按级别（安大略、法语沉浸、IB、AP、基础）排列。
- **法语沉浸**类书籍为法文编写。
- **竞赛**类书籍（Trails 系列）用于课程之外的拓展。

## 发现错误？

请使用书籍页面底部的反馈区。我们会在下一版中修正，并在页面上列出已修正的内容。
""",
    "fr": """---
title: "Utiliser les livres en classe et à la maison"
sidebar_label: "Pour les enseignants et les parents"
sidebar_position: 0
description: "Comment les enseignants et les parents peuvent utiliser les livres PDF gratuits de CatoBigato avec l'application."
---

# Utiliser les livres en classe et à la maison

Chaque livre de cette bibliothèque se télécharge gratuitement. Chacun est l'édition
imprimable d'un cours de l'[application CatoBigato](https://www.catobigato.com) : le
papier et l'écran correspondent chapitre par chapitre.

## Ce que propose chaque page de livre

- **Le PDF** — chapitres, exemples résolus et exercices avec solutions complètes.
- **Contenu du livre** — les chapitres, le domaine du curriculum de chacun, et les
  compétences, chacune liée à la section correspondante de l'application.
- **Pour les enseignants et les parents** — le code de cours de l'Ontario s'il existe,
  les domaines couverts et ce que contient encore le livre (aide-mémoire, glossaire).
- **Un espace de commentaires** — signalez une réponse erronée ou une coquille, et voyez
  ce que d'autres ont signalé.

## En classe

- **Partez de la liste des chapitres.** Choisissez le chapitre qui correspond à votre
  unité et partagez son lien : les élèves arrivent sur ce chapitre dans l'application.
- **Un lien de compétence pour une notion.** Il ouvre la section exacte — idéal pour une
  mise en route, un billet de sortie ou un devoir sur une seule compétence.
- **Imprimez ce qu'il vous faut.** Le PDF fonctionne là où il n'y a pas d'écran :
  imprimez un chapitre en cahier, ou gardez un jeu pour la classe.
- **Projetez un exemple résolu.** Parcourez-le ensemble, puis laissez les élèves faire
  les exercices seuls.

## À la maison

- **Court et régulier.** Vingt minutes la plupart des jours valent mieux qu'une longue
  séance par semaine.
- **Essayer d'abord, vérifier ensuite.** Les solutions complètes servent à apprendre
  après un vrai essai, pas avant.
- **L'application pour les indices.** Les exercices de l'application donnent des indices
  et conservent la progression des élèves connectés.

## Choisir un livre

- **Par année ou code de cours** — la barre latérale est organisée par matière, puis par
  niveau (Ontario, immersion française, IB, AP, fondements).
- Les livres d'**immersion française** sont rédigés en français.
- Les livres de **concours** (les Trails) servent d'enrichissement au-delà du curriculum.

## Une erreur ?

Utilisez l'espace de commentaires en bas de la page du livre. Les corrections sont faites
dans l'édition suivante, et la page indique ce qui a été corrigé.
""",
}


def subject_name(slug: str, lang: str, labels: dict[str, str]) -> str:
    en = labels.get(slug, slug.replace("-", " ").title())
    return en if lang == "en" else SUBJECTS[lang].get(slug, en)


def level_name(level: str, lang: str) -> str:
    return level if lang == "en" else LEVELS[lang].get(level, level)


def mdx(text: str) -> str:
    """Make catalogue text safe in MDX prose: keep $…$ math (remark-math renders
    it), escape what MDX would read as JSX/expressions or link syntax elsewhere."""
    text = str(text)
    lone_dollar = text.count("$") % 2 == 1          # a lone $ is a currency sign
    parts = [text] if lone_dollar else re.split(r"(\$[^$]*\$)", text)
    out = []
    for part in parts:
        if not lone_dollar and part.startswith("$") and part.endswith("$") and len(part) > 1:
            out.append(part)
        else:
            part = (part.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
                    .replace("<", "&lt;").replace(">", "&gt;")
                    .replace("[", "\\[").replace("]", "\\]"))
            out.append(part.replace("$", "\\$") if lone_dollar else part)
    return "".join(out)


def load_course(book: dict, courses: Path) -> dict | None:
    rel = book.get("course")
    if not rel:
        return None
    path = courses / f"{rel}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def ontario_code(book: dict, course: dict | None) -> str | None:
    for text in ((course or {}).get("code") or "", book["title"], (course or {}).get("title") or ""):
        m = ONTARIO_CODE.search(text)
        if m:
            return m.group(1)
    return None


def cover_and_pages(book: dict) -> tuple[str | None, int | None]:
    """Render the PDF's first page to static/covers/<slug>.jpg (only when the PDF
    is newer than the cover) and return (cover path, page count)."""
    pdf = PDF_ROOT / book["pdf"]
    if not pdf.exists():
        return None, None
    import fitz  # PyMuPDF — only needed when (re)generating
    cover = COVER_DIR / f"{book['slug']}.jpg"
    doc = fitz.open(pdf)
    if not cover.exists() or cover.stat().st_mtime < pdf.stat().st_mtime:
        cover.parent.mkdir(parents=True, exist_ok=True)
        pix = doc[0].get_pixmap(matrix=fitz.Matrix(0.6, 0.6))
        cover.write_bytes(pix.tobytes("jpg", jpg_quality=80))
    return f"/covers/{cover.name}", len(doc)


def i18n_docs_dir(locale: str) -> Path:
    return REPO / "i18n" / locale / "docusaurus-plugin-content-docs" / "current"


def category(path: Path, label: str, position: int, *, key: str, collapsed: bool = True,
             description: str | None = None) -> None:
    """`key` makes each category's translation key unique (many subjects have a
    level called "Ontario"); the index page gets a stable URL mirroring the
    folders (/books/ontario-curriculum/math/ontario) instead of Docusaurus's
    numbered /books/category/ontario-3."""
    # `key` makes each category's translation key unique: many subjects have a
    # level category with the same label ("Ontario").
    data: dict = {"label": label, "key": key, "position": position,
                  "collapsible": True, "collapsed": collapsed}
    if description:
        data["link"] = {"type": "generated-index", "description": description,
                        "slug": "/" + path.relative_to(OUT_ROOT.parent).as_posix()}
    write(path / "_category_.json", json.dumps(data, indent=2) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    ap.add_argument("--courses", type=Path, default=DEFAULT_COURSES)
    args = ap.parse_args()

    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    fixes = json.loads(FIXES.read_text(encoding="utf-8")) if FIXES.exists() else {}
    covers: dict[str, str] = {}
    special_books = [b for b in catalog["books"] if b["level"] == SPECIAL]
    books = [b for b in catalog["books"] if b["level"] != SPECIAL]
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
        write(root / "teachers.md", _teachers(lang))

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
                sorted(tree[subject][level], key=book_rank), start=1
            ):
                course = load_course(book, args.courses)
                cover, pages = cover_and_pages(book)
                if cover:
                    covers[f"/books/{OUT_ROOT.name}/{rel_level.as_posix()}/{book['slug']}"] = cover
                extra = {"course": course, "cover": cover, "pages": pages,
                         "code": ontario_code(book, course), "fixes": fixes.get(book["slug"], [])}
                for lang, root in roots.items():
                    write(root / rel_level / f"{book['slug']}.mdx",
                          _book_page(book, subject_name(subject, lang, subject_labels), b_pos, lang, extra))
                n_pages += 1

    n_pages += _special_topics(special_books, subject_labels, args.courses, covers, add_label, labels)

    for loc, lang in LOCALES.items():
        out = REPO / "i18n" / loc / "docusaurus-plugin-content-docs" / "current.json"
        write(out, json.dumps(dict(sorted(labels[lang].items())), ensure_ascii=False, indent=2) + "\n")

    write(COVER_MAP, json.dumps(dict(sorted(covers.items())), indent=2) + "\n")
    print(f"Generated {n_pages} book pages x {len(roots)} languages across {len(tree)} subjects "
          f"(+ {len(special_books)} Special Topics) "
          f"({len(covers)} covers)")


def _special_topics(books: list[dict], subject_labels: dict[str, str], courses: Path, covers: dict,
                    add_label, labels: dict) -> int:
    """docs/special-topics/<subject>/<topic>/<book>.mdx, the same tree in every language (English)."""
    roots = [SPECIAL_ROOT] + [i18n_docs_dir(loc) / SPECIAL_ROOT.name for loc in LOCALES]
    for root in roots:
        if root.exists():
            shutil.rmtree(root)
    if not books:
        return 0
    en = lambda s: {l: s for l in labels}  # noqa: E731 — English labels in every language
    category(SPECIAL_ROOT, SPECIAL, 2, key="special-topics", collapsed=False,
             description="Focused courses on one topic, outside any grade or curriculum programme.")
    add_label("special-topics", SPECIAL, en(SPECIAL),
              en("Focused courses on one topic, outside any grade or curriculum programme."))
    tree: dict[str, dict[str, list[dict]]] = {}
    for b in books:
        subject, _, topic = b["category"].partition("/")
        tree.setdefault(subject, {}).setdefault(topic, []).append(b)
    n = 0
    for s_pos, subject in enumerate(sorted(tree, key=lambda x: (SUBJECT_ORDER.index(x) if x in SUBJECT_ORDER else 999, x)), 1):
        subj = subject_name(subject, "en", subject_labels)
        category(SPECIAL_ROOT / subject, subj, s_pos, key=f"special-topics/{subject}",
                 description=f"{subj} — Special Topics.")
        add_label(f"special-topics/{subject}", subj, en(subj), en(f"{subj} — Special Topics."))
        for t_pos, topic in enumerate(sorted(tree[subject]), 1):
            items = tree[subject][topic]
            name = items[0].get("category_name") or topic.replace("-", " ").title()
            rel = Path(subject) / topic
            category(SPECIAL_ROOT / rel, name, t_pos, key=f"special-topics/{subject}/{topic}",
                     description=f"{subj} › {name} — Special Topics.")
            add_label(f"special-topics/{subject}/{topic}", name, en(name), en(f"{subj} › {name} — Special Topics."))
            for b_pos, book in enumerate(sorted(items, key=book_rank), 1):
                course = load_course(book, courses)
                cover, pages = cover_and_pages(book)
                if cover:
                    covers[f"/books/{SPECIAL_ROOT.name}/{rel.as_posix()}/{book['slug']}"] = cover
                extra = {"course": course, "cover": cover, "pages": pages, "code": None, "fixes": []}
                page = _book_page(book, subj, b_pos, "en", extra)
                for root in roots:
                    write(root / rel / f"{book['slug']}.mdx", page)
                n += 1
    return n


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


def _book_page(book: dict, subject_label: str, position: int, lang: str = "en",
               extra: dict | None = None) -> str:
    T = TEXT[lang]
    extra = extra or {}
    title = book["title"]
    level = level_name(book["level"], lang)
    program_raw = book.get("program") or book["level"]
    slug = book["slug"]
    # PDFs are hosted by this site (static/library/…). A raw <a> in MDX stays a
    # plain file link, so the same /library/… URL works from every language.
    # Links into the app get ?lng=… added in the browser (src/clientModules).
    pdf_url = f"/library/{book['pdf']}"
    reader_url = f"{APP}/library/{slug}"
    course_rel = book.get("course")
    course_url = f"{APP}/curriculum/{course_rel}" if course_rel else None
    course = extra.get("course")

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

    cover = extra.get("cover")
    cover_html = (f'  <img className="book-cover" src="{cover}" alt={yaml_quote(T["cover_alt"].format(t=title))} '
                  f'width="184" height="238" />\n' if cover else "")
    image_fm = f"image: {SITE}{cover}\n" if cover else ""

    desc = (f"{title} — a Special Topics PDF book from the CatoBigato library."
            if book["level"] == SPECIAL else T["desc"].format(t=title, l=level))
    original = f"\n{T['original']}\n" if T["original"] else ""

    # --- What's inside (chapters → app, skills → section) -------------------
    stats = []
    inside = ""
    if course:
        chapters = course.get("chapters") or []
        n_sec = sum(len(c.get("sections") or []) for c in chapters)
        stats += [T["n_chapters"].format(n=len(chapters)), T["n_sections"].format(n=n_sec)]
        if course.get("question_count"):
            stats.append(T["n_questions"].format(n=course["question_count"]))
        if course.get("pounce_count"):
            stats.append(T["n_skills"].format(n=course["pounce_count"]))
    if extra.get("pages"):
        stats.append(T["n_pages"].format(n=extra["pages"]))
    if course and course.get("chapters"):
        skills_by_ch: dict[str, list[dict]] = {}
        for strand in course.get("pounces") or []:
            for tg in strand.get("targets") or []:
                skills_by_ch.setdefault(tg.get("chapter_id"), []).append(tg)
        lines = []
        for ch in course["chapters"]:
            ch_url = f"{APP}/curriculum/{course_rel}/{ch['id']}"
            show = ch.get("strand") and ch["strand"].strip().lower() != str(ch["title"]).strip().lower()
            strand = f" — *{mdx(ch['strand'])}*" if show else ""
            lines.append(f"{ch.get('num', len(lines) + 1)}. **[{mdx(ch['title'])}]({ch_url})**{strand}")
            sk = skills_by_ch.get(ch["id"]) or []
            # one skill per line (a nested list laid out in columns by .book-inside), so long
            # question-style skills ("Q1 · How is …") read as a list, not one run-on sentence
            for t in sk:
                href = f"{ch_url}{'#' + t['section_id'] if t.get('section_id') else ''}"
                m = SKILL_LABEL.match(str(t["title"]))
                text = f"**{m[1]}** · {mdx(m[2])}" if m else mdx(t["title"])
                lines.append(f"   - [{text}]({href})")
        inside = (f"\n{T['inside_hint']}\n\n<div className=\"book-inside\">\n\n" + "\n".join(lines)
                  + "\n\n</div>\n")

    # --- For teachers and parents -----------------------------------------
    teach = []
    if extra.get("code"):
        teach.append(T["code"].format(c=extra["code"]))
    if course:
        strands = []
        for ch in course.get("chapters") or []:
            if ch.get("strand") and ch["strand"] not in strands:
                strands.append(ch["strand"])
        if strands:
            teach.append(T["strands"].format(s=("、" if lang == "zh" else ", ").join(mdx(x) for x in strands)))
        f_n, g_n = len(course.get("formulaSheet") or []), len(course.get("glossary") or [])
        if f_n and g_n:
            teach.append(T["extras"].format(f=f_n, g=g_n))
        elif g_n:
            teach.append(T["extras_g"].format(g=g_n))
    bullets = "\n".join(f"- {b}" for b in (T["use"] if course else T["use_nocourse"]))
    teachers = "\n\n".join(teach + [bullets, T["guide"]])

    # --- Fixed in this edition --------------------------------------------
    fixed = ""
    if extra.get("fixes"):
        items = "\n".join(f"- **{f['date']}** — {mdx(f.get(lang) or f.get('en', ''))}" for f in extra["fixes"])
        fixed = f"\n## {T['fixed']}\n\n{items}\n"

    stats_line = f"**{' · '.join(stats)}**\n" if stats else ""
    return f"""---
title: {yaml_quote(title)}
sidebar_label: {yaml_quote(title)}
sidebar_position: {position}
description: {yaml_quote(desc)}
{image_fm}comments: true
---

# {mdx(title)}

<div className="book-hero">
{cover_html}  <div className="book-hero-body">
    <div className="book-meta">
{chr(10).join("      " + c for c in chips)}
    </div>

{T["intro"].format(t=mdx(title))}

    <div className="book-actions">
{chr(10).join("      " + a for a in actions)}
    </div>
  </div>
</div>

{T["outro"]}
{original}{fixed}
## {T["inside"]}

{stats_line}{inside}
## {T["teachers"]}

{teachers}
"""


def _teachers(lang: str) -> str:
    """The 'Using the books in class and at home' guide, per language."""
    return TEACHERS[lang]


if __name__ == "__main__":
    main()
