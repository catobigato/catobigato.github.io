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

It wipes and rewrites `docs/ontario-curriculum/`. Re-run it whenever the library
changes, then rebuild. Do not hand-edit the generated pages.

## Comments (giscus)

Comments on each book page are powered by [giscus](https://giscus.app) and stored
as GitHub Discussions. Configure them once in `src/giscus.config.ts`:

1. On `catobigato/catobigato.github.io`, enable **Discussions**
   (Settings → General → Features), and add a category for the threads.
2. Install the [giscus GitHub App](https://github.com/apps/giscus) on the repo.
3. Read the category id and paste it as `categoryId` in `src/giscus.config.ts`
   (the `repoId` is already filled in).

Until `categoryId` is set, book pages show a short "comments not configured" note
instead of the widget — the site still builds and works.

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
