// Ported from catobigato.com frontend/src/App.tsx (Footer). The app's About /
// Reference / Contact are placeholders there; here they point somewhere real.
// Privacy and Terms are omitted until those pages exist.
import Link from '@docusaurus/Link';
import { useTranslation } from './i18n';
import { APP, LogoMark } from './LogoMark';

export default function AppFooter() {
  const { t } = useTranslation();
  const link = 'hover:text-[var(--ink)] transition-colors';

  return (
    <footer
      className="cbg-app relative z-[2] flex items-center justify-between px-6 text-[12.5px]"
      style={{
        position: 'sticky',
        bottom: 0,
        height: 'var(--footer-h)',
        flexShrink: 0,
        borderTop: '0.5px solid var(--rule)',
        background: 'var(--nav-bg)',
        backdropFilter: 'blur(12px) saturate(140%)',
        WebkitBackdropFilter: 'blur(12px) saturate(140%)',
        color: 'var(--ink-soft)',
        fontSize: 12.5,
      }}
    >
      <div className="flex items-center gap-[14px]">
        <span className="inline-flex items-center gap-[6px]">
          <LogoMark size={14} withRing={false} />
          <span style={{ fontWeight: 600, color: 'var(--ink-soft)' }}>
            Cato<span style={{ fontStyle: 'italic', color: 'var(--orange)' }}>Bigato</span>
          </span>
        </span>
        <span className="w-[3px] h-[3px] rounded-full opacity-50" style={{ background: 'var(--ink-muted)' }} />
        <span>&copy; 2026 &middot; {t('footer.madeWith')}</span>
      </div>
      <div className="hidden sm:flex items-center gap-[14px]">
        <a href={APP} className={link}>{t('footer.about')}</a>
        <a href={`${APP}/posts`} className={link}>{t('footer.blog')}</a>
        <Link to="/books" className={link}>{t('footer.reference')}</Link>
        <a href="https://github.com/catobigato" className={link}>{t('footer.contact')}</a>
      </div>
    </footer>
  );
}
