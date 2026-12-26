/**
 * Plain string lookup, usable both from docusaurus.config.ts (Node, at build
 * time) and from React components (via the hook in ./i18n).
 *
 * - en/zh/fr.json are the app's own UI strings (scripts/sync_app_strings.py).
 * - site.json holds the handful of strings that exist only on this site.
 */
import en from './en.json';
import zh from './zh.json';
import fr from './fr.json';
import site from './site.json';

export type Lang = 'en' | 'zh' | 'fr';

/** Docusaurus locale code → the app's language key. */
export function langOf(locale: string | undefined): Lang {
  if (locale?.startsWith('zh')) return 'zh';
  if (locale?.startsWith('fr')) return 'fr';
  return 'en';
}

// Strings that exist only on this site (not in the app), per language.
const SITE = site as Record<Lang, Record<string, string>>;

const APP_STRINGS: Record<Lang, unknown> = { en, zh, fr };

function walk(root: unknown, key: string): unknown {
  let node = root;
  for (const part of key.split('.')) {
    if (node && typeof node === 'object' && part in (node as Record<string, unknown>)) {
      node = (node as Record<string, unknown>)[part];
    } else {
      return undefined;
    }
  }
  return node;
}

export type Opts = string | { returnObjects?: boolean };

/** Look `key` up in `lang`, falling back to English, then to the key itself. */
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export function translate(lang: Lang, key: string, opts?: Opts): any {
  const site = SITE[lang][key] ?? SITE.en[key];
  if (site !== undefined) return site;
  let value = walk(APP_STRINGS[lang], key);
  if (value === undefined) value = walk(APP_STRINGS.en, key);
  if (value === undefined) return typeof opts === 'string' ? opts : key;
  if (typeof value === 'object' && !(typeof opts === 'object' && opts.returnObjects)) return key;
  return value;
}
