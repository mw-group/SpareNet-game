// The two frames of the site: the player frame (top bar, bottom tabs on phones) and the
// console frame (side menu) shared by the creator studio and the company admin.

import { History, Heart,
  ChevronRight, Compass, Gamepad2, Home, Images, LayoutDashboard, LayoutGrid, Menu, Palette, Search, ShieldCheck, SlidersHorizontal,
  Sparkles, Trophy, Users, Wallet, X, type LucideIcon,
} from 'lucide-react';
import { SITE_NAME, SITE_NAME_PARTS } from './brand';
import { CN, JP, US } from 'country-flag-icons/react/1x1';
import { useEffect, useRef, useState, type FormEvent, type ReactNode } from 'react';
import { AccountMenu, useSession } from './account';
import { api, errorText, useApi } from './api';
import { CATEGORIES, categoryName, usd } from './data';
import { LANGS, useLang, useT, type Key, type Lang } from './i18n';
import { THEME_CHOICE, useSettings, type Theme } from './store/settings';
import { Link, navigate, usePath } from './router';
import { Button, Card, IconButton, cx, inputClass, toast, useScrollLock } from './ui';

// Flags appear only on the language switch.
const FLAGS = { en: US, ja: JP, zh: CN } as const;

/** Round flag of the current language; a click opens the list of languages. */
function LangMenu() {
  const t = useT();
  const { lang, setLang } = useLang();
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const away = (e: PointerEvent) => { if (!box.current?.contains(e.target as Node)) setOpen(false); };
    const key = (e: KeyboardEvent) => { if (e.key === 'Escape') setOpen(false); };
    document.addEventListener('pointerdown', away);
    document.addEventListener('keydown', key);
    return () => { document.removeEventListener('pointerdown', away); document.removeEventListener('keydown', key); };
  }, [open]);
  const Now = FLAGS[lang];
  return (
    <div ref={box} className="relative shrink-0">
      <button type="button" onClick={() => setOpen(!open)} aria-label={t('layouts.language')} title={t('layouts.language')} aria-haspopup="menu" aria-expanded={open}
        className="flex h-10 w-10 items-center justify-center rounded-full">
        <span className="block h-[30px] w-[30px] overflow-hidden rounded-full shadow-[0_0_0_1px_rgba(255,255,255,.18)] transition hover:scale-[1.08]"><Now className="h-full w-full" /></span>
      </button>
      {open && (
        <ul role="menu" className="absolute right-0 top-full z-40 mt-1 min-w-40 rounded-xl border border-line bg-panel p-1 shadow-[0_16px_48px_rgba(0,0,0,.45)]">
          {LANGS.map((l) => {
            const Dot = FLAGS[l.id];
            return (
              <li key={l.id} role="menuitemradio" aria-checked={l.id === lang} onClick={() => { setLang(l.id as Lang); setOpen(false); }}
                className={cx('flex cursor-pointer items-center gap-2.5 rounded-lg px-3 py-2 hover:bg-soft', l.id === lang && 'bg-soft font-medium text-pri')}>
                <span className="block h-5 w-5 shrink-0 overflow-hidden rounded-full shadow-[0_0_0_1px_rgba(255,255,255,.18)]"><Dot className="h-full w-full" /></span>
                {l.label}
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}

// The swatch is what the menu shows; the real colours of each theme live in app.css.
const THEMES: { id: Theme; swatch: string; name: Key }[] = [
  { id: 'dark', swatch: '#0b0c10', name: 'layouts.themeDark' },
  { id: 'light', swatch: '#f5f6fa', name: 'layouts.themeLight' },
  { id: 'red', swatch: '#f2545b', name: 'layouts.themeRed' },
  { id: 'orange', swatch: '#ff8a3d', name: 'layouts.themeOrange' },
  { id: 'yellow', swatch: '#f5c542', name: 'layouts.themeYellow' },
  { id: 'green', swatch: '#34c77b', name: 'layouts.themeGreen' },
  { id: 'blue', swatch: '#4b8dff', name: 'layouts.themeBlue' },
  { id: 'purple', swatch: '#a36bff', name: 'layouts.themePurple' },
  { id: 'pink', swatch: '#ff6fae', name: 'layouts.themePink' },
];

/** Palette button; a click opens the list of themes. The choice is kept on this device. */
function ThemeMenu() {
  const t = useT();
  const theme = useSettings((s) => s.theme);
  const setTheme = useSettings((s) => s.setTheme);
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const away = (e: PointerEvent) => { if (!box.current?.contains(e.target as Node)) setOpen(false); };
    const key = (e: KeyboardEvent) => { if (e.key === 'Escape') setOpen(false); };
    document.addEventListener('pointerdown', away);
    document.addEventListener('keydown', key);
    return () => { document.removeEventListener('pointerdown', away); document.removeEventListener('keydown', key); };
  }, [open]);
  return (
    <div ref={box} className="relative shrink-0">
      <IconButton label={t('layouts.theme')} onClick={() => setOpen(!open)}><Palette size={20} /></IconButton>
      {open && (
        <ul role="menu" className="absolute right-0 top-full z-40 mt-1 min-w-40 rounded-xl border border-line bg-panel p-1 shadow-[0_16px_48px_rgba(0,0,0,.45)]">
          {THEMES.map((x) => (
            <li key={x.id} role="menuitemradio" aria-checked={x.id === theme} onClick={() => { setTheme(x.id); setOpen(false); }}
              className={cx('flex cursor-pointer items-center gap-2.5 rounded-lg px-3 py-2 hover:bg-soft', x.id === theme && 'bg-soft font-medium text-pri')}>
              <span className="block h-5 w-5 shrink-0 rounded-full border border-mute/50" style={{ background: x.swatch }} />
              {t(x.name)}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function Brand({ to, tag }: { to: string; tag?: string }) {
  return (
    <Link to={to} className="flex shrink-0 items-center gap-2 whitespace-nowrap font-semibold tracking-tight">
      <img src="/logo.webp" alt="" width={32} height={32} className="h-8 w-8 rounded-xl" />
      <span className="text-[17px]">{SITE_NAME_PARTS[0]} <span className="text-pri">{SITE_NAME_PARTS[1]}</span></span>
      {tag && <span className="rounded-full bg-soft px-2 py-0.5 text-xs font-medium text-dim">{tag}</span>}
    </Link>
  );
}

function Tools() {
  return (
    <>
      <LangMenu />
      {THEME_CHOICE && <ThemeMenu />}
      <AccountMenu />
    </>
  );
}

// ───────── Player frame ─────────

/** The foot of every player page: what the site is, and a way to each part of it. Only pages that exist are listed. */
function SiteFooter() {
  const t = useT();
  const { me } = useSession();
  const columns: { title: string; links: [to: string, label: string][]; wide?: boolean }[] = [
    { title: t('layouts.create'), links: [
      ['/studio', t('common.studio')],
      ['/studio/games', t('common.myGames')],
      ['/studio/assets', t('layouts.assets')],
      ['/studio/earnings', t('common.earnings')],
    ] },
    { title: t('layouts.play'), links: [
      ['/browse', t('common.allGames')],
      ['/browse?s=new', t('common.newArrivals')],
      ['/rank', t('common.rankings')],
      ['/favorites', t('common.savedGames')],
      ['/history', t('common.playHistory')],
      ['/friends', t('common.friends')],
    ] },
    { title: t('layouts.genres'), wide: true, links: CATEGORIES.map((c) => ['/browse?c=' + c, categoryName(c, t)]) },
  ];
  return (
    // On phones the bottom tabs lie over the page, so the foot ends above them.
    <footer className="mt-6 border-t border-line bg-panel/50 px-4 pb-28 pt-10 md:pb-8 lg:px-8">
      <div className="mx-auto max-w-7xl">
        <div className="grid grid-cols-2 gap-x-6 gap-y-9 md:grid-cols-[minmax(0,2.2fr)_1fr_1fr_1.6fr]">
          <div className="col-span-2 md:col-span-1">
            <Brand to="/" />
            <p className="mt-4 max-w-sm leading-relaxed text-dim">{t('layouts.createPlayAndShare')}</p>
          </div>
          {columns.map((c) => (
            <nav key={c.title} aria-label={c.title} className={cx(c.wide && 'col-span-2 md:col-span-1')}>
              <h2 className="text-[13px] font-semibold tracking-[.12em] text-ink">{c.title}</h2>
              <ul className={cx('mt-4 gap-x-6 gap-y-3', c.wide ? 'grid grid-cols-2' : 'flex flex-col')}>
                {c.links.map(([to, label]) => <li key={to} className="text-dim transition hover:text-ink"><Link to={to}>{label}</Link></li>)}
              </ul>
            </nav>
          ))}
        </div>
        <div className="mt-10 flex flex-wrap items-center justify-between gap-x-6 gap-y-2 border-t border-line pt-6 text-[13px] text-mute">
          <span>© {new Date().getFullYear()} {SITE_NAME}</span>
          <span>{t('layouts.gamesHereAreMade')}</span>
          <span className="flex gap-x-5"><Link to="/terms" className="hover:text-ink">{t('legal.terms')}</Link><Link to="/privacy" className="hover:text-ink">{t('legal.privacy')}</Link></span>
          {me?.role === 'admin' && <Link to="/admin" className="hover:text-ink">{t('common.companyConsole')}</Link>}
        </div>
      </div>
    </footer>
  );
}

/** Every change of page comes in with a short, calm fade and rise. A change of the search part alone does not replay it. */
function PageIn({ children }: { children: ReactNode }) {
  const path = usePath();
  return <div key={path} className="page-in" data-page-in>{children}</div>;
}

export function PlayerShell({ children }: { children: ReactNode }) {
  const t = useT();
  const path = usePath();
  const [query, setQuery] = useState('');
  const tabs: { to: string; label: string; icon: LucideIcon }[] = [
    { to: '/', label: t('common.home'), icon: Home },
    { to: '/browse', label: t('layouts.browse'), icon: Compass },
    { to: '/rank', label: t('layouts.rankings'), icon: Trophy },
    { to: '/favorites', label: t('layouts.favorites'), icon: Heart },
    { to: '/history', label: t('layouts.history'), icon: History },
  ];
  const on = (to: string) => (to === '/' ? path === '/' : path.startsWith(to));
  const search = (e: React.FormEvent) => { e.preventDefault(); navigate('/browse' + (query.trim() ? '?q=' + encodeURIComponent(query.trim()) : '')); };
  return (
    <div className="safe-px flex min-h-full flex-col">
      <header className="safe-pt sticky top-0 z-30 border-b border-line bg-bg/85 backdrop-blur">
        <div className="flex h-16 w-full items-center gap-3 px-4 lg:px-8">
          <Brand to="/" />
          <nav className="ml-4 hidden items-center gap-1 md:flex">
            {tabs.map((x) => (
              <Link key={x.to} to={x.to} className={cx('rounded-full px-3.5 py-2 text-[15px] font-medium transition', on(x.to) ? 'bg-soft text-ink' : 'text-dim hover:text-ink')}>{x.label}</Link>
            ))}
          </nav>
          <form onSubmit={search} className="ml-auto hidden h-10 w-64 items-center gap-2 rounded-full border border-line bg-panel px-3.5 focus-within:border-pri lg:flex">
            <Search size={16} className="text-mute" />
            <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder={t('layouts.searchGames')} className="w-full bg-transparent outline-none placeholder:text-mute" />
          </form>
          <div className="ml-auto flex items-center gap-1 lg:ml-0">
            <Tools />
            {/* Phones have Create in the bottom tabs, so the top bar keeps its room for the account button. */}
          </div>
        </div>
      </header>
      <main className="w-full flex-1 px-4 pb-10 pt-5 lg:px-8"><PageIn>{children}</PageIn></main>
      <SiteFooter />
      {/* Phones get bottom tabs within thumb reach. */}
      <nav className="safe-px safe-pb fixed inset-x-0 bottom-0 z-30 flex border-t border-line bg-bg/95 backdrop-blur md:hidden">
        {[...tabs, { to: '/studio', label: t('layouts.create'), icon: Sparkles }].map((x) => (
          <Link key={x.to} to={x.to} className={cx('flex h-16 flex-1 flex-col items-center justify-center gap-1 text-[11px] font-medium', on(x.to) ? 'text-pri' : 'text-dim')}>
            <x.icon size={22} />{x.label}
          </Link>
        ))}
      </nav>
    </div>
  );
}

// ───────── Console frame ─────────

interface MenuGroup { key: string; icon: LucideIcon; label: string; items: { to: string; label: string; count?: number }[] }

function SideMenu({ id, groups, onPick }: { id: string; groups: MenuGroup[]; onPick?: () => void }) {
  const path = usePath();
  const holds = (g: MenuGroup) => g.items.some((i) => i.to === path);
  const open = useSettings((s) => s.menuOpen);
  const setOpen = useSettings((s) => s.setMenuOpen);
  const name = (g: MenuGroup) => `${id}.${g.key}`;
  // Arriving on a page opens its group, and the group then stays open on other pages too:
  // a group closes only when the person closes it. The store keeps this over a reload.
  const here = groups.find(holds);
  useEffect(() => { if (here) setOpen(name(here), true); }, [id, here?.key]);
  const isOpen = (g: MenuGroup) => open[name(g)] ?? holds(g);
  return (
    <nav className="flex flex-col gap-1 p-3">
      {groups.map((g) => (
        <div key={g.key}>
          <button type="button" aria-expanded={isOpen(g)} data-menu-group={g.key} onClick={() => setOpen(name(g), !isOpen(g))}
            className="flex h-11 w-full items-center gap-3 rounded-xl px-3 text-left font-medium text-dim hover:bg-soft hover:text-ink">
            <g.icon size={20} /><span className="flex-1 truncate">{g.label}</span>
            <ChevronRight size={16} className={cx('text-mute transition', isOpen(g) && 'rotate-90')} />
          </button>
          {isOpen(g) && (
            <div className="mb-1 mt-0.5 flex flex-col gap-0.5">
              {g.items.map((i) => (
                <Link key={i.to} to={i.to} onClick={onPick}
                  className={cx('flex h-10 items-center justify-between rounded-xl pl-11 pr-3', i.to === path ? 'bg-pri text-pri-ink' : 'text-dim hover:bg-soft hover:text-ink')}>
                  <span className="truncate">{i.label}</span>
                  {i.count !== undefined && <span className={cx('num rounded-full px-2 text-xs', i.to === path ? 'bg-white/20' : 'bg-soft')}>{i.count}</span>}
                </Link>
              ))}
            </div>
          )}
        </div>
      ))}
    </nav>
  );
}

function ConsoleShell({ id, tag, home, groups, side, children }: { id: string; tag: string; home: string; groups: MenuGroup[]; side?: ReactNode; children: ReactNode }) {
  const t = useT();
  const path = usePath();
  const [drawer, setDrawer] = useState(false);
  useEffect(() => setDrawer(false), [path]);
  useScrollLock(drawer);
  const crumb = groups.flatMap((g) => g.items.map((i) => ({ g, i }))).find((x) => x.i.to === path);
  return (
    <div className="safe-px flex min-h-full">
      <aside className="sticky top-0 hidden h-screen w-64 shrink-0 flex-col border-r border-line bg-panel lg:flex">
        <div className="flex h-16 items-center px-4"><Brand to={home} tag={tag} /></div>
        <div className="flex-1 overflow-y-auto"><SideMenu id={id} groups={groups} /></div>
        {side && <div className="border-t border-line p-3">{side}</div>}
      </aside>
      {drawer && (
        <div className="fixed inset-0 z-40 lg:hidden">
          <div className="absolute inset-0 bg-black/60" onClick={() => setDrawer(false)} />
          <aside className="safe-pt safe-pb safe-pl absolute inset-y-0 left-0 box-content flex w-72 max-w-[85vw] flex-col border-r border-line bg-panel">
            <div className="flex h-16 items-center justify-between pl-4 pr-2">
              <Brand to={home} tag={tag} />
              <IconButton label={t('common.close')} onClick={() => setDrawer(false)}><X size={20} /></IconButton>
            </div>
            <div className="flex-1 overflow-y-auto"><SideMenu id={id} groups={groups} onPick={() => setDrawer(false)} /></div>
            {side && <div className="border-t border-line p-3">{side}</div>}
          </aside>
        </div>
      )}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="safe-bar sticky top-0 z-30 flex items-center gap-2 border-b border-line bg-bg/85 px-3 backdrop-blur lg:px-6">
          <IconButton label={t('layouts.menu')} className="lg:hidden" onClick={() => setDrawer(true)}><Menu size={20} /></IconButton>
          <div className="min-w-0 truncate text-dim">
            {crumb && <><span className="hidden sm:inline">{crumb.g.label}<span className="mx-2 text-mute">/</span></span><span className="text-ink">{crumb.i.label}</span></>}
          </div>
          <div className="ml-auto flex items-center gap-1">
            <Tools />
            {/* Company accounts have no player pages to go to. */}
            {id !== 'admin' && <Button kind="ghost" onClick={() => navigate('/')}><Home size={17} /><span className="hidden sm:inline">{t('layouts.playerSite')}</span></Button>}
          </div>
        </header>
        <main className="w-full flex-1 px-4 py-6 lg:px-8"><PageIn>{children}</PageIn></main>
      </div>
    </div>
  );
}

/** Lets the page through only for the right kind of account, and says what to do otherwise. */
function Gate({ need, part, children }: { need: 'creator' | 'admin'; part?: string; children: ReactNode }) {
  const t = useT();
  const { me, signIn, reload } = useSession();
  const [code, setCode] = useState('');
  const [busy, setBusy] = useState(false);
  if (me === undefined) return <div className="py-16 text-center text-dim">{t('common.loading')}</div>;
  // A company page opens for a company account whose level covers that part. The studio opens for creators only.
  if (me && need === 'admin' && me.role === 'admin') {
    if (!part || me.parts.includes(part)) return <>{children}</>;
    return <Card className="mx-auto mt-6 max-w-lg p-6 text-center sm:p-8"><h1 className="text-xl font-semibold" data-no-right>{t('staff.notForYourLevel')}</h1><p className="mt-2 text-dim">{t('staff.askASuperAdmin')}</p></Card>;
  }
  if (me && need === 'creator' && me.role === 'creator') return <>{children}</>;

  const redeem = async (e: FormEvent) => {
    e.preventDefault();
    if (!code.trim()) return;
    setBusy(true);
    try {
      await api('/invites/redeem', { code: code.trim() });
      await reload();
      toast(t('layouts.welcomeYour50Of'));
    } catch (err) { toast(errorText(err, t), true); } finally { setBusy(false); }
  };

  return (
    <Card className="mx-auto mt-6 max-w-lg p-6 text-center sm:p-8">
      {!me ? (
        <>
          <h1 className="text-xl font-semibold">{need === 'admin' ? t('layouts.companyStaffOnly') : t('layouts.signInToOpen')}</h1>
          <p className="mt-2 text-dim">{need === 'admin' ? t('layouts.signInWithA') : t('layouts.creatingGamesIsBy')}</p>
          <Button kind="primary" size="lg" className="mt-5" onClick={signIn}>{t('common.signIn')}</Button>
        </>
      ) : need === 'admin' ? (
        <>
          <h1 className="text-xl font-semibold">{t('layouts.companyStaffOnly')}</h1>
          <p className="mt-2 text-dim">{t('layouts.thisAccountCannotOpen')}</p>
          <Button className="mt-5" onClick={() => navigate('/')}>{t('layouts.backToTheGames')}</Button>
        </>
      ) : (
        <form onSubmit={redeem}>
          <h1 className="text-xl font-semibold">{t('layouts.enterYourInvitationCode')}</h1>
          <p className="mt-2 text-dim">{t('layouts.creatingGamesIsBy2')}</p>
          <input value={code} onChange={(e) => setCode(e.target.value)} autoFocus spellCheck={false} placeholder={t('common.invitationCode')} className={cx(inputClass, 'num mt-5 text-center')} />
          <Button kind="primary" size="lg" type="submit" disabled={busy || !code.trim()} className="mt-3 w-full">{t('layouts.joinAsACreator')}</Button>
        </form>
      )}
    </Card>
  );
}

export function StudioShell({ children }: { children: ReactNode }) {
  const t = useT();
  const { me } = useSession();
  const creator = !!me && me.role !== 'player';
  const groups: MenuGroup[] = [
    { key: 'make', icon: Sparkles, label: t('layouts.create'), items: [
      { to: '/studio', label: t('common.newGame') },
      { to: '/studio/games', label: t('common.myGames') },
    ] },
    { key: 'assets', icon: Images, label: t('layouts.assets'), items: [
      { to: '/studio/assets', label: t('common.assetLibrary') },
    ] },
    { key: 'money', icon: Wallet, label: t('common.earnings'), items: [
      { to: '/studio/earnings', label: t('common.creditAndPayouts') },
    ] },
  ];
  const side = creator && (
    <div className="rounded-xl bg-soft p-3">
      <div className="text-xs text-dim">{t('common.creationCredit')}</div>
      <div className="num text-xl font-semibold">{usd(me.creditMicro)}</div>
      <div className="mt-1 text-xs text-mute">{t('layouts.invitedCreatorsStartWith')}</div>
    </div>
  );
  return <ConsoleShell id="studio" tag={t('common.studio')} home="/studio" groups={groups} side={side}><Gate need="creator">{children}</Gate></ConsoleShell>;
}

export function AdminShell({ children }: { children: ReactNode }) {
  const t = useT();
  const { me } = useSession();
  const path = usePath();
  const parts = me?.role === 'admin' ? me.parts : [];
  const overview = useApi<{ review: number; comments: number }>(parts.includes('overview') ? '/admin/overview' : null).data;
  // Each page belongs to one part of the admin. A company account sees the pages of the parts its level may open.
  const all: (Omit<MenuGroup, 'items'> & { items: (MenuGroup['items'][number] & { part: string })[] })[] = [
    { key: 'home', icon: LayoutDashboard, label: t('staff.overview'), items: [
      { to: '/admin', label: t('staff.overview'), part: 'dashboard' },
    ] },
    { key: 'games', icon: LayoutGrid, label: t('layouts.games'), items: [
      { to: '/admin/review', label: t('common.reviewQueue'), count: overview?.review, part: 'games' },
      { to: '/admin/games', label: t('common.allGames'), part: 'games' },
      { to: '/admin/featured', label: t('common.featured'), part: 'featured' },
    ] },
    { key: 'people', icon: Users, label: t('layouts.people'), items: [
      { to: '/admin/users', label: t('staff.users'), part: 'users' },
      { to: '/admin/creators', label: t('common.creatorsAndInvites'), part: 'creators' },
      { to: '/admin/comments', label: t('common.comments'), count: overview?.comments, part: 'comments' },
      { to: '/admin/prompts', label: t('common.prompts'), part: 'prompts' },
    ] },
    { key: 'ops', icon: SlidersHorizontal, label: t('layouts.service'), items: [
      { to: '/admin/jobs', label: t('common.generationJobs'), part: 'jobs' },
      { to: '/admin/vouchers', label: t('common.vouchers'), part: 'vouchers' },
      { to: '/admin/usage', label: t('common.usage'), part: 'usage' },
      { to: '/admin/settings', label: t('common.modelsAndPrices'), part: 'settings' },
    ] },
    { key: 'company', icon: ShieldCheck, label: t('staff.company'), items: [
      { to: '/admin/admins', label: t('staff.admins'), part: 'admins' },
      { to: '/admin/log', label: t('common.log'), part: 'log' },
    ] },
  ];
  const groups: MenuGroup[] = all.map((g) => ({ ...g, items: g.items.filter((i) => parts.includes(i.part)) })).filter((g) => g.items.length);
  const here = all.flatMap((g) => g.items).find((i) => i.to === path || (i.to !== '/admin' && path.startsWith(i.to + '/')));
  const level = me?.role === 'admin' && me.level ? (me.level === 'super' ? t('staff.levelSuper') : me.level === 'ops' ? t('staff.levelOps') : t('staff.levelFinance')) : t('layouts.companyStaffOnly');
  const side = <div className="flex items-center gap-2 px-1 text-[13px] text-dim" data-admin-level={me?.role === 'admin' ? me.level : ''}><ShieldCheck size={16} />{level}</div>;
  return <ConsoleShell id="admin" tag={t('layouts.admin')} home="/admin" groups={groups} side={side}><Gate need="admin" part={here?.part}>{children}</Gate></ConsoleShell>;
}
