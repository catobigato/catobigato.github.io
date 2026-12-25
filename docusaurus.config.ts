import { themes as prismThemes } from 'prism-react-renderer';
import type { Config } from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';

// The public learning app. Every module on the home page links out to it.
const APP = 'https://catobigato.com';

async function createConfig(): Promise<Config> {
  const remarkMath = (await import('remark-math')).default;
  const rehypeKatex = (await import('rehype-katex')).default;

  return {
    title: 'CatoBigato',
    tagline: 'Learn anything with a clever cat by your side',
    favicon: 'img/catobi-128.png',

    // Org-pages site served at the domain root. The home page lives at /, and
    // the Ontario Curriculum books live under /books.
    url: 'https://catobigato.github.io',
    baseUrl: '/',

    organizationName: 'catobigato',
    projectName: 'catobigato.github.io',

    onBrokenLinks: 'warn',
    onBrokenMarkdownLinks: 'warn',

    // Build with the Rust rspack bundler (via @docusaurus/faster). Faster, and
    // it sidesteps a webpack progress-bar plugin incompatibility.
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
            // The books section is mounted under /books (the home page owns /).
            routeBasePath: '/books',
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
          docsRouteBasePath: '/books',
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
      image: 'img/catobi-128.png',
      metadata: [
        {
          name: 'keywords',
          content:
            'catobigato, ai tutor, ontario curriculum, k-12, math, science, study, learning',
        },
      ],
      navbar: {
        title: 'CatoBigato',
        logo: {
          alt: 'CatoBigato',
          src: 'img/catobi-128.png',
        },
        items: [
          { href: `${APP}/curriculum`, label: 'Curriculum', position: 'left' },
          {
            type: 'docSidebar',
            sidebarId: 'booksSidebar',
            position: 'left',
            label: 'Books',
          },
          { href: `${APP}/library`, label: 'Library', position: 'left' },
          { href: `${APP}/puzzles`, label: 'Puzzles', position: 'left' },
          { href: `${APP}/games/luca`, label: 'Games', position: 'left' },
          {
            href: APP,
            label: 'Open App ↗',
            position: 'right',
            className: 'navbar-cta',
          },
        ],
        hideOnScroll: false,
      },
      footer: {
        style: 'light',
        links: [
          {
            title: 'Learn',
            items: [
              { label: 'Curriculum', href: `${APP}/curriculum` },
              { label: 'Books', to: '/books' },
              { label: 'Library', href: `${APP}/library` },
              { label: 'Visualization', href: `${APP}/visualization` },
            ],
          },
          {
            title: 'Play',
            items: [
              { label: 'Puzzles', href: `${APP}/puzzles` },
              { label: 'Games', href: `${APP}/games/luca` },
              { label: "Rubik's Cube", href: `${APP}/cube` },
              { label: 'Calculator', href: `${APP}/calculator` },
            ],
          },
          {
            title: 'CatoBigato',
            items: [
              { label: 'Open the app ↗', href: APP },
              { label: 'Developers', href: `${APP}/developers` },
            ],
          },
        ],
        copyright: 'Copyright © 2026 CatoBigato.',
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
