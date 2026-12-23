// Finding games: the shelves of the home page, each with a layout of its own, and the search page
// with its filters (words, genre, date, screen, length of a round).

import { ChevronRight, Clock, Heart, Search, SlidersHorizontal, Smartphone, Users, X } from 'lucide-react';
import { useEffect, useMemo, useState, type ReactNode } from 'react';
import { errorText, useApi } from '../api';
import { CATEGORIES, categoryName, day, type Category, type Game } from '../data';
import { compact, useT, type T } from '../i18n';
import { Link } from '../router';
import { Button, Cover, DragRow, Place, Empty, Select, cx, inputClass } from '../ui';
import { GameCard, RatingMark } from './player';

type GameList = { games: Game[] };

function Shelf({ title, sub, to, children }: { title: string; sub?: string; to?: string; children: ReactNode }) {
  const t = useT();
  return (
    <section className="mt-10" data-shelf>
      <div className="mb-3 flex items-end justify-between gap-3">
        <div className="min-w-0">
          <h2 className="text-lg font-semibold">{title}</h2>
          {sub && <p className="mt-0.5 truncate text-[13px] text-dim">{sub}</p>}
        </div>
        {to && <Link to={to} className="flex shrink-0 items-center gap-0.5 text-[13px] text-dim hover:text-ink">{t('See all', 'すべて見る', '查看全部')}<ChevronRight size={15} /></Link>}
      </div>
      {children}
    </section>
  );
}

const minutes = (g: Game, t: T) => t(`${g.minutes} min`, `${g.minutes} 分`, `${g.minutes} 分钟`);

/** Numbered list in columns: the place is the first thing the eye meets. */
function TopList({ games }: { games: Game[] }) {
  const t = useT();
  return (
    <ol className="grid gap-x-6 gap-y-1 md:grid-cols-2 xl:grid-cols-3">
      {games.map((g, i) => (
        <li key={g.id}>
          <Link to={'/g/' + g.id} className="group flex items-center gap-3 rounded-2xl p-2 transition hover:bg-soft">
            <Place n={i + 1} size={56} className="shrink-0 text-3xl font-bold italic leading-none" />
            <Cover id={g.id} colors={g.cover} title="" className="h-20 w-32 shrink-0 rounded-xl lg:h-36 lg:w-56 xl:h-48 xl:w-72 xl:rounded-2xl" />
            <span className="min-w-0 flex-1">
              <span className="block truncate font-semibold group-hover:text-pri">{g.title}</span>
              <span className="block truncate text-[13px] text-dim">{categoryName(g.category, t)} · {g.creator}</span>
              {g.blurb && <span className="mt-1 line-clamp-2 text-[13px] leading-snug text-dim lg:line-clamp-3" data-top-blurb>{g.blurb}</span>}
              <span className="num mt-1 flex items-center gap-3 text-[12px] text-mute"><span className="flex items-center gap-1"><Users size={12} />{compact(g.plays)}</span><span className="flex items-center gap-1"><Heart size={12} />{compact(g.likes)}</span></span>
            </span>
          </Link>
        </li>
      ))}
    </ol>
  );
}

