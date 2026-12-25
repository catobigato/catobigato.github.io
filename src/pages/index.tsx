import Layout from '@theme/Layout';
import HomePage from '../cbg/HomePage';

// The catobigato.com homepage, ported verbatim (src/cbg/HomePage.tsx). Every
// module links out to the live app; Ask Cato and sign-in are omitted because
// they need the app's backend.
export default function Home() {
  return (
    <Layout description="CatoBigato — an AI study companion for K-12 and beyond. Learn anything with a clever cat by your side.">
      <div className="cbg-app">
        <HomePage />
      </div>
    </Layout>
  );
}
