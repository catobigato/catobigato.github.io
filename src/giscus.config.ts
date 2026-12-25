/**
 * giscus configuration — comments on every book page.
 *
 * giscus stores each thread as a GitHub Discussion in the repo below. Before the
 * widget can open a thread you must, ONE TIME, on that repo:
 *
 *   1. Make the repo public and enable the Discussions feature
 *      (Settings → General → Features → Discussions).
 *   2. Install the giscus GitHub App and grant it that repo:
 *      https://github.com/apps/giscus
 *   3. Visit https://giscus.app, enter the repo, pick the Discussion category
 *      (e.g. "General" or a new "Comments" category), and copy the four values
 *      it prints: repo, repoId, category, categoryId.
 *
 * You can also read the ids from the API:
 *
 *   gh api graphql -f query='
 *   query {
 *     repository(owner: "MaggieMaomao", name: "catobigato.github.io-docusaurus") {
 *       id
 *       discussionCategories(first: 25) { nodes { id name } }
 *     }
 *   }'
 *
 * Paste the real repoId + categoryId below. Until then the widget renders but
 * cannot resolve a thread (the build still succeeds).
 */
export const giscusConfig = {
  repo: 'MaggieMaomao/catobigato.github.io-docusaurus' as `${string}/${string}`,
  // Pre-filled from the live repo (gh api graphql). Safe, factual value.
  repoId: 'R_kgDOWhtyiw',
  // Fill this in after enabling Discussions and choosing a category (see above).
  category: 'General',
  categoryId: 'REPLACE_WITH_CATEGORY_ID',
  // One thread per page, keyed by the page's URL path.
  mapping: 'pathname' as const,
};

export const giscusConfigured =
  giscusConfig.repoId !== 'REPLACE_WITH_REPO_ID' &&
  giscusConfig.categoryId !== 'REPLACE_WITH_CATEGORY_ID';