/** Wide cards in a strip that scrolls sideways: the picture fills the card, the words lie on it. */
function WideStrip({ games }: { games: Game[] }) {
  const t = useT();
  return (
    <DragRow className="row-scroll -mx-4 flex snap-x gap-4 overflow-x-auto scroll-px-4 px-4 pb-1 lg:-mx-8 lg:scroll-px-8 lg:px-8">
      {games.map((g) => (
        <Link key={g.id} to={'/g/' + g.id} className="group relative block w-[78vw] max-w-[440px] shrink-0 snap-start overflow-hidden rounded-3xl border border-line transition hover:border-pri sm:w-[420px]">
          <Cover id={g.id} colors={g.cover} title="" className="aspect-[16/9] w-full transition duration-300 group-hover:scale-[1.03]" />
          <RatingMark game={g} className="absolute right-2 top-2" />
          <div className="absolute inset-0 bg-gradient-to-t from-black/85 via-black/25 to-transparent" />
          <div className="absolute inset-x-0 bottom-0 p-4 text-white">
            <div className="flex items-center gap-2 text-[12px] text-white/80"><span className="rounded-full bg-white/15 px-2 py-0.5 backdrop-blur-sm">{categoryName(g.category, t)}</span><span className="num">{day(g.created)}</span></div>
            <div className="mt-1.5 truncate text-xl font-semibold">{g.title}</div>
            <p className="mt-0.5 line-clamp-1 text-[13px] text-white/80">{g.blurb}</p>
          </div>
        </Link>
      ))}
    </DragRow>
  );
}

/** One large card and up to eight small ones beside it, two rows high. Kept low: it is one shelf among many. */
function Mosaic({ games }: { games: Game[] }) {
  const t = useT();
  const [lead, ...rest] = games;
  const tile = (g: Game, big: boolean, late = false) => (
    <Link key={g.id} to={'/g/' + g.id} className={cx('group relative block overflow-hidden rounded-2xl border border-line transition hover:border-pri', big && 'col-span-2 row-span-2', late && 'hidden xl:block')}>
      <Cover id={g.id} colors={g.cover} title="" className={cx('h-full w-full transition duration-300 group-hover:scale-[1.03]', big ? 'min-h-[180px]' : 'aspect-[16/10]')} />
      <RatingMark game={g} className="absolute right-2 top-2" />
      <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-transparent to-transparent" />
      <div className={cx('absolute inset-x-0 bottom-0 text-white', big ? 'p-4' : 'p-2.5')}>
        <div className={cx('truncate font-semibold', big ? 'text-xl' : 'text-[14px]')}>{g.title}</div>
        {big && <p className="mt-1 line-clamp-2 max-w-md text-[14px] text-white/80">{g.blurb}</p>}
        <div className="num mt-1 flex items-center gap-3 text-[12px] text-white/75"><span className="flex items-center gap-1"><Clock size={12} />{minutes(g, t)}</span><span className="flex items-center gap-1"><Users size={12} />{compact(g.plays)}</span></div>
      </div>
    </Link>
  );
  // Four columns hold the large card and four small ones; six columns (wide screens) hold eight small ones.
  return <div data-mosaic-grid className="grid grid-cols-2 gap-3 lg:grid-cols-4 xl:grid-cols-6">{tile(lead, true)}{rest.slice(0, 8).map((g, i) => tile(g, false, i >= 4))}</div>;
}

/** Small tiles for a quick choice: picture, name and one fact. */
function Tiles({ games, fact }: { games: Game[]; fact: (g: Game) => ReactNode }) {
  return (
    <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3 2xl:grid-cols-4">
      {games.map((g) => (
        <Link key={g.id} to={'/g/' + g.id} className="group flex items-center gap-3 rounded-2xl border border-line bg-card p-2 transition hover:border-pri">
          <Cover id={g.id} colors={g.cover} title="" className="h-14 w-14 shrink-0 rounded-xl" />
          <span className="min-w-0 flex-1"><span className="block truncate font-medium group-hover:text-pri">{g.title}</span><span className="block truncate text-[13px] text-dim">{g.blurb}</span></span>
          <span className="num flex shrink-0 items-center gap-1 rounded-full bg-soft px-2.5 py-1 text-[12px] text-dim">{fact(g)}</span>
        </Link>
      ))}
    </div>
  );
}

