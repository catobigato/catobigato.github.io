import React from 'react';
import BlogPostItem from '@theme-original/BlogPostItem';
import type BlogPostItemType from '@theme/BlogPostItem';
import type { WrapperProps } from '@docusaurus/types';
import { useBlogPost } from '@docusaurus/plugin-content-blog/client';
import GiscusComments from '@site/src/components/GiscusComments';

type Props = WrapperProps<typeof BlogPostItemType>;

/** A comment thread under each blog post (on the post's own page, not in lists). */
export default function BlogPostItemWrapper(props: Props): React.JSX.Element {
  const { isBlogPostPage } = useBlogPost();
  return (
    <>
      <BlogPostItem {...props} />
      {isBlogPostPage && <GiscusComments kind="post" />}
    </>
  );
}
