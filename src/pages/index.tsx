import React from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';
import useBaseUrl from '@docusaurus/useBaseUrl';
import styles from './index.module.css';

const APP = 'https://catobigato.com';

type Module = {
  tag: string;
  title: string;
  icon: string;
  desc: string;
  href: string;
  internal?: boolean;
  accent: string;
};

// Mirrors catobigato.com's modules. Every card links to the live app, except
// Books, which is this site's own section.
const MODULES: Module[] = [
  {
    tag: 'The flagship', title: 'AI Tutor', icon: '✦', accent: 'var(--orange)',
    desc: 'A chat-first tutor — attach knowledge bases, keep memory across sessions, draft essays in Co-Writer, switch to a TutorBot specialist per subject.',
    href: `${APP}/`,
  },
  {
    tag: 'Learn', title: 'Curriculum', icon: 'ƒ', accent: 'var(--c-math)',
    desc: 'Interactive courses — Ontario grades 1–12, French Immersion, IB and AP — server-graded with hints and full solutions.',
    href: `${APP}/curriculum`,
  },
  {
    tag: 'Read', title: 'Books', icon: '≣', accent: 'var(--c-lit)',
    desc: '155 printable, book-quality PDF editions of every course. Browse the whole Ontario Curriculum library right here.',
    href: '/books', internal: true,
  },
  {
    tag: 'Read', title: 'Library', icon: '◉', accent: 'var(--c-lit)',
    desc: 'Offline-ready study books and in-browser readers across every subject and level.',
    href: `${APP}/library`,
  },
  {
    tag: 'Compute', title: 'M-Calculator', icon: '=', accent: 'var(--c-math)',
    desc: 'One calculator, six modes — from arithmetic to symbolic calculus, with custom functions you can save and reuse.',
    href: `${APP}/calculator`,
  },
  {
    tag: 'Practice', title: 'Learning', icon: '⊟', accent: 'var(--c-phys)',
    desc: 'Write notes, build question sets, run timed exams, and rework what you missed. Catobi checks; teachers can too.',
    href: `${APP}/learning`,
  },
  {
    tag: 'Discover', title: 'Puzzles', icon: '☷', accent: 'var(--c-art)',
    desc: 'Browse a growing bank of curated, curriculum-aligned problems — or design your own and share them.',
    href: `${APP}/puzzles`,
  },
  {
    tag: 'Play', title: 'Games', icon: '⊞', accent: 'var(--c-chem)',
    desc: 'A gallery of classic logic games — 2048, Sudoku, Chess, Tangram, Towers of Hanoi and more.',
    href: `${APP}/games/luca`,
  },
  {
    tag: 'Play', title: "Rubik's Cube", icon: '◱', accent: 'var(--c-phys)',
    desc: 'Interactive 3D twisty puzzles — the 2×2 through 5×5 cubes and the Pyraminx, solved live in your browser.',
    href: `${APP}/cube`,
  },
  {
    tag: 'Visualize', title: 'Visualization', icon: '⚗', accent: 'var(--c-chem)',
    desc: 'Animated diagrams across math, physics, chemistry, biology, literacy and arts — rendered in your browser.',
    href: `${APP}/visualization`,
  },
  {
    tag: 'Together', title: 'Social', icon: '♡', accent: 'var(--c-bio)',
    desc: 'Follow classmates, form study groups, share progress. Competition is opt-in and never loud.',
    href: `${APP}/social`,
  },
  {
    tag: 'Build', title: 'Developers', icon: '⟐', accent: 'var(--ink-soft)',
    desc: 'An open, documented public API — build on top of the CatoBigato platform.',
    href: `${APP}/developers`,
  },
];

const SUBJECTS = [
  { icon: 'ƒ', name: 'Mathematics', accent: 'var(--c-math)' },
  { icon: '⟨ψ⟩', name: 'Physics', accent: 'var(--c-phys)' },
  { icon: '⚗', name: 'Chemistry', accent: 'var(--c-chem)' },
  { icon: '⬡', name: 'Biology', accent: 'var(--c-bio)' },
  { icon: '¶', name: 'Literacy', accent: 'var(--c-lit)' },
  { icon: '✦', name: 'Arts', accent: 'var(--c-art)' },
];