/** Upright posters in a strip that scrolls sideways. */
function Posters({ games }: { games: Game[] }) {
  const t = useT();
  return (
    <DragRow className="row-scroll -mx-4 flex snap-x gap-3 overflow-x-auto scroll-px-4 px-4 pb-1 lg:-mx-8 lg:scroll-px-8 lg:px-8">
      {games.map((g) => (
        <Link key={g.id} to={'/g/' + g.id} className="group relative block w-36 shrink-0 snap-start overflow-hidden rounded-2xl border border-line transition hover:border-pri sm:w-44">
          <Cover id={g.id} colors={g.cover} title="" className="aspect-[3/4] w-full transition duration-300 group-hover:scale-[1.04]" />
          <RatingMark game={g} className="absolute right-2 top-2" />
          <div className="absolute inset-0 bg-gradient-to-t from-black/85 via-transparent to-transparent" />
          <div className="absolute inset-x-0 bottom-0 p-3 text-white"><div className="truncate text-[15px] font-semibold">{g.title}</div><div className="truncate text-[12px] text-white/75">{categoryName(g.category, t)}</div></div>
        </Link>
      ))}
    </DragRow>
  );
}

/** Everything below the editors' picks on the home page. All of it comes from the listed games; nothing is made up. */
export function HomeShelves() {
  const t = useT();
  const list = useApi<GameList>('/games?sort=popular&limit=100');
  const games = list.data?.games ?? [];
  const by = useMemo(() => {
    const fresh = [...games].sort((a, b) => b.created.localeCompare(a.created));
    const liked = games.filter((g) => g.likes > 0).sort((a, b) => b.likes - a.likes);
    const quick = games.filter((g) => g.minutes <= 3);
    const upright = games.filter((g) => g.orientation === 'portrait');
    // Genres with the most games first; a genre needs three games to fill a shelf.
    const genres = CATEGORIES.map((c) => ({ c, games: games.filter((g) => g.category === c) })).filter((x) => x.games.length >= 3).sort((a, b) => b.games.length - a.games.length);
    const together = games.filter((g) => g.players >= 2);
    return { fresh, liked, quick, upright, genres, together };
  }, [list.data]);
  if (!list.data) return list.error ? <Empty>{errorText(list.error, t)}</Empty> : <div className="py-10 text-center text-dim">{t('Loading…', '読み込み中…', '加载中…')}</div>;
  if (!games.length) return <Empty>{t('No games are listed yet.', 'まだゲームが公開されていません。', '还没有上架的游戏。')}</Empty>;
  return (
    <>
      <Shelf title={t('Popular now', 'いま人気', '当前热门')} sub={t('By number of plays', 'プレイ数の多い順', '按游玩次数排序')} to="/rank"><TopList games={games.slice(0, 9)} /></Shelf>
      <Shelf title={t('New arrivals', '新着', '最新上架')} to="/browse?s=new"><WideStrip games={by.fresh.slice(0, 8)} /></Shelf>
      {by.liked.length >= 3 && <Shelf title={t('Most liked', 'いいねの多いゲーム', '最多点赞')} to="/browse?s=liked"><div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6">{by.liked.slice(0, 6).map((g) => <GameCard key={g.id} game={g} />)}</div></Shelf>}
      <Shelf title={t('Play together', 'いっしょに遊ぶ', '多人同时游戏')} sub={t('Games for two or more people at the same time', '2 人以上で同時に遊べるゲーム', '两个人以上可以同时玩的游戏')} to={by.together.length ? '/browse?p=2' : undefined}>
        {by.together.length
          ? <Posters games={by.together.slice(0, 12)} />
          : <div data-together-empty className="flex items-center gap-3 rounded-3xl border border-dashed border-line bg-card px-5 py-8 text-dim"><Users size={22} className="shrink-0 text-pri" />{t('The first games for two players are being made. They will appear here.', '2 人で遊べる最初のゲームを制作中です。できあがるとここに並びます。', '第一批双人游戏正在制作中，做好后会出现在这里。')}</div>}
      </Shelf>
      {by.quick.length >= 3 && <Shelf title={t('A quick round', 'さくっと一回', '来一局快的')} sub={t('One round takes three minutes or less', '1 回 3 分以内', '一局不超过 3 分钟')} to="/browse?len=short"><Tiles games={by.quick.slice(0, 8)} fact={(g) => <><Clock size={12} />{minutes(g, t)}</>} /></Shelf>}
      {by.upright.length >= 3 && <Shelf title={t('One hand, upright', '片手でたて持ち', '竖屏单手玩')} sub={t('Made for a phone held upright', 'スマホをたてに持って遊ぶゲーム', '适合竖着拿手机玩')} to="/browse?o=portrait"><Mosaic games={by.upright} /></Shelf>}
      {by.genres.slice(0, 4).map((x) => (
        <Shelf key={x.c} title={categoryName(x.c, t)} to={'/browse?c=' + x.c}>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6">{x.games.slice(0, 6).map((g) => <GameCard key={g.id} game={g} />)}</div>
        </Shelf>
      ))}
    </>
  );
}

// ───────── Search ─────────

const DAYS = ['7', '30', '90', '365'];
const LENGTHS: Record<string, string> = { short: 'max_minutes=3', medium: 'min_minutes=4&max_minutes=10', long: 'min_minutes=11' };
const SORTS = ['popular', 'new', 'liked', 'short', 'name'];

interface Filters { rating: string; players: string; q: string; cats: Category[]; days: string; screen: string; length: string; sort: string }

function readFilters(): Filters {
  const p = new URLSearchParams(location.search);
  const pick = (key: string, allowed: string[]) => (allowed.includes(p.get(key) ?? '') ? p.get(key)! : '');
  return {
    q: (p.get('q') ?? '').trim().slice(0, 60),
    cats: (p.get('c') ?? '').split(',').filter((c): c is Category => CATEGORIES.includes(c as Category)),
    rating: pick('r', ['all', '12', '15']), players: pick('p', ['2']), days: pick('d', DAYS), screen: pick('o', ['portrait', 'landscape']), length: pick('len', Object.keys(LENGTHS)), sort: pick('s', SORTS) || 'popular',
  };
}

/** The filters as the page's own address, so that a search can be linked and the back button works. */
function address(f: Filters): string {
  const p = new URLSearchParams();
  if (f.q) p.set('q', f.q);
  if (f.cats.length) p.set('c', f.cats.join(','));
  if (f.days) p.set('d', f.days);
  if (f.screen) p.set('o', f.screen);
  if (f.players) p.set('p', f.players);
  if (f.rating) p.set('r', f.rating);
  if (f.length) p.set('len', f.length);
  if (f.sort !== 'popular') p.set('s', f.sort);
  const text = p.toString();
  return '/browse' + (text ? '?' + text : '');
}

export function SearchPage() {
  const t = useT();
  const [f, setF] = useState<Filters>(readFilters);
  const [words, setWords] = useState(f.q);
  const [open, setOpen] = useState(false);
  const set = (change: Partial<Filters>) => setF((old) => ({ ...old, ...change }));
  // Typing searches by itself after a short rest of the fingers.
  useEffect(() => {
    const id = setTimeout(() => { if (words.trim() !== f.q) set({ q: words.trim().slice(0, 60) }); }, 350);
    return () => clearTimeout(id);
  }, [words]);
  useEffect(() => { const to = address(f); if (to !== location.pathname + location.search) history.replaceState(null, '', to); }, [f]);

  const ask = new URLSearchParams({ sort: f.sort, limit: '100' });
  if (f.q) ask.set('q', f.q);
  if (f.cats.length) ask.set('category', f.cats.join(','));
  if (f.days) ask.set('days', f.days);
  if (f.screen) ask.set('orientation', f.screen);
  if (f.players) ask.set('players', f.players);
  if (f.rating) ask.set('rating', f.rating);
  const list = useApi<GameList>('/games?' + ask + (f.length ? '&' + LENGTHS[f.length] : ''));
  const games = list.data?.games ?? [];
  const active = (f.q ? 1 : 0) + f.cats.length + (f.days ? 1 : 0) + (f.screen ? 1 : 0) + (f.length ? 1 : 0) + (f.players ? 1 : 0) + (f.rating ? 1 : 0);
  const clear = () => { setWords(''); setF({ rating: '', players: '', q: '', cats: [], days: '', screen: '', length: '', sort: f.sort }); };
  const toggle = (c: Category) => set({ cats: f.cats.includes(c) ? f.cats.filter((x) => x !== c) : [...f.cats, c] });
  const label = 'mb-1.5 block text-[13px] font-medium text-dim';
  const chip = (on: boolean) => cx('rounded-full border px-3 py-1.5 text-[13px] transition', on ? 'border-pri bg-pri text-pri-ink' : 'border-line bg-card text-dim hover:text-ink');

  const panel = (
    <div className="space-y-5">
      <div>
        <span className={label}>{t('Genre', 'ジャンル', '游戏类型')}</span>
        <div className="flex flex-wrap gap-1.5">
          {CATEGORIES.map((c) => <button key={c} type="button" aria-pressed={f.cats.includes(c)} onClick={() => toggle(c)} className={chip(f.cats.includes(c))}>{categoryName(c, t)}</button>)}
        </div>
      </div>
      <div>
        <span className={label}>{t('Published', '公開日', '发布日期')}</span>
        <Select value={f.days} onChange={(v) => set({ days: v })} options={[
          { value: '', label: t('Any time', '指定なし', '不限') },
          { value: '7', label: t('Last 7 days', '過去 7 日', '最近 7 天') },
          { value: '30', label: t('Last 30 days', '過去 30 日', '最近 30 天') },
          { value: '90', label: t('Last 3 months', '過去 3 か月', '最近 3 个月') },
          { value: '365', label: t('Last year', '過去 1 年', '最近 1 年') },
        ]} />
      </div>
      <div>
        <span className={label}>{t('Screen', '画面の向き', '屏幕方向')}</span>
        <div className="flex flex-wrap gap-1.5">
          {([['', t('Any', '指定なし', '不限')], ['portrait', t('Upright', 'たて', '竖屏')], ['landscape', t('Wide', 'よこ', '横屏')]] as const).map(([v, text]) => (
            <button key={v} type="button" aria-pressed={f.screen === v} onClick={() => set({ screen: v })} className={chip(f.screen === v)}>{v === 'portrait' && <Smartphone size={13} className="mr-1 inline" />}{text}</button>
          ))}
        </div>
      </div>
      <div>
        <span className={label}>{t('Players', '人数', '人数')}</span>
        <div className="flex flex-wrap gap-1.5">
          {([['', t('Any', '指定なし', '不限')], ['2', t('Two or more', '2 人以上', '两人以上')]] as const).map(([v, text]) => (
            <button key={v} type="button" aria-pressed={f.players === v} onClick={() => set({ players: v })} className={chip(f.players === v)}>{text}</button>
          ))}
        </div>
      </div>
      <div>
        <span className={label}>{t('Age rating', '年齢区分', '年龄分级')}</span>
        <div className="flex flex-wrap gap-1.5">
          {([['', t('Any', '指定なし', '不限')], ['all', t('All ages only', '全年齢のみ', '只看全年龄')], ['12', t('Up to 12+', '12+ まで', '12+ 及以下')], ['15', t('Up to 15+', '15+ まで', '15+ 及以下')]] as const).map(([v, text]) => (
            <button key={v} type="button" aria-pressed={f.rating === v} onClick={() => set({ rating: v })} className={chip(f.rating === v)}>{text}</button>
          ))}
        </div>
      </div>
      <div>
        <span className={label}>{t('Length of a round', '1 回の長さ', '一局时长')}</span>
        <div className="flex flex-wrap gap-1.5">
          {([['', t('Any', '指定なし', '不限')], ['short', t('Up to 3 min', '3 分まで', '3 分钟以内')], ['medium', t('4 to 10 min', '4〜10 分', '4 到 10 分钟')], ['long', t('Over 10 min', '10 分より長い', '10 分钟以上')]] as const).map(([v, text]) => (
            <button key={v} type="button" aria-pressed={f.length === v} onClick={() => set({ length: v })} className={chip(f.length === v)}>{text}</button>
          ))}
        </div>
      </div>
      {active > 0 && <Button kind="ghost" onClick={clear}><X size={16} />{t('Clear all filters', '条件をすべて解除', '清除全部条件')}</Button>}
    </div>
  );

  return (
    <>
      <h1 className="text-2xl font-semibold tracking-tight">{t('Find a game', 'ゲームをさがす', '找游戏')}</h1>
      <div className="mt-4 flex flex-wrap items-center gap-2">
        <form onSubmit={(e) => { e.preventDefault(); set({ q: words.trim().slice(0, 60) }); }} className="relative min-w-0 flex-1 basis-64">
          <Search size={17} className="pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2 text-mute" />
          <input value={words} onChange={(e) => setWords(e.target.value)} maxLength={60} data-search-words
            placeholder={t('Name, description or creator', 'タイトル、説明、作者名', '游戏名、简介或作者')} className={cx(inputClass, 'h-11 rounded-full pl-10 pr-10')} />
          {words && <button type="button" aria-label={t('Clear', 'クリア', '清除')} onClick={() => setWords('')} className="absolute right-2 top-1/2 flex h-8 w-8 -translate-y-1/2 items-center justify-center rounded-full text-dim hover:bg-soft hover:text-ink"><X size={16} /></button>}
        </form>
        <Select value={f.sort} onChange={(v) => set({ sort: v })} label={t('Sort', '並び順', '排序')} className="w-48" options={[
          { value: 'popular', label: t('Most played', 'プレイ数', '最多人玩') },
          { value: 'new', label: t('Newest', '新着順', '最新发布') },
          { value: 'liked', label: t('Most liked', 'いいね数', '最多点赞') },
          { value: 'short', label: t('Shortest round first', '短い順', '时长从短到长') },
          { value: 'name', label: t('Name', '名前順', '按名称') },
        ]} />
        <Button className="lg:hidden" kind={open || active ? 'primary' : 'soft'} onClick={() => setOpen(!open)}><SlidersHorizontal size={16} />{t('Filters', '絞り込み', '筛选')}{active > 0 && <span className="num">{active}</span>}</Button>
      </div>
      <div className="mt-5 grid gap-6 lg:grid-cols-[260px_minmax(0,1fr)]">
        <aside className={cx('rounded-2xl border border-line bg-card p-4 lg:sticky lg:top-20 lg:block lg:self-start', !open && 'hidden')} data-filters>{panel}</aside>
        <div className="min-w-0">
          <div className="mb-3 text-[14px] text-dim" data-result-count>
            {list.data ? t(`${games.length} ${games.length === 1 ? 'game' : 'games'}`, `${games.length} 件`, `共 ${games.length} 个游戏`) : list.error ? '' : t('Searching…', '検索中…', '搜索中…')}
          </div>
          {list.error ? <Empty>{errorText(list.error, t)}</Empty>
            : list.data && !games.length ? (
              <Empty>
                <p>{t('No game matches these filters.', 'この条件に合うゲームはありません。', '没有符合这些条件的游戏。')}</p>
                {active > 0 && <Button className="mt-4" onClick={clear}>{t('Clear all filters', '条件をすべて解除', '清除全部条件')}</Button>}
              </Empty>
            ) : <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 xl:grid-cols-4 2xl:grid-cols-6">{games.map((g) => <GameCard key={g.id} game={g} />)}</div>}
        </div>
      </div>
    </>
  );
}
