import React from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import DocCard from '@theme-original/DocCard';
import type DocCardType from '@theme/DocCard';
import type { WrapperProps } from '@docusaurus/types';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import covers from '@site/src/data/covers.json';

type Props = WrapperProps<typeof DocCardType>;
const COVERS = covers as Record<string, string>;

/** "/fr/books/x/" → "/books/x": the cover map is keyed by the English path. */
function coverKey(href: string, locales: string[], defaultLocale: string): string {
  let path = href.replace(/\/$/, '');
  for (const loc of locales) {
    if (loc !== defaultLocale && path.startsWith(`/${loc}/`)) {
      path = path.slice(loc.length + 1);
      break;
    }
  }
  return path;
}

/** Book cards on the subject/level pages show the book's cover. */
export default function DocCardWrapper(props: Props): React.JSX.Element {
  const { i18n } = useDocusaurusContext();
  const { item } = props;
  const cover = item.type === 'link' ? COVERS[coverKey(item.href, i18n.locales, i18n.defaultLocale)] : undefined;
  if (!cover || item.type !== 'link') return <DocCard {...props} />;
  return (
    <Link href={item.href} className={clsx('card', 'cbg-book-card')}>
      <img src={cover} alt="" width={64} height={83} loading="lazy" />
      <strong>{item.label}</strong>
    </Link>
  );
}
