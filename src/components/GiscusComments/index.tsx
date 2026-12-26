import React from 'react';
import Giscus from '@giscus/react';
import { useColorMode } from '@docusaurus/theme-common';
import { useLocation } from '@docusaurus/router';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import { giscusConfig, giscusConfigured } from '@site/src/giscus.config';
import { useTranslation } from '@site/src/cbg/i18n';

/** giscus UI language for each site locale. */
const GISCUS_LANG: Record<string, string> = { en: 'en', 'zh-CN': 'zh-CN', fr: 'fr' };

/**
 * The thread key for a page: its path with the locale prefix removed, in the
 * format giscus's own "pathname" mapping uses (no leading slash). So
 * /books/x/, /zh-CN/books/x/ and /fr/books/x/ all share ONE thread per book.
 */
function threadKey(pathname: string, locales: string[], defaultLocale: string): string {
  let path = pathname;
  for (const loc of locales) {
    if (loc !== defaultLocale && (path === `/${loc}` || path.startsWith(`/${loc}/`))) {
      path = path.slice(loc.length + 1) || '/';
      break;
    }
  }
  return path.length < 2 ? 'index' : path.substring(1).replace(/\.\w+$/, '');
}

/**
 * The comment thread at the bottom of every book page (kind="book": framed as
 * feedback on the book) and blog post (kind="post": plain comments). Reads its
 * ids from src/giscus.config.ts; shows a short note instead while they are unset.
 */
export default function GiscusComments({ kind = 'book' }: { kind?: 'book' | 'post' }): React.JSX.Element {
  const { colorMode } = useColorMode();
  const { pathname } = useLocation();
  const { i18n } = useDocusaurusContext();
  const { t } = useTranslation();

  const box: React.CSSProperties = {
    marginTop: '2.5rem',
    paddingTop: '1.5rem',
    borderTop: '1px solid var(--ifm-color-emphasis-300)',
  };

  if (!giscusConfigured) {
    return (
      <div style={{ ...box, color: 'var(--ifm-color-emphasis-600)', fontSize: '0.9rem' }}>
        💬 {t('site.commentsOff')}
      </div>
    );
  }

  return (
    <div style={box}>
      <h2 style={{ fontSize: '1.2rem', marginBottom: '0.25rem' }}>
        {t(kind === 'post' ? 'site.commentsTitle' : 'site.feedbackTitle')}
      </h2>
      <p style={{ color: 'var(--ifm-color-emphasis-700)', fontSize: '0.9rem' }}>
        {t(kind === 'post' ? 'site.commentsBody' : 'site.feedbackBody')}
      </p>
      <Giscus
        id="comments"
        repo={giscusConfig.repo}
        repoId={giscusConfig.repoId}
        category={giscusConfig.category}
        categoryId={giscusConfig.categoryId}
        mapping="specific"
        term={threadKey(pathname, i18n.locales, i18n.defaultLocale)}
        strict="0"
        reactionsEnabled="1"
        emitMetadata="0"
        inputPosition="top"
        theme={colorMode === 'dark' ? 'dark_dimmed' : 'light'}
        lang={GISCUS_LANG[i18n.currentLocale] ?? 'en'}
        loading="lazy"
      />
    </div>
  );
}
