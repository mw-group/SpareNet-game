import { StrictMode, useEffect } from 'react';
import { createRoot } from 'react-dom/client';
import './app.css';
import { SessionHost } from './account';
import { PeopleHost } from './people';
import { loadLang, useT } from './i18n';
import { useSettings } from './store/settings';
import { AdminShell, PlayerShell, StudioShell } from './layouts';
import { AllGamesPage, CreatorsPage, FeaturedPage, ReviewPage } from './pages/admin';
import { JobsPage, LogPage, SettingsPage, UsagePage, VouchersPage } from './pages/admin-ops';
import { AdminsPage, OverviewPage, UsersPage } from './pages/admin-staff';
import { PromptsPage } from './pages/prompts';
import { SearchPage } from './pages/discover';
import { CommentsAdminPage, FriendsPage } from './pages/social';
import { FavoritesPage, GamePage, HistoryPage, HomePage, RankPage } from './pages/player';
import { AssetsPage, CreatePage, EarningsPage, MyGamesPage } from './pages/studio';
import { StatsPage } from './pages/stats';
import { BoardPage } from './pages/board';
import { PlayerPage, ProfilePage } from './pages/profile';
import { LegalPage } from './pages/legal';
import { Link, Router, match, navigate, useLocationKey, usePath } from './router';
import { useSession } from './store/session';
import { Empty, ToastHost } from './ui';
import { SITE_NAME } from './brand';

document.title = SITE_NAME;

function NotFound() {
  const t = useT();
  return <Empty>{t('main.thisPageDoesNot')} <Link to="/" className="text-pri">{t('main.goHome')}</Link></Empty>;
}

function Routes() {
  const path = usePath();
  const key = useLocationKey();
  // A company account looks after the site from the admin. It has no player pages and no studio of its own.
  const { me } = useSession();
  const legal = path === '/terms' ? 'terms' : path === '/privacy' ? 'privacy' : null;
  const staffElsewhere = me?.role === 'admin' && !path.startsWith('/admin') && !legal;
  useEffect(() => { if (staffElsewhere) navigate('/admin'); }, [staffElsewhere]);
  if (staffElsewhere) return null;
  if (path.startsWith('/studio')) {
    const stats = match('/studio/games/:id/stats', path);
    const board = match('/studio/games/:id', path);
    const page = stats ? <StatsPage id={stats.id} key={stats.id} /> : board ? <BoardPage id={board.id} key={board.id} /> : path === '/studio' ? <CreatePage /> : path === '/studio/games' ? <MyGamesPage /> : path === '/studio/assets' ? <AssetsPage /> : path === '/studio/earnings' ? <EarningsPage /> : <NotFound />;
    return <StudioShell>{page}</StudioShell>;
  }
  if (path.startsWith('/admin')) {
    const page = path === '/admin' ? <OverviewPage /> : path === '/admin/review' ? <ReviewPage /> : path === '/admin/users' ? <UsersPage /> : path === '/admin/admins' ? <AdminsPage /> : path === '/admin/games' ? <AllGamesPage /> : path === '/admin/featured' ? <FeaturedPage /> : path === '/admin/creators' ? <CreatorsPage /> : path === '/admin/comments' ? <CommentsAdminPage /> : path === '/admin/prompts' ? <PromptsPage /> : path === '/admin/jobs' ? <JobsPage /> : path === '/admin/vouchers' ? <VouchersPage /> : path === '/admin/settings' ? <SettingsPage /> : path === '/admin/usage' ? <UsagePage /> : path === '/admin/log' ? <LogPage /> : <NotFound />;
    return <AdminShell>{page}</AdminShell>;
  }
  const game = match('/g/:id', path);
  const person = match('/u/:id', path);
  const page = legal ? <LegalPage doc={legal} /> : path === '/' ? <HomePage /> : path === '/browse' ? <SearchPage key={key} /> : path === '/rank' ? <RankPage /> : path === '/favorites' ? <FavoritesPage /> : path === '/history' ? <HistoryPage /> : path === '/friends' ? <FriendsPage /> : path === '/profile' ? <ProfilePage /> : person ? <PlayerPage id={person.id} /> : game ? <GamePage id={game.id} /> : <NotFound />;
  return <PlayerShell>{page}</PlayerShell>;
}

// The texts of the starting language are fetched before the first picture, so the page never opens in English and then changes.
void loadLang(useSettings.getState().lang).then(() => {
  createRoot(document.getElementById('root')!).render(
    <StrictMode>
      <Router>
        <Routes />
        <SessionHost />
        <PeopleHost />
        <ToastHost />
      </Router>
    </StrictMode>,
  );
});
