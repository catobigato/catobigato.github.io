import { themes as prismThemes } from 'prism-react-renderer';
import type { Config } from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';

async function createConfig(): Promise<Config> {
  const remarkMath = (await import('remark-math')).default;
  const rehypeKatex = (await import('rehype-katex')).default;

  return {
    title: 'CatoBigato Books',
    tagline: 'Ontario Curriculum — printable PDF books for K–12',
    favicon: 'img/logo.svg',

    // The books hub is published to GitHub Pages at catobigato.github.io/books.
    // Every canonical tag, the sitemap and the search index are built from
    // this url + baseUrl pair. The learning app itself lives at
    // www.catobigato.com — a different surface, linked to from each book page.
    url: 'https://catobigato.github.io',
    baseUrl: '/books/',

    organizationName: 'MaggieMaomao',
    projectName: 'catobigato.github.io-docusaurus',

    onBrokenLinks: 'warn',
    onBrokenMarkdownLinks: 'warn',

    // Build with the Rust-based rspack bundler (via @docusaurus/faster). Faster
    // builds, and it sidesteps the webpack progress-bar plugin entirely.
    future: {
      faster: {
        rspackBundler: true,
        rspackPersistentCache: false,
        swcJsLoader: true,
        swcJsMinimizer: true,
        swcHtmlMinimizer: true,
        lightningCssMinimizer: true,
        mdxCrossCompilerCache: true,
        ssgWorkerThreads: false,
      },
    },

    markdown: {
      format: 'detect',
      hooks: {
        onBrokenMarkdownImages: 'ignore',
      },
    },

    i18n: {
      defaultLocale: 'en',
      locales: ['en'],
    },

    stylesheets: [
      {
        href: 'https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css',
        type: 'text/css',
        crossorigin: 'anonymous',
      },
    ],

    presets: [
      [
        'classic',
        {
          docs: {
            // The books ARE the site — serve the hierarchy at the root of /books/.
            routeBasePath: '/',
            sidebarPath: './sidebars.ts',
            editUrl: undefined,
            remarkPlugins: [remarkMath],
            rehypePlugins: [rehypeKatex],
            showLastUpdateTime: false,
            showLastUpdateAuthor: false,
          },
          blog: false,
          pages: {
            remarkPlugins: [remarkMath],
            rehypePlugins: [rehypeKatex],
          },
          sitemap: {
            changefreq: 'weekly',
            priority: 0.5,
          },
          theme: {
            customCss: './src/css/custom.css',
          },
        } satisfies Preset.Options,
      ],
    ],

    plugins: [
      [
        '@easyops-cn/docusaurus-search-local',
        {
          hashed: true,
          language: ['en'],
          highlightSearchTermsOnTargetPage: true,
          explicitSearchResultPath: true,
          docsDir: 'docs',
          indexDocs: true,
          indexBlog: false,
          indexPages: false,
          searchBarPosition: 'right',
        },
      ],
    ],

    themeConfig: {
      colorMode: {
        defaultMode: 'light',
        disableSwitch: false,
        respectPrefersColorScheme: true,
      },
      image: 'img/logo.svg',
      metadata: [
        {
          name: 'keywords',
          content:
            'ontario curriculum, k-12, textbooks, math, science, english, pdf books, study guides',
        },
      ],
      navbar: {
        title: 'CatoBigato Books',
        logo: {
          alt: 'CatoBigato',
          src: 'img/logo.svg',
        },
        items: [
          {
            type: 'docSidebar',
            sidebarId: 'booksSidebar',
            position: 'left',
            label: 'Ontario Curriculum',
          },
          {
            href: 'https://www.catobigato.com',
            label: 'Learning App',
            position: 'right',
          },
        ],
        hideOnScroll: false,
      },
      footer: {
        style: 'light',
        links: [
          {
            title: 'Books',
            items: [
              { label: 'Ontario Curriculum', to: '/' },
            ],
          },
          {
            title: 'CatoBigato',
            items: [
              { label: 'Learning App', href: 'https://www.catobigato.com' },
              { label: 'Library', href: 'https://www.catobigato.com/library' },
            ],
          },
        ],
        copyright:
          'Copyright © 2026 CatoBigato. Built with Docusaurus.',
      },
      prism: {
        theme: prismThemes.github,
        darkTheme: prismThemes.vsDark,
        additionalLanguages: ['bash', 'python', 'json', 'markup'],
        defaultLanguage: 'text',
      },
      tableOfContents: {
        minHeadingLevel: 2,
        maxHeadingLevel: 4,
      },
      docs: {
        sidebar: {
          hideable: true,
          autoCollapseCategories: true,
        },
      },
    } satisfies Preset.ThemeConfig,
  };
}

export default createConfig();
