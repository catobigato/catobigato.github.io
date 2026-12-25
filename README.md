# CatoBigato Books

The documentation / books hub for **CatoBigato** — a browsable catalogue of every
printable PDF book in the CatoBigato Ontario Curriculum library. Built with
[Docusaurus](https://docusaurus.io/).

Published at **https://catobigato.github.io/books**.

The hierarchy is **Ontario Curriculum → Subject → Level → Book**. Each book page
links to the downloadable PDF, the online reader, and the matching interactive
course on the learning app, and carries its own comment thread (giscus).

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

1. On `MaggieMaomao/catobigato.github.io-docusaurus`, enable **Discussions**
   (Settings → General → Features), and add a category for the threads.
2. Install the [giscus GitHub App](https://github.com/apps/giscus) on the repo.
3. Read the category id and paste it as `categoryId` in `src/giscus.config.ts`
   (the `repoId` is already filled in).

Until `categoryId` is set, book pages show a short "comments not configured" note
instead of the widget — the site still builds and works.

## Deploy

A GitHub Actions workflow (`.github/workflows/deploy.yml`) builds the site and
publishes it to GitHub Pages on every push to `main`. The site is served under
the `/books/` base path (`baseUrl` in `docusaurus.config.ts`); adjust `url` /
`baseUrl` there if the hosting target changes.
