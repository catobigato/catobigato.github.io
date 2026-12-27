// Weekly feedback digest.
//
// Runs from .github/workflows/feedback-digest.yml. Collects the comments and
// replies posted in the last 7 days on the book and blog threads (Discussions →
// "Comments" category, created by giscus), groups them by book, and opens ONE
// issue labelled "feedback-digest" with a checklist — tick an item when the fix
// is in the next edition (and add it to data/fixes.json so the book page shows
// it). No new comments → no issue.
//
// Local dry run (prints the issue instead of opening it):
//   GITHUB_TOKEN=$(gh auth token) GITHUB_REPOSITORY=catobigato/catobigato.github.io \
//     node .github/scripts/feedback-digest.mjs --dry-run

const DAYS = Number(process.env.DIGEST_DAYS || 7);
const CATEGORY = 'Comments';
const LABEL = 'feedback-digest';
const SITE = 'https://catobigato.github.io';
const [owner, repo] = (process.env.GITHUB_REPOSITORY || 'catobigato/catobigato.github.io').split('/');
const DRY = process.argv.includes('--dry-run');

async function gh(path, init = {}) {
  const res = await fetch(`https://api.github.com${path}`, {
    ...init,
    headers: {
      Authorization: `Bearer ${process.env.GITHUB_TOKEN}`,
      Accept: 'application/vnd.github+json',
      'Content-Type': 'application/json',
      ...(init.headers || {}),
    },
  });
  const json = await res.json().catch(() => ({}));
  if (!res.ok || json.errors) throw new Error(`${path}: ${res.status} ${JSON.stringify(json.errors ?? json)}`);
  return json;
}
const graphql = (query, variables) =>
  gh('/graphql', { method: 'POST', body: JSON.stringify({ query, variables }) }).then((j) => j.data);

const QUERY = `query($owner: String!, $repo: String!, $after: String) {
  repository(owner: $owner, name: $repo) {
    discussions(first: 50, after: $after, orderBy: {field: UPDATED_AT, direction: DESC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        title url updatedAt category { name }
        comments(last: 100) { nodes {
          author { login } createdAt body url isMinimized
          replies(last: 50) { nodes { author { login } createdAt body url isMinimized } }
        } }
      }
    }
  }
}`;

/** One line of quoted text, trimmed — enough to triage from the issue. */
function excerpt(body) {
  const text = body.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
  return text.length > 280 ? `${text.slice(0, 277)}…` : text;
}

/** "books/ontario-curriculum/math/ontario/grade-10-math-mpm2d/" → a readable name + page link. */
function describe(threadTitle) {
  const path = threadTitle.replace(/^\/+|\/+$/g, '');
  const last = path.split('/').pop() || path;
  const name = last.split('-')
    .map((w) => (/^[a-z]{3}\d[a-z]$/.test(w) ? w.toUpperCase() : w.charAt(0).toUpperCase() + w.slice(1)))
    .join(' ');
  const kind = path.startsWith('blog/') ? 'Blog post' : 'Book';
  return { kind, name, page: `${SITE}/${path}${path ? '/' : ''}`, slug: last };
}

async function main() {
  const since = new Date(Date.now() - DAYS * 86400e3);
  const threads = new Map();
  let after = null;
  outer: for (;;) {
    const data = await graphql(QUERY, { owner, repo, after });
    const page = data.repository.discussions;
    for (const d of page.nodes) {
      if (new Date(d.updatedAt) < since) break outer; // ordered by activity
      if (d.category?.name !== CATEGORY) continue;
      const fresh = [];
      for (const c of d.comments.nodes) {
        for (const x of [c, ...(c.replies?.nodes || [])]) {
          if (!x.isMinimized && new Date(x.createdAt) >= since) fresh.push(x);
        }
      }
      if (fresh.length) threads.set(d.title, { url: d.url, comments: fresh });
    }
    if (!page.pageInfo.hasNextPage) break;
    after = page.pageInfo.endCursor;
  }

  const total = [...threads.values()].reduce((n, t) => n + t.comments.length, 0);
  if (!total) { console.log(`No new feedback in the last ${DAYS} days — no digest.`); return; }

  const day = (d) => d.toISOString().slice(0, 10);
  const lines = [
    `**${total} new comment(s)** on **${threads.size}** page(s) between ${day(since)} and ${day(new Date())}.`,
    '',
    'Tick an item once it is handled. For a correction to a book, fix it in the next edition and add a line to',
    '`data/fixes.json` (`"<book-slug>": [{"date": "YYYY-MM-DD", "en": "…", "zh": "…", "fr": "…"}]`) — the book page then lists it under "Fixed in this edition".',
    '',
  ];
  const sorted = [...threads.entries()].sort((a, b) => b[1].comments.length - a[1].comments.length);
  for (const [title, t] of sorted) {
    const { kind, name, page, slug } = describe(title);
    lines.push(`### ${kind}: ${name}`, '', `[Page](${page}) · [Thread](${t.url}) · slug \`${slug}\``, '');
    for (const c of t.comments.sort((a, b) => a.createdAt.localeCompare(b.createdAt))) {
      // Plain login, no "@": an @mention would notify the commenter every week.
      lines.push(`- [ ] **${c.author?.login ?? 'ghost'}** (${day(new Date(c.createdAt))}, [link](${c.url})): ${excerpt(c.body)}`);
    }
    lines.push('');
  }
  const issue = { title: `Feedback digest: ${day(since)} → ${day(new Date())} (${total})`, body: lines.join('\n'), labels: [LABEL] };

  if (DRY) { console.log(`${issue.title}\n\n${issue.body}`); return; }
  try {
    await gh(`/repos/${owner}/${repo}/labels`, { method: 'POST', body: JSON.stringify({ name: LABEL, color: 'f08c3a', description: 'Weekly digest of book and blog comments' }) });
  } catch { /* label exists */ }
  const created = await gh(`/repos/${owner}/${repo}/issues`, { method: 'POST', body: JSON.stringify(issue) });
  console.log(`Opened ${created.html_url}`);
  const summary = process.env.GITHUB_STEP_SUMMARY;
  if (summary) (await import('node:fs')).appendFileSync(summary, `Opened [${issue.title}](${created.html_url})\n`);
}

main().catch((err) => { console.error(err); process.exit(1); });
