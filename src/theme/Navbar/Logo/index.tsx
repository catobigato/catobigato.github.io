// Replaces the navbar brand with the app's: round Catobi mark + "Cato<em>Bigato</em>".
import Link from '@docusaurus/Link';
import { LogoMark, Wordmark } from '../../../cbg/LogoMark';

export default function NavbarLogo() {
  return (
    <Link to="/" className="navbar__brand cbg-brand" aria-label="CatoBigato home">
      <LogoMark size={26} />
      <Wordmark />
    </Link>
  );
}
