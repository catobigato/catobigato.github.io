# CatoBigato

The official open website for **CatoBigato** — a landing page that mirrors the
learning app (every module links out to https://catobigato.com) plus a browsable
catalogue of every printable PDF book. Built with [Docusaurus](https://docusaurus.io/).

Published at **https://catobigato.github.io** (books under **/books**).

- **Home (`/`)** — a custom landing page echoing catobigato.com (no Ask Cato / sign-in,
  which need the backend); each module card opens the live app.
- **Books (`/books`)** — the Ontario Curriculum PDF library, hierarchy
  **Ontario Curriculum → Subject → Level → Book**. Each book page links to the PDF,
  the online reader, and the interactive course, and carries a giscus comment thread.

## Develop

```bash
npm install
npm run gen-books     # regenerate docs/ from the library catalogue (see below)
npm start             # dev server
npm run build         # production build → build/
```

> **Build note:** this project builds with the Rust **rspack** bundler
> (`future.faster.rspackBundler` in `docusaurus.config.ts`, via
> `@docusaurus/faster`). That is intentional — it is faster, and it avoids a
> webpack progress-bar plugin incompatibility on some machines.

## Regenerating the book pages

The 155 book pages under `docs/ontario-curriculum/` are **generated**, not written
by hand. The generator reads the CatoBigato library catalogue:

```bash
python3 scripts/generate_books.py \
  --catalog /path/to/catobigato.com/frontend/public/library/catalog.json
```

It wipes and rewrites `docs/ontario-curriculum/` and its Chinese and French
copies under `i18n/`. Re-run it whenever the library changes, then rebuild. Do
not hand-edit the generated pages.

It also reads the app's course data (`--courses …/backend/app/data/curriculum/courses`)
for each book's **What's inside** list (chapters and skills, linked into the app) and
**For teachers and parents** section, renders each PDF's first page to
`static/covers/<slug>.jpg` (needs PyMuPDF; a cover is only re-rendered when its PDF is
newer) and writes `src/data/covers.json` for the cover cards on the subject and level
pages. The guide at `/books/ontario-curriculum/teachers` comes from the `TEACHERS`
table in the same script.

**Corrections.** When a reported mistake is fixed in a new edition, add it to
`data/fixes.json` and re-run the generator — the book page lists it under
**Fixed in this edition**:

```json
{ "grade-10-math-mpm2d": [
    { "date": "2027-01-10", "en": "Chapter 3, question 12: answer corrected.",
      "zh": "第 3 章第 12 题：答案已更正。", "fr": "Chapitre 3, question 12 : réponse corrigée." } ] }
```

## Languages

English is served at `/`, Chinese at `/zh-CN/` and French at `/fr/`, chosen from
the 文A menu in the navbar. `npm run build` builds all three; `npm start -- --locale fr`
previews one. Book titles and the PDFs stay as published (the original editions),
and every language links to the single copy of each PDF under `/library/`.

| What | Where the translations come from |
|---|---|
| Homepage, navbar, footer | the app's own strings — `python3 scripts/sync_app_strings.py` copies them into `src/cbg/{en,zh,fr}.json` and writes `i18n/<locale>/docusaurus-theme-classic/navbar.json` |
| Book pages and sidebar | `scripts/generate_books.py` (subject, level and page text tables) |
| Site-only strings (Books, feedback box) | `src/cbg/site.json` |
| Search box (French) | `i18n/fr/code.json` |

Each book's feedback thread is shared across the three languages.

## Blog

Posts live in `blog/` as `YYYY-MM-DD-<slug>.md`, served at `/blog/<slug>`, with
RSS/Atom feeds, tags (`blog/tags.yml`), an archive and a comment thread under each
post. Sign posts `authors: maomao` (`blog/authors.yml`) — never a personal name.
Put a `<!-- truncate -->` line after the opening paragraph for the list page.

To translate a post, add a file with the **same name** under
`i18n/zh-CN/docusaurus-plugin-content-blog/` or `i18n/fr/docusaurus-plugin-content-blog/`;
an untranslated post is shown in English. Translated tag names are in each of those
folders' `tags.yml`. A post's comment thread is shared across the three languages.

## Comments (giscus)

Each book page ends with a feedback thread (errors, suggestions) powered by
[giscus](https://giscus.app) and stored in this repo's **Discussions → Comments**
category (Announcement format, so only maintainers and giscus open threads; anyone
signed in to GitHub can comment). Settings live in `src/giscus.config.ts`; the
[giscus GitHub App](https://github.com/apps/giscus) must stay installed on the repo.

**Word filter.** `.github/workflows/comment-filter.yml` runs on every new or edited
comment and deletes it (or hides it as abuse) if it contains a blocked word. The
deletion and the matched word show in that run's summary under **Actions**. Lists:

| File | Matched |
|---|---|
| `.github/moderation/blocked-stems.txt` | anywhere inside a word, look-alikes too (`f*ck`, `sh1t`, `f u c k`) |
| `.github/moderation/blocked-words.txt` | whole words only (`ass` but not `class`) |
| `.github/moderation/allowed-words.txt` | innocent words containing a stem (`scunthorpe`) |

Test a phrase locally: `node .github/scripts/moderate-comment.mjs --test "some text"`.
Block a repeat offender in the org's Settings → Moderation → Blocked users.

**Weekly digest.** `.github/workflows/feedback-digest.yml` runs every Monday and
opens one issue (label `feedback-digest`) listing the week's comments grouped by book,
as a checklist. No new comments, no issue. Run it by hand from Actions → Feedback
digest, or preview locally:
`GITHUB_TOKEN=$(gh auth token) node .github/scripts/feedback-digest.mjs --dry-run`.

## Visit counts

Page views and PDF downloads are counted with [GoatCounter](https://www.goatcounter.com)
(no cookies, no personal data) — dashboard at https://catobigato.goatcounter.com. The
site code is in `src/analytics.ts`; set it to `''` to switch counting off. The counting
calls, and the `?lng=zh` / `?lng=fr` added to app links on the Chinese and French
pages, live in `src/clientModules/site.ts`.

## Release

Work on `dev` (or a `feat/*` / `fix/*` / `chore/*` branch); `main` is the
released branch. Release with:

```bash
bin/release.sh -m "What this release does"      # --help for all options
```

It verifies the build, squashes the branch, merges it into `main`, tags
`v{major}.{minor}.{patch}.{build}`, pushes, syncs `dev`, and waits for the Pages
deploy. Only the project owner's account may commit and push here: the script
refuses to run unless the repo's git identity, the `origin` SSH key and every
released commit all belong to that account, and it scans the released files
(PDF text included) for personal data first, since this repo is public.

## Deploy

A GitHub Actions workflow (`.github/workflows/deploy.yml`) builds the site and
publishes it to GitHub Pages on every push to `main`. The site is served under
the domain root (`baseUrl: '/'`), with the books section mounted at `/books`
(`docs.routeBasePath`). Adjust `url` / `baseUrl` if the hosting target changes.
