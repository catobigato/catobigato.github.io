import { themes as prismThemes } from 'prism-react-renderer';
import type { Config } from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';
import type { NavbarItem } from '@docusaurus/theme-common';
import tailwindPostcss from '@tailwindcss/postcss';
import { NAV_TREE } from './src/cbg/navTree';
import { translate } from './src/cbg/strings';
import { APP } from './src/cbg/constants';
import { GOATCOUNTER_ENDPOINT } from './src/analytics';
import { rmSync } from 'node:fs';
import { join } from 'node:path';

// Labels here are English. The /zh-CN/ and /fr/ navbars are translated by
// i18n/<locale>/docusaurus-theme-classic/navbar.json (scripts/generate_i18n.py).
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const t = (key: string): any => translate('en', key);

// The header mirrors the app's: one entry per NAV_TREE group, in the same order,
// each linking out to the live app. Groups with sub-items become dropdowns.
function appNavItems(): NavbarItem[] {
  return NAV_TREE.map((group): NavbarItem => {
    const label: string = t(group.nameKey);
    if (!('items' in group)) return { href: `${APP}${group.route}`, label, position: 'left' };
    return {
      type: 'dropdown',
      label,
      href: `${APP}${group.route}`,
      position: 'left',
      items: group.items.map((it) => ({
        label: 'label' in it ? it.label : (t(it.nameKey) as string),
        href: `${APP}${'route' in it ? it.route : `${group.route}#${group.id}-${it.id}`}`,
      })),
    };
  });
}

async function createConfig(): Promise<Config> {
  const remarkMath = (await import('remark-math')).default;
  const rehypeKatex = (await import('rehype-katex')).default;

  return {
    title: 'CatoBigato',
    tagline: 'Learn anything with a clever cat by your side',
    favicon: 'assets/catobi-32.png',

    // Org-pages site served at the domain root. The home page lives at /, and
    // the Ontario Curriculum books live under /books.
    url: 'https://catobigato.github.io',
    baseUrl: '/',

    organizationName: 'catobigato',
    projectName: 'catobigato.github.io',

    onBrokenLinks: 'warn',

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
        onBrokenMarkdownLinks: 'warn',
      },
    },

    // English at /, Chinese at /zh-CN/, French at /fr/ — chosen from the
    // navbar's language menu. Book PDFs stay English (they are the originals).
    i18n: {
      defaultLocale: 'en',
      locales: ['en', 'zh-CN', 'fr'],
      localeConfigs: {
        en: { label: 'English', htmlLang: 'en' },
        'zh-CN': { label: '中文', htmlLang: 'zh-CN' },
        fr: { label: 'Français', htmlLang: 'fr' },
      },
    },

    headTags: [
      { tagName: 'link', attributes: { rel: 'icon', type: 'image/png', sizes: '64x64', href: '/assets/catobi-64.png' } },
      { tagName: 'link', attributes: { rel: 'icon', type: 'image/png', sizes: '128x128', href: '/assets/catobi-128.png' } },
      { tagName: 'link', attributes: { rel: 'apple-touch-icon', href: '/assets/catobi-128.png' } },
      // The site's author is always shown as "maomao" — never the owner's personal name.
      { tagName: 'meta', attributes: { name: 'author', content: 'maomao' } },
      // Privacy-friendly visit counts (src/analytics.ts). Page views are sent by
      // src/clientModules/site.ts on each route change, hence no_onload.
      ...(GOATCOUNTER_ENDPOINT
        ? [{
            tagName: 'script',
            attributes: {
              async: 'true',
              src: 'https://gc.zgo.at/count.js',
              'data-goatcounter': GOATCOUNTER_ENDPOINT,
              'data-goatcounter-settings': '{"no_onload": true}',
            },
          }]
        : []),
    ],

    clientModules: ['./src/clientModules/site.ts'],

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
            // Keep false: it would print the git commit author's account name on every page.
            showLastUpdateAuthor: false,
          },
          // The blog lives at /blog (posts in blog/, translations in
          // i18n/<locale>/docusaurus-plugin-content-blog/). Author: maomao.
          blog: {
            routeBasePath: '/blog',
            showReadingTime: true,
            readingTime: ({ content, locale, frontMatter, defaultReadingTime }) =>
              defaultReadingTime({ content, locale, frontMatter, options: { wordsPerMinute: 200 } }),
            feedOptions: {
              type: ['rss', 'atom'],
              xslt: true,
              title: 'CatoBigato Blog',
              copyright: `© ${new Date().getFullYear()} CatoBigato`,
            },
            editUrl: undefined,
            remarkPlugins: [remarkMath],
            rehypePlugins: [rehypeKatex],
            onInlineTags: 'warn',
            onInlineAuthors: 'throw',
            onUntruncatedBlogPosts: 'ignore',
            blogTitle: 'Blog',
            blogDescription: 'News and notes from CatoBigato.',
            blogSidebarTitle: 'Recent posts',
            blogSidebarCount: 20,
            postsPerPage: 10,
          },
          pages: {
            remarkPlugins: [remarkMath],
            rehypePlugins: [rehypeKatex],
          },
          sitemap: {
            changefreq: 'weekly',
            priority: 0.5,
          },
          theme: {
            customCss: ['./src/css/custom.css', './src/css/tailwind.css', './src/cbg/app.css'],
          },
        } satisfies Preset.Options,
      ],
    ],

    plugins: [
      // Tailwind v4, for the components ported from catobigato.com (src/cbg).
      () => ({
        name: 'tailwindcss',
        configurePostCss(options) {
          options.plugins.push(tailwindPostcss());
          return options;
        },
      }),
      // static/ is copied into every locale's build, which would ship the 116 MB
      // of PDFs (and the covers) three times. Pages link to the one copy at
      // /library/… and /covers/…, so drop the duplicates from /zh-CN/ and /fr/.
      () => ({
        name: 'single-copy-library',
        async postBuild({ outDir, i18n }) {
          if (i18n.currentLocale !== i18n.defaultLocale) {
            for (const dir of ['library', 'covers']) rmSync(join(outDir, dir), { recursive: true, force: true });
          }
        },
      }),
      [
        '@easyops-cn/docusaurus-search-local',
        {
          hashed: true,
          language: ['en', 'zh', 'fr'],
          highlightSearchTermsOnTargetPage: true,
          explicitSearchResultPath: true,
          docsDir: 'docs',
          docsRouteBasePath: '/books',
          indexDocs: true,
          indexBlog: true,
          blogDir: 'blog',
          blogRouteBasePath: '/blog',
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
      image: 'assets/catobi-128.png',
      metadata: [
        {
          name: 'keywords',
          content:
            'catobigato, ai tutor, ontario curriculum, k-12, math, science, study, learning',
        },
      ],
      navbar: {
        // Brand is rendered by src/theme/Navbar/Logo (the app's mark + wordmark).
        title: 'CatoBigato',
        items: [
          // Books is this site's own main section, so it leads; the app modules follow.
          { type: 'docSidebar', sidebarId: 'booksSidebar', position: 'left', label: t('site.books') },
          { to: '/blog', label: t('site.blog'), position: 'left' },
          ...appNavItems(),
          { type: 'localeDropdown', position: 'right' },
        ],
        hideOnScroll: false,
      },
      // The footer is src/theme/Footer (the app's slim footer).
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
