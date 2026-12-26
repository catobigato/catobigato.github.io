/**
 * Minimal stand-in for react-i18next's `useTranslation`, so the components
 * ported from catobigato.com keep their `t('…')` calls verbatim. The language
 * follows the page's Docusaurus locale (/, /zh-CN/, /fr/).
 */
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import { langOf, translate, type Lang, type Opts } from './strings';

export function useLang(): Lang {
  return langOf(useDocusaurusContext().i18n.currentLocale);
}

export function useTranslation() {
  const lang = useLang();
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  return { t: (key: string, opts?: Opts): any => translate(lang, key, opts), lang };
}
