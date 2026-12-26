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
 *     repository(owner: "catobigato", name: "catobigato.github.io") {
 *       id
 *       discussionCategories(first: 25) { nodes { id name } }
 *     }
 *   }'
 *
 * Paste the real repoId + categoryId below. Until then the widget renders but
 * cannot resolve a thread (the build still succeeds).
 */
export const giscusConfig = {
  repo: 'catobigato/catobigato.github.io' as `${string}/${string}`,
  repoId: 'R_kgDOWhwVzw',
  // "Comments" category (Announcement format: only maintainers + giscus open
  // threads; anyone signed in can comment on a book's thread).
  category: 'Comments',
  categoryId: 'DIC_kwDOWhwVz84DOXw8',
  // Threads are keyed per book, not per URL: the English, Chinese and French
  // pages of a book share ONE thread (see threadKey in GiscusComments).
};

export const giscusConfigured =
  giscusConfig.repoId !== 'REPLACE_WITH_REPO_ID' &&
  giscusConfig.categoryId !== 'REPLACE_WITH_CATEGORY_ID';
