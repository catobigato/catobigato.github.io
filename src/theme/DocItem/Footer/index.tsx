import React from 'react';
import Footer from '@theme-original/DocItem/Footer';
import type FooterType from '@theme/DocItem/Footer';
import type { WrapperProps } from '@docusaurus/types';
import { useDoc } from '@docusaurus/plugin-content-docs/client';
import GiscusComments from '@site/src/components/GiscusComments';

type Props = WrapperProps<typeof FooterType>;

/**
 * Append the giscus comment thread to any doc page whose front matter sets
 * `comments: true`. Every generated book page sets it; category/index pages
 * don't, so comments appear only on the individual PDF book detail pages.
 */
export default function FooterWrapper(props: Props): React.JSX.Element {
  const { frontMatter } = useDoc();
  const showComments = (frontMatter as { comments?: boolean }).comments === true;
  return (
    <>
      <Footer {...props} />
      {showComments && <GiscusComments />}
    </>
  );
}
