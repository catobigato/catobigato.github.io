/**
 * Minimal stand-in for react-i18next's `useTranslation`, so the homepage ported
 * from catobigato.com can keep its `t('…')` calls verbatim. Strings come from
 * `en.json`, a subset of the app's own `frontend/src/i18n/en.json`.
 */
import en from './en.json';

type Opts = string | { returnObjects?: boolean };

function lookup(key: string): unknown {
  let node: unknown = en;
  for (const part of key.split('.')) {
    if (node && typeof node === 'object' && part in (node as Record<string, unknown>)) {
      node = (node as Record<string, unknown>)[part];
    } else {
      return undefined;
    }
  }
  return node;
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export function t(key: string, opts?: Opts): any {
  const value = lookup(key);
  if (value === undefined) return typeof opts === 'string' ? opts : key;
  if (typeof value === 'object' && !(typeof opts === 'object' && opts.returnObjects)) return key;
  return value;
}

export function useTranslation() {
  return { t };
}
