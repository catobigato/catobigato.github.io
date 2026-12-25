// Ported from catobigato.com frontend/src/App.tsx (LogoMark).
export { APP } from './constants';

export function LogoMark({ size = 28, withRing = true }: { size?: number; withRing?: boolean }) {
  return (
    <span
      style={{
        display: 'inline-block',
        width: size,
        height: size,
        borderRadius: '50%',
        overflow: 'hidden',
        boxShadow: withRing ? '0 0 0 1px var(--rule)' : 'none',
        flexShrink: 0,
        verticalAlign: 'middle',
      }}
      aria-label="Catobi logo"
    >
      <img
        src="/assets/catobi-avatar.png"
        alt=""
        width={size}
        height={size}
        style={{ display: 'block', width: '100%', height: '100%' }}
      />
    </span>
  );
}

/** The wordmark: "Cato" + italic orange "Bigato", in the serif face. */
export function Wordmark() {
  return (
    <span>
      Cato<span style={{ fontStyle: 'italic', color: 'var(--orange)' }}>Bigato</span>
    </span>
  );
}
