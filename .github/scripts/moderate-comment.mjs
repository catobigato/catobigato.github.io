// Comment filter for the book-feedback threads (giscus → GitHub Discussions).
//
// Runs from .github/workflows/comment-filter.yml on every new or edited
// discussion comment / reply. If the text contains a blocked word, the comment
// is deleted (falling back to hiding it as abuse) and the action is written to
// the run's job summary. GitHub cannot hold comments for approval, so this is
// the fastest automatic clean-up available: seconds after posting.
//
// Word lists live in .github/moderation/:
//   blocked-stems.txt  — matched ANYWHERE inside a word (strong words that are
//                        never part of an innocent word: "f*cking", "bullsh1t")
//   blocked-words.txt  — matched only as a WHOLE word (short words that occur
//                        inside innocent ones: "ass" vs "class", "assess")
//   allowed-words.txt  — innocent words that contain a stem ("scunthorpe");
//                        removed before the stem check
//
// Local test:  node .github/scripts/moderate-comment.mjs --test "some text"

import { readFileSync, appendFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const LISTS = join(HERE, '..', 'moderation');

function loadList(name) {
  return readFileSync(join(LISTS, name), 'utf8')
    .split('\n')
    .map((l) => l.trim().toLowerCase())
    .filter((l) => l && !l.startsWith('#'));
}

const STEMS = loadList('blocked-stems.txt');
const WORDS = new Set(loadList('blocked-words.txt'));
const ALLOWED = loadList('allowed-words.txt');

// Look-alike characters people use to dodge filters.
const LEET = { '0': 'o', '1': 'i', '!': 'i', '|': 'i', '3': 'e', '4': 'a', '@': 'a', '5': 's', '$': 's', '7': 't', '8': 'b', '9': 'g', '+': 't' };
const MASK = /[*#%^~_]/; // characters that stand in for a letter: f*ck, s#it (dotted f.u.c.k is handled as a run)

/** Normalise one token: lowercase, strip accents, map look-alikes, squeeze repeats (fuuuck → fuck). */
function normalise(token) {
  let t = token.normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase();
  t = [...t].map((c) => LEET[c] ?? c).join('');
  return t.replace(/(.)\1{2,}/g, '$1$1');
}

/** A blocked word with any letter (not the first) replaced by a mask character. */
function maskedMatch(token, word) {
  if (token.length !== word.length || token[0] !== word[0]) return false;
  let masked = 0;
  for (let i = 0; i < word.length; i++) {
    if (token[i] === word[i]) continue;
    if (MASK.test(token[i])) { masked++; continue; }
    return false;
  }
  return masked > 0;
}

/** Return the blocked terms found in `text` (empty array = clean). */
export function findBlocked(text) {
  const hits = new Set();
  const raw = String(text ?? '')
    // Drop URLs and markdown link targets — they are not prose.
    .replace(/https?:\/\/\S+/g, ' ')
    .replace(/\]\([^)]*\)/g, '] ');
  const tokens = raw.split(/[\s,;:?"'()[\]{}<>/\\]+/).filter(Boolean).map(normalise);

  // Spaced-out letters: "f u c k" / "f.u.c.k" → also check the joined run.
  const runs = [];
  let run = '';
  for (const t of tokens) {
    if (t.length === 1 && /[a-z]/.test(t)) run += t;
    else { if (run.length > 2) runs.push(run); run = ''; }
  }
  if (run.length > 2) runs.push(run);
  const dotted = raw.match(/\b(?:[a-z0-9@$!][.\-_*]){2,}[a-z0-9@$!]\b/gi) ?? [];
  runs.push(...dotted.map((d) => normalise(d.replace(/[.\-_*]/g, ''))));

  const all = [...tokens, ...runs];
  for (const tok of all) {
    let letters = tok.replace(/[^a-z]/g, '');
    for (const ok of ALLOWED) letters = letters.split(ok).join(' ');
    const single = letters.replace(/(.)\1+/g, '$1'); // fuuuuck → fuck
    for (const stem of STEMS) {
      if (letters.includes(stem) || single.includes(stem) || maskedMatch(tok, stem)) hits.add(stem);
    }
    const bare = tok.replace(/^[^a-z*#]+|[^a-z*#]+$/g, '');
    if (WORDS.has(bare) || WORDS.has(letters)) hits.add(bare || letters);
    for (const w of WORDS) if (maskedMatch(bare, w)) hits.add(w);
  }
  return [...hits];
}

// ---------------------------------------------------------------------------
// GitHub side
// ---------------------------------------------------------------------------

async function graphql(query, variables) {
  const res = await fetch('https://api.github.com/graphql', {
    method: 'POST',
    headers: { Authorization: `Bearer ${process.env.GITHUB_TOKEN}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, variables }),
  });
  const json = await res.json();
  if (!res.ok || json.errors) throw new Error(JSON.stringify(json.errors ?? json));
  return json.data;
}

function summary(lines) {
  const file = process.env.GITHUB_STEP_SUMMARY;
  const text = lines.join('\n') + '\n';
  if (file) appendFileSync(file, text);
  console.log(text);
}

async function main() {
  if (process.argv[2] === '--test') {
    const hits = findBlocked(process.argv.slice(3).join(' '));
    console.log(hits.length ? `BLOCKED: ${hits.join(', ')}` : 'clean');
    process.exit(hits.length ? 1 : 0);
  }

  const event = JSON.parse(readFileSync(process.env.GITHUB_EVENT_PATH, 'utf8'));
  const comment = event.comment;
  if (!comment) { console.log('No comment in this event — nothing to do.'); return; }

  const author = comment.user?.login ?? 'unknown';
  const where = event.discussion?.title ?? '';
  const hits = findBlocked(comment.body);
  if (hits.length === 0) { console.log(`Comment by ${author} on "${where}" is clean.`); return; }

  let action = 'deleted';
  try {
    await graphql('mutation($id: ID!) { deleteDiscussionComment(input: {id: $id}) { comment { id } } }', { id: comment.node_id });
  } catch (err) {
    console.log(`Delete failed (${err.message}); hiding as abuse instead.`);
    await graphql('mutation($id: ID!) { minimizeComment(input: {subjectId: $id, classifier: ABUSE}) { minimizedComment { isMinimized } } }', { id: comment.node_id });
    action = 'hidden (marked as abuse)';
  }

  summary([
    '### 🚫 Comment removed by the word filter',
    '',
    `- **Author:** @${author} — ${event.action === 'edited' ? 'edited comment' : 'new comment'}`,
    `- **Thread:** ${where} (${event.discussion?.html_url ?? ''})`,
    `- **Matched:** ${hits.map((h) => '`' + h + '`').join(', ')}`,
    `- **Action:** ${action}`,
    '',
    'To block a repeat offender: org Settings → Moderation → Blocked users.',
  ]);
}

main().catch((err) => { console.error(err); process.exit(1); });
