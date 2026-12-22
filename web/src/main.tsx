import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import './app.css';
import { SessionProvider } from './account';
import { LangProvider, useT } from './i18n';
import { AdminShell, PlayerShell, StudioShell } from './layouts';
import { AllGamesPage, CreatorsPage, FeaturedPage, ReviewPage } from './pages/admin';
import { LogPage, SettingsPage, UsagePage } from './pages/admin-ops';
import { PromptsPage } from './pages/prompts';
import { SearchPage } from './pages/discover';
import { CommentsAdminPage, FriendsPage } from './pages/social';
import { FavoritesPage, GamePage, HistoryPage, HomePage, RankPage } from './pages/player';
import { AssetsPage, CreatePage, EarningsPage, MyGamesPage } from './pages/studio';
import { PlayerPage, ProfilePage } from './pages/profile';
import { Link, Router, match, useLocationKey, usePath } from './router';
import { Empty, ToastHost } from './ui';
import { SITE_NAME } from './brand';

document.title = SITE_NAME;

function NotFound() {
  const t = useT();
  return <Empty>{t('This page does not exist.', 'このページは存在しません。', '这个页面不存在。')} <Link to="/" className="text-pri">{t('Go home', 'ホームへ', '回到首页')}</Link></Empty>;
}

function Routes() {
  const path = usePath();
  const key = useLocationKey();
  if (path.startsWith('/studio')) {
    const page = path === '/studio' ? <CreatePage /> : path === '/studio/games' ? <MyGamesPage /> : path === '/studio/assets' ? <AssetsPage /> : path === '/studio/earnings' ? <EarningsPage /> : <NotFound />;
    return <StudioShell>{page}</StudioShell>;
  }
  if (path.startsWith('/admin')) {
    const page = path === '/admin' ? <ReviewPage /> : path === '/admin/games' ? <AllGamesPage /> : path === '/admin/featured' ? <FeaturedPage /> : path === '/admin/creators' ? <CreatorsPage /> : path === '/admin/comments' ? <CommentsAdminPage /> : path === '/admin/prompts' ? <PromptsPage /> : path === '/admin/settings' ? <SettingsPage /> : path === '/admin/usage' ? <UsagePage /> : path === '/admin/log' ? <LogPage /> : <NotFound />;
    return <AdminShell>{page}</AdminShell>;
  }
  const game = match('/g/:id', path);
  const person = match('/u/:id', path);
  const page = path === '/' ? <HomePage /> : path === '/browse' ? <SearchPage key={key} /> : path === '/rank' ? <RankPage /> : path === '/favorites' ? <FavoritesPage /> : path === '/history' ? <HistoryPage /> : path === '/friends' ? <FriendsPage /> : path === '/profile' ? <ProfilePage /> : person ? <PlayerPage id={person.id} /> : game ? <GamePage id={game.id} /> : <NotFound />;
  return <PlayerShell>{page}</PlayerShell>;
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <LangProvider>
      <Router>
        <SessionProvider>
          <Routes />
        </SessionProvider>
        <ToastHost />
      </Router>
    </LangProvider>
  </StrictMode>,
);
