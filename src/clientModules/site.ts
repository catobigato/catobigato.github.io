/**
 * Browser-side helpers for every page:
 *
 * 1. Links into the learning app open in the reader's language. On the Chinese
 *    and French pages, a link to catobigato.com gets ?lng=zh / ?lng=fr just
 *    before it is followed (click, middle-click, or "copy link"), wherever on the
 *    page it is — navbar, homepage, book pages, blog posts.
 *
 * 2. Privacy-friendly visit counts (GoatCounter: no cookies, no personal data).
 *    Page views are counted on every route change, and each PDF download is
 *    counted as an event. Nothing is counted on localhost.
 */
import type { ClientModule } from '@docusaurus/types';
import { GOATCOUNTER_ENDPOINT } from '../analytics';

const APP_HOSTS = new Set(['catobigato.com', 'www.catobigato.com']);

function appLang(): string | null {
  const lang = document.documentElement.lang || 'en';
  if (lang.startsWith('zh')) return 'zh';
  if (lang.startsWith('fr')) return 'fr';
  return null;
}

function tagAppLink(event: Event) {
  const lng = appLang();
  if (!lng) return;
  const a = (event.target as Element | null)?.closest?.('a[href]') as HTMLAnchorElement | null;
  if (!a) return;
  let url: URL;
  try { url = new URL(a.href); } catch { return; }
  if (!APP_HOSTS.has(url.hostname) || url.searchParams.get('lng') === lng) return;
  url.searchParams.set('lng', lng);
  a.href = url.toString();
}

type GoatCounter = { count?: (vars: Record<string, unknown>) => void };
declare global { interface Window { goatcounter?: GoatCounter } }

/** Count once GoatCounter's script has loaded (it loads async). */
function count(vars: Record<string, unknown>, tries = 0) {
  if (!GOATCOUNTER_ENDPOINT) return;
  const gc = window.goatcounter;
  if (gc?.count) gc.count(vars);
  else if (tries < 20) setTimeout(() => count(vars, tries + 1), 250);
}

function countDownload(event: Event) {
  const a = (event.target as Element | null)?.closest?.('a[href]') as HTMLAnchorElement | null;
  if (!a) return;
  let url: URL;
  try { url = new URL(a.href); } catch { return; }
  if (url.origin !== window.location.origin || !url.pathname.toLowerCase().endsWith('.pdf')) return;
  count({ path: `download${url.pathname}`, title: `PDF: ${document.title}`, event: true });
}

if (typeof window !== 'undefined') {
  for (const type of ['click', 'auxclick', 'contextmenu'] as const) {
    document.addEventListener(type, tagAppLink, true);
  }
  document.addEventListener('click', countDownload, true);
  document.addEventListener('auxclick', countDownload, true);
}

const module: ClientModule = {
  onRouteDidUpdate({ location, previousLocation }) {
    if (previousLocation && previousLocation.pathname === location.pathname) return;
    count({ path: location.pathname + location.search, title: document.title });
  },
};
export default module;
