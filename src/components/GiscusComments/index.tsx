import React from 'react';
import Giscus from '@giscus/react';
import { useColorMode } from '@docusaurus/theme-common';
import { giscusConfig, giscusConfigured } from '@site/src/giscus.config';

/**
 * The comment thread shown at the bottom of every book page.
 *
 * Reads its ids from src/giscus.config.ts. If those are still placeholders we
 * render a short hint instead of a broken widget, so the site is usable before
 * the one-time giscus setup is done.
 */
export default function GiscusComments(): React.JSX.Element {
  const { colorMode } = useColorMode();

  if (!giscusConfigured) {
    return (
      <div
        style={{
          marginTop: '2.5rem',
          paddingTop: '1.5rem',
          borderTop: '1px solid var(--ifm-color-emphasis-300)',
          color: 'var(--ifm-color-emphasis-600)',
          fontSize: '0.9rem',
        }}
      >
        💬 Comments are not configured yet. Fill in <code>repoId</code> and{' '}
        <code>categoryId</code> in <code>src/giscus.config.ts</code> to enable
        them.
      </div>
    );
  }

  return (
    <div
      style={{
        marginTop: '2.5rem',
        paddingTop: '1.5rem',
        borderTop: '1px solid var(--ifm-color-emphasis-300)',
      }}
    >
      <h2 style={{ fontSize: '1.2rem', marginBottom: '0.25rem' }}>
        Feedback — found an error or have a suggestion?
      </h2>
      <p style={{ color: 'var(--ifm-color-emphasis-700)', fontSize: '0.9rem' }}>
        Tell us about a wrong answer, a typo, or something you'd like added to
        this book. Sign in with GitHub to comment.
      </p>
      <Giscus
        id="comments"
        repo={giscusConfig.repo}
        repoId={giscusConfig.repoId}
        category={giscusConfig.category}
        categoryId={giscusConfig.categoryId}
        mapping={giscusConfig.mapping}
        strict="0"
        reactionsEnabled="1"
        emitMetadata="0"
        inputPosition="top"
        theme={colorMode === 'dark' ? 'dark_dimmed' : 'light'}
        lang="en"
        loading="lazy"
      />
    </div>
  );
}