function ModuleCard({ m }: { m: Module }) {
  const inner = (
    <>
      <div className={styles.cardTag}>{m.tag}</div>
      <h3 className={styles.cardTitle}>
        <span className={styles.cardIcon}>{m.icon}</span>
        {m.title}
      </h3>
      <p className={styles.cardDesc}>{m.desc}</p>
      <div className={styles.cardArrow}>{m.internal ? 'Browse →' : 'Open ↗'}</div>
    </>
  );
  const style = { ['--accent' as string]: m.accent };
  return m.internal ? (
    <Link to={m.href} className={styles.card} style={style}>{inner}</Link>
  ) : (
    <a href={m.href} className={styles.card} style={style} target="_blank" rel="noopener noreferrer">{inner}</a>
  );
}

export default function Home(): React.JSX.Element {
  const mascot = useBaseUrl('/img/catobi-body.png');
  return (
    <Layout
      title="Learn anything with a clever cat by your side"
      description="CatoBigato is a warm, witty AI tutor that explains, quizzes, and graphs across math, science, and the humanities — plus printable books, puzzles, games and more."
    >
      <main className={styles.home}>
        {/* ── Hero ── */}
        <section className={styles.hero}>
          <div>
            <div className={styles.eyebrow}>
              <span className={styles.dot} />
              AI study companion · K-12 to college
            </div>
            <h1 className={styles.headline}>
              Learn anything with <em>a clever cat</em> by your side.
            </h1>
            <p className={styles.lede}>
              CatoBigato is a warm, witty tutor that explains, quizzes, and
              graphs — across math, science, and the humanities. Snap a problem,
              ask in plain English, and get a real teacher's answer.
            </p>
            <div className={styles.ctas}>
              <a className={styles.btnPrimary} href={APP} target="_blank" rel="noopener noreferrer">
                Start learning
                <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
                  <path d="M3 7 H 11 M 7 3 L 11 7 L 7 11" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </a>
              <Link className={styles.btnGhost} to="/books">Browse the books</Link>
            </div>
            <div className={styles.stats}>
              <div className={styles.stat}>
                <b>16<i>+</i></b>
                <span>Subjects</span>
              </div>
              <div className={styles.stat}>
                <b>155</b>
                <span>PDF books</span>
              </div>
              <div className={styles.stat}>
                <b>3</b>
                <span>Languages</span>
              </div>
            </div>
          </div>
          <div className={styles.stage}>
            <div className={styles.disc} />
            <img className={styles.mascot} src={mascot} alt="Catobi, the CatoBigato mascot" />
          </div>
        </section>

        {/* ── Modules ── */}
        <section className={styles.section}>
          <div className={styles.sectionTag}>Everything, gently arranged</div>
          <div className={styles.sectionHead}>
            <h2 className={styles.sectionTitle}>
              One calm desk, <em>many tools</em>.
            </h2>
            <p className={styles.sectionDesc}>
              Every module of the CatoBigato app — open any of them, or read the
              books right here.
            </p>
          </div>
          <div className={styles.grid}>
            {MODULES.map((m) => <ModuleCard key={m.title} m={m} />)}
          </div>
        </section>

        {/* ── Subjects ── */}
        <section className={styles.section}>
          <div className={styles.sectionTag}>Across the curriculum</div>
          <div className={styles.sectionHead}>
            <h2 className={styles.sectionTitle}>
              Every subject, <em>one place</em>.
            </h2>
          </div>
          <div className={styles.subjects}>
            {SUBJECTS.map((s) => (
              <span key={s.name} className={styles.subject} style={{ ['--accent' as string]: s.accent }}>
                <span className={styles.sIcon} style={{ color: s.accent }}>{s.icon}</span>
                {s.name}
              </span>
            ))}
          </div>
        </section>
      </main>
    </Layout>
  );
}
