// Player site: home, browse, rankings and the game page.

import {
  ChevronLeft, ChevronRight, Clock, Flag, GitFork, Heart, Maximize, Minimize, Play, RotateCcw, Share2, SlidersHorizontal, Star, Trophy, Users,
} from 'lucide-react';
import { useEffect, useMemo, useRef, useState } from 'react';
import { CATEGORIES, GAMES, LEADERBOARD, categoryName, gameById, type Category, type Game } from '../data';
import { compact, useT } from '../i18n';
import { Link, navigate } from '../router';
import { Button, Card, Cover, Empty, IconButton, Modal, Pill, Select, cx, toast } from '../ui';

function GameCard({ game, rank }: { game: Game; rank?: number }) {
  const t = useT();
  const card = useRef<HTMLDivElement>(null);
  // With a mouse the card leans toward the pointer and lifts off the page. Touch gets no tilt.
  const lean = (e: React.PointerEvent) => {
    const el = card.current;
    if (!el || e.pointerType !== 'mouse' || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const r = el.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width - 0.5;
    const y = (e.clientY - r.top) / r.height - 0.5;
    el.style.transform = `perspective(900px) rotateX(${(-y * 9).toFixed(2)}deg) rotateY(${(x * 11).toFixed(2)}deg) scale(1.05)`;
    el.style.setProperty('--shine-x', `${((x + 0.5) * 100).toFixed(1)}%`);
    el.style.setProperty('--shine-y', `${((y + 0.5) * 100).toFixed(1)}%`);
  };
  const rest = () => { if (card.current) card.current.style.transform = ''; };
  const share = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    navigator.clipboard?.writeText(location.origin + '/g/' + game.id).catch(() => {});
    toast(t('Link copied', 'リンクをコピーしました', '链接已复制'));
  };
  return (
    <Link to={'/g/' + game.id} className="group relative block min-w-0 hover:z-10">
      <div ref={card} onPointerMove={lean} onPointerLeave={rest}
        className="relative rounded-3xl border border-line bg-panel p-1.5 transition-[transform,box-shadow,border-color] duration-200 ease-out will-change-transform group-hover:border-pri group-hover:shadow-[0_0_0_2px_var(--pri),0_24px_60px_-12px_color-mix(in_srgb,var(--pri)_55%,transparent)]">
        <div className="relative overflow-hidden rounded-[18px]">
          <Cover colors={game.cover} title="" className="aspect-[5/4] w-full" />
          {/* A soft highlight that follows the pointer. */}
          <div className="pointer-events-none absolute inset-0 opacity-0 transition-opacity duration-200 group-hover:opacity-100"
            style={{ background: 'radial-gradient(45% 45% at var(--shine-x, 50%) var(--shine-y, 50%), rgba(255,255,255,.22), transparent 70%)' }} />
          {rank !== undefined && <span className="num absolute left-2 top-2 inline-flex h-7 min-w-7 items-center justify-center rounded-full bg-black/60 px-2 text-sm font-semibold text-white">{rank}</span>}
          <button type="button" onClick={share} aria-label={t('Share', 'シェア', '分享')} title={t('Share', 'シェア', '分享')}
            className="absolute right-2 top-2 hidden h-9 w-9 items-center justify-center rounded-full bg-black/60 text-white hover:bg-black/80 group-hover:inline-flex"><Share2 size={17} /></button>
          <span className="absolute bottom-2 left-2 inline-flex max-w-[calc(100%-1rem)] items-center gap-1.5 truncate rounded-full bg-black/55 px-2.5 py-1 text-xs text-white/90 backdrop-blur-sm">{categoryName(game.category, t)}</span>
        </div>
        <div className="px-2 pb-2 pt-2.5">
          <div className="truncate font-semibold">{game.title}</div>
          <p className="mt-0.5 line-clamp-2 min-h-[2.6em] text-[13px] leading-[1.3] text-dim">{game.blurb}</p>
          <div className="mt-2 flex items-center justify-between gap-2 text-[13px] text-dim">
            <span className="truncate rounded-full bg-soft px-2 py-0.5">{game.creator}</span>
            <span className="num flex shrink-0 items-center gap-2.5"><span className="flex items-center gap-1"><Users size={13} />{compact(game.plays)}</span><span className="flex items-center gap-1"><Heart size={13} />{compact(game.likes)}</span></span>
          </div>
        </div>
      </div>
    </Link>
  );
}

function Row({ title, to, games }: { title: string; to: string; games: Game[] }) {
  const t = useT();
  return (
    <section className="mt-8">
      <div className="mb-3 flex items-center justify-between">
        <h2 className="text-lg font-semibold">{title}</h2>
        <Link to={to} className="flex items-center gap-0.5 text-[13px] text-dim hover:text-ink">{t('See all', 'すべて見る', '查看全部')}<ChevronRight size={15} /></Link>
      </div>
      {/* Phones scroll the row sideways; wider screens show a grid. */}
      <div className="row-scroll -mx-4 flex gap-3 overflow-x-auto px-4 sm:mx-0 sm:grid sm:grid-cols-3 sm:overflow-visible sm:px-0 lg:grid-cols-4 xl:grid-cols-6 2xl:grid-cols-8">
        {games.map((x) => <div key={x.id} className="w-40 shrink-0 sm:w-auto"><GameCard game={x} /></div>)}
      </div>
    </section>
  );
}

/** Editors' picks as a row of cards that scrolls sideways. The nearer a card is to the middle, the larger it is. */
function FeaturedRow({ games }: { games: Game[] }) {
  const t = useT();
  const row = useRef<HTMLDivElement>(null);
  const n = games.length;
  // The list is laid out three times so there is always a neighbour on both sides; the row quietly
  // jumps back to the middle copy whenever it comes to rest in an outer one.
  const cards = useMemo(() => [...games, ...games, ...games], [games]);
  const [at, setAt] = useState(n);
  const rest = useRef(0);

  // Size and brightness follow the scroll position continuously.
  const shape = () => {
    const el = row.current;
    if (!el) return;
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const mid = el.scrollLeft + el.clientWidth / 2;
    let best = 0, bestGap = Infinity;
    el.querySelectorAll<HTMLElement>('[data-card]').forEach((card, i) => {
      const gap = Math.abs(card.offsetLeft + card.offsetWidth / 2 - mid);
      const near = Math.max(0, 1 - gap / (card.offsetWidth * 1.7));
      card.style.transform = still ? '' : `scale(${(0.62 + 0.38 * near).toFixed(3)})`;
      card.style.opacity = (0.3 + 0.7 * near * near).toFixed(3);
      card.style.zIndex = String(Math.round(near * 10));
      if (gap < bestGap) { bestGap = gap; best = i; }
    });
    setAt(best);
    window.clearTimeout(rest.current);
    rest.current = window.setTimeout(() => { if (best < n || best >= 2 * n) go(n + (best % n), false); }, 160);
  };
  const go = (i: number, smooth = true) => {
    const el = row.current;
    const card = el?.querySelectorAll<HTMLElement>('[data-card]')[i];
    if (!el || !card) return;
    const left = card.offsetLeft + card.offsetWidth / 2 - el.clientWidth / 2;
    if (smooth) el.scrollTo({ left, behavior: 'smooth' });
    else { el.style.scrollSnapType = 'none'; el.scrollLeft = left; el.style.scrollSnapType = ''; }
  };
  useEffect(() => {
    go(n, false);
    shape();
    window.addEventListener('resize', shape);
    return () => { window.removeEventListener('resize', shape); window.clearTimeout(rest.current); };
  }, [n]);

  return (
    <section className="relative -mx-4 lg:-mx-8" aria-label={t("Editors' picks", '編集部おすすめ', '编辑推荐')}>
      <div ref={row} onScroll={shape} tabIndex={0}
        onKeyDown={(e) => { if (e.key === 'ArrowRight') { e.preventDefault(); go(at + 1); } else if (e.key === 'ArrowLeft') { e.preventDefault(); go(at - 1); } }}
        className="row-scroll flex snap-x snap-mandatory items-center overflow-x-auto py-3 outline-none">
        {/* Spacers let the first and the last card reach the middle. */}
        <div className="w-[calc(50%-min(41vw,380px))] shrink-0" />
        {cards.map((x, i) => (
          <div key={i} data-card className="relative -mx-[min(4vw,40px)] w-[min(82vw,760px)] shrink-0 snap-center will-change-transform">
            <a href={'/g/' + x.id}
              onClick={(e) => {
                // A card at the side comes to the middle first; the middle card opens the game.
                if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
                e.preventDefault();
                if (i === at) navigate('/g/' + x.id); else go(i);
              }}
              className={cx('relative block overflow-hidden rounded-3xl border transition-[border-color,box-shadow] duration-200', i === at ? 'border-pri shadow-[0_24px_70px_-18px_color-mix(in_srgb,var(--pri)_60%,transparent)]' : 'border-line')}>
              <Cover colors={x.cover} title="" className="aspect-[16/10] w-full sm:aspect-[16/8]" />
              <div className="absolute inset-0 bg-gradient-to-t from-black/75 via-black/10 to-transparent" />
              <div className="absolute inset-x-0 bottom-0 p-4 sm:p-7">
                <Pill tone="pri"><Star size={12} />{t("Editors' pick", '編集部おすすめ', '编辑推荐')}</Pill>
                <h2 className="mt-2 truncate text-2xl font-semibold tracking-tight text-white sm:text-4xl">{x.title}</h2>
                <p className="mt-1 line-clamp-2 max-w-xl text-sm text-white/80 sm:text-base">{x.blurb}</p>
                <span className={cx('mt-3 inline-flex h-11 items-center gap-2 rounded-full bg-pri px-5 font-medium text-pri-ink transition-opacity', i === at ? 'opacity-100' : 'opacity-0')}><Play size={17} />{t('Play now', '今すぐプレイ', '立即开玩')}</span>
              </div>
            </a>
          </div>
        ))}
        <div className="w-[calc(50%-min(41vw,380px))] shrink-0" />
      </div>
      <div className="pointer-events-none absolute inset-y-0 left-3 right-3 z-20 hidden items-center justify-between sm:flex">
        <IconButton label={t('Previous', '前へ', '上一个')} className="pointer-events-auto bg-black/55 text-white hover:bg-black/75" onClick={() => go(at - 1)}><ChevronLeft size={22} /></IconButton>
        <IconButton label={t('Next', '次へ', '下一个')} className="pointer-events-auto bg-black/55 text-white hover:bg-black/75" onClick={() => go(at + 1)}><ChevronRight size={22} /></IconButton>
      </div>
      <div className="mt-1 flex justify-center gap-1.5">
        {games.map((x, i) => (
          <button key={x.id} type="button" aria-label={x.title} onClick={() => go(n + i)} className={cx('h-1.5 rounded-full transition-all', i === at % n ? 'w-6 bg-pri' : 'w-1.5 bg-line hover:bg-mute')} />
        ))}
      </div>
    </section>
  );
}

export function HomePage() {
  const t = useT();
  const featured = GAMES.filter((x) => x.featured);
  const popular = [...GAMES].sort((a, b) => b.plays - a.plays).slice(0, 6);
  const fresh = [...GAMES].sort((a, b) => b.created.localeCompare(a.created)).slice(0, 6);
  return (
    <>
      <FeaturedRow games={featured} />

      <section className="row-scroll -mx-4 mt-6 flex gap-2 overflow-x-auto px-4 sm:mx-0 sm:flex-wrap sm:px-0">
        {CATEGORIES.map((c) => (
          <Link key={c} to={'/browse?c=' + c} className="shrink-0 rounded-full border border-line bg-card px-4 py-2 text-[14px] text-dim transition hover:border-pri hover:text-ink">{categoryName(c, t)}</Link>
        ))}
      </section>

      <Row title={t('Popular now', 'いま人気', '当前热门')} to="/rank" games={popular} />
      <Row title={t('New arrivals', '新着', '最新上架')} to="/browse?s=new" games={fresh} />

      <section className="mt-10 overflow-hidden rounded-3xl border border-line bg-card">
        <div className="flex flex-col items-start gap-4 p-6 sm:flex-row sm:items-center sm:justify-between sm:p-8">
          <div>
            <h2 className="text-xl font-semibold">{t('Make your own game from one sentence', '一文からあなたのゲームをつくる', '用一句话做出你自己的游戏')}</h2>
            <p className="mt-1 text-dim">{t('The game you make is yours. Creators keep 85% of what it earns.', 'つくったゲームはあなたのもの。収益の 85% が作者に入ります。', '你做的游戏版权归你。收益的 85% 归创作者。')}</p>
          </div>
          <Button kind="primary" size="lg" onClick={() => navigate('/studio')}>{t('Open the studio', 'スタジオを開く', '打开创作台')}</Button>
        </div>
      </section>
    </>
  );
}

export function BrowsePage() {
  const t = useT();
  const params = new URLSearchParams(location.search);
  const [cat, setCat] = useState<Category | 'all'>((params.get('c') as Category) ?? 'all');
  const [sort, setSort] = useState(params.get('s') ?? 'popular');
  const query = (params.get('q') ?? '').toLowerCase();
  const list = useMemo(() => {
    const rows = GAMES.filter((x) => (cat === 'all' || x.category === cat) && (!query || (x.title + ' ' + x.blurb).toLowerCase().includes(query)));
    if (sort === 'new') rows.sort((a, b) => b.created.localeCompare(a.created));
    else if (sort === 'rating') rows.sort((a, b) => b.rating - a.rating);
    else rows.sort((a, b) => b.plays - a.plays);
    return rows;
  }, [cat, sort, query]);
  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold tracking-tight">{query ? t(`Results for "${query}"`, `「${query}」の検索結果`, `“${query}”的搜索结果`) : t('Browse games', 'ゲームをさがす', '游戏分类')}</h1>
        <Select value={sort} onChange={setSort} label={t('Sort', '並び順', '排序')} className="w-52" options={[
          { value: 'popular', label: t('Most played', 'プレイ数', '最多人玩') },
          { value: 'new', label: t('Newest', '新着順', '最新') },
          { value: 'rating', label: t('Top rated', '評価順', '评分最高') },
        ]} />
      </div>
      <div className="row-scroll -mx-4 mt-4 flex gap-2 overflow-x-auto px-4 sm:mx-0 sm:flex-wrap sm:px-0">
        {(['all', ...CATEGORIES] as const).map((c) => (
          <button key={c} type="button" onClick={() => setCat(c)}
            className={cx('shrink-0 rounded-full border px-4 py-2 text-[14px] transition', c === cat ? 'border-pri bg-pri text-pri-ink' : 'border-line bg-card text-dim hover:text-ink')}>
            {c === 'all' ? t('All', 'すべて', '全部') : categoryName(c, t)}
          </button>
        ))}
      </div>
      {list.length
        ? <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 2xl:grid-cols-7">{list.map((x) => <GameCard key={x.id} game={x} />)}</div>
        : <div className="mt-5"><Empty>{t('No games match yet.', '該当するゲームはまだありません。', '还没有符合条件的游戏。')}</Empty></div>}
    </>
  );
}

export function RankPage() {
  const t = useT();
  const [by, setBy] = useState<'plays' | 'likes' | 'rating'>('plays');
  const list = [...GAMES].sort((a, b) => b[by] - a[by]);
  const tabs = [
    { id: 'plays' as const, label: t('Most played', 'プレイ数', '最多人玩') },
    { id: 'likes' as const, label: t('Most liked', 'いいね数', '最多点赞') },
    { id: 'rating' as const, label: t('Top rated', '評価', '评分最高') },
  ];
  return (
    <>
      <h1 className="flex items-center gap-2 text-2xl font-semibold tracking-tight"><Trophy size={24} className="text-pri" />{t('Rankings', 'ランキング', '排行榜')}</h1>
      <div className="mt-4 inline-flex rounded-full border border-line bg-card p-1">
        {tabs.map((x) => (
          <button key={x.id} type="button" onClick={() => setBy(x.id)} className={cx('rounded-full px-4 py-1.5 text-[14px] font-medium', by === x.id ? 'bg-pri text-pri-ink' : 'text-dim hover:text-ink')}>{x.label}</button>
        ))}
      </div>
      <Card className="mt-4 divide-y divide-line/60">
        {list.map((x, i) => (
          <Link key={x.id} to={'/g/' + x.id} className="flex items-center gap-3 p-3 transition hover:bg-soft sm:gap-4 sm:p-4">
            <span className={cx('num w-7 text-center text-lg font-semibold', i < 3 ? 'text-pri' : 'text-mute')}>{i + 1}</span>
            <Cover colors={x.cover} title="" className="h-14 w-20 shrink-0 rounded-xl" />
            <span className="min-w-0 flex-1">
              <span className="block truncate font-medium">{x.title}</span>
              <span className="block truncate text-[13px] text-dim">{categoryName(x.category, t)} · {x.creator}</span>
            </span>
            <span className="num hidden items-center gap-1 text-dim sm:flex"><Star size={14} />{x.rating.toFixed(1)}</span>
            <span className="num flex w-16 items-center justify-end gap-1 text-dim"><Heart size={14} />{compact(x.likes)}</span>
            <span className="num flex w-16 items-center justify-end gap-1"><Users size={14} className="text-dim" />{compact(x.plays)}</span>
          </Link>
        ))}
      </Card>
    </>
  );
}

// ───────── Game page ─────────

type BuildState = 'checking' | 'ready' | 'missing';

function Player({ game }: { game: Game }) {
  const t = useT();
  const frame = useRef<HTMLIFrameElement>(null);
  const box = useRef<HTMLDivElement>(null);
  const [state, setState] = useState<BuildState>('checking');
  const [started, setStarted] = useState(false);
  const [round, setRound] = useState(0);
  const src = `/play/${game.id}/`;

  useEffect(() => {
    setStarted(false);
    if (!game.playable) { setState('missing'); return; }
    let alive = true;
    setState('checking');
    fetch(src, { method: 'HEAD' }).then((r) => { if (alive) setState(r.ok ? 'ready' : 'missing'); }).catch(() => { if (alive) setState('missing'); });
    return () => { alive = false; };
  }, [game.id]);

  // The game runs in its own frame and talks to the site only through messages.
  useEffect(() => {
    const on = (e: MessageEvent) => {
      if (e.source !== frame.current?.contentWindow || typeof e.data !== 'object' || !e.data) return;
      // Messages look like { mw: 'rank_submit', data: { score } }. See engine/cocos/platform.ts.
      if (e.data.mw !== 'rank_submit') return;
      const score = Number(e.data.data?.score);
      if (Number.isFinite(score)) toast(t(`Score ${score} sent to the ranking`, `スコア ${score} を送信しました`, `得分 ${score} 已提交排行榜`));
    };
    window.addEventListener('message', on);
    return () => window.removeEventListener('message', on);
  }, [t]);

  const portrait = game.orientation === 'portrait';
  const playing = started && state === 'ready';
  // Full screen is the player's choice: the button fills the window, the button or Esc brings the page back.
  const [full, setFull] = useState(false);
  useEffect(() => {
    if (!full) return;
    const before = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    const key = (e: KeyboardEvent) => { if (e.key === 'Escape') setFull(false); };
    window.addEventListener('keydown', key);
    return () => { document.body.style.overflow = before; window.removeEventListener('keydown', key); };
  }, [full]);

  return (
    <div ref={box} className={full ? 'fixed inset-0 z-50 flex flex-col bg-black' : 'overflow-hidden rounded-3xl border border-line bg-black'}>
      <div className={cx('relative mx-auto w-full', full ? 'min-h-0 flex-1' : portrait ? 'aspect-[9/16] max-h-[74vh] lg:aspect-auto lg:h-[74vh]' : 'aspect-video max-h-[74vh]')}>
        {playing
          ? <iframe key={round} ref={frame} src={src} title={game.title} allow="fullscreen; gamepad; autoplay" sandbox="allow-scripts allow-same-origin allow-pointer-lock" className="absolute inset-0 h-full w-full border-0" />
          : (
            <>
              <div className="absolute inset-0"><Cover colors={game.cover} title="" className="h-full w-full" /></div>
              <div className="absolute inset-0 flex flex-col items-center justify-center gap-4 bg-black/45 p-6 text-center">
                <div className="text-2xl font-semibold text-white sm:text-3xl">{game.title}</div>
                {state === 'ready' && <Button kind="primary" size="lg" onClick={() => setStarted(true)}><Play size={18} />{t('Play', 'プレイ', '开始游戏')}</Button>}
                {state === 'checking' && <div className="text-white/70">{t('Loading…', '読み込み中…', '加载中…')}</div>}
                {state === 'missing' && (
                  <div className="max-w-sm rounded-2xl bg-black/60 px-4 py-3 text-sm text-white/85">
                    {game.playable
                      ? t('This game has not been built on this computer yet. Run: node tools/build.mjs games/' + game.id + '/main.ts', 'このゲームはまだこのコンピューターでビルドされていません。node tools/build.mjs games/' + game.id + '/main.ts を実行してください。', '这个游戏还没有在这台电脑上构建。请运行：node tools/build.mjs games/' + game.id + '/main.ts')
                      : t('Sample entry. This game does not exist yet.', 'サンプルの項目です。このゲームはまだありません。', '示例条目，这个游戏还不存在。')}
                  </div>
                )}
              </div>
            </>
          )}
      </div>
      <div className={cx('flex items-center justify-between gap-2 border-t border-white/10 bg-panel px-2 py-1', full && 'pb-[max(0.25rem,env(safe-area-inset-bottom))]')}>
        <div className="flex items-center">
          <IconButton label={t('Restart', 'リスタート', '重新开始')} disabled={!started} onClick={() => setRound(round + 1)}><RotateCcw size={19} /></IconButton>
          <IconButton label={t('Controls', '操作設定', '按键设置')} onClick={() => navigate('/g/' + game.id + '?controls=1')}><SlidersHorizontal size={19} /></IconButton>
        </div>
        <span className="truncate text-[13px] text-mute">{portrait ? t('Portrait', '縦向き', '竖屏') : t('Landscape', '横向き', '横屏')} · {t('keyboard, mouse and touch', 'キーボード・マウス・タッチ対応', '支持键盘、鼠标和触屏')}</span>
        {full
          ? <IconButton label={t('Exit full screen', '全画面を終了', '退出全屏')} onClick={() => setFull(false)}><Minimize size={19} /></IconButton>
          : <IconButton label={t('Full screen', '全画面', '全屏')} onClick={() => setFull(true)}><Maximize size={19} /></IconButton>}
      </div>
    </div>
  );
}

function ControlsModal({ onClose }: { onClose: () => void }) {
  const t = useT();
  return (
    <Modal title={t('On-screen controls', '画面上のボタン', '虚拟按键')} onClose={onClose}
      footer={<><Button onClick={() => { localStorage.removeItem('mw.controls'); toast(t('Controls reset', 'ボタン配置を初期化しました', '已恢复默认位置')); onClose(); }}>{t('Reset positions', '配置をリセット', '恢复默认位置')}</Button><Button kind="primary" onClick={onClose}>{t('Done', '完了', '完成')}</Button></>}>
      <p className="text-dim">{t('On a phone or tablet the game shows a stick and buttons. You can move each one to where your thumbs rest. The layout is saved on this device.', 'スマホやタブレットではスティックとボタンが表示されます。親指の位置に合わせて動かせます。配置はこの端末に保存されます。', '在手机或平板上，游戏会显示摇杆和按键。你可以把每个按键拖到拇指顺手的位置，布局保存在这台设备上。')}</p>
      <div className="relative mt-4 aspect-video rounded-2xl border border-dashed border-line bg-soft">
        <span className="absolute bottom-4 left-5 inline-flex h-20 w-20 items-center justify-center rounded-full border-2 border-mute/60 text-xs text-dim">{t('Stick', 'スティック', '摇杆')}</span>
        <span className="absolute bottom-6 right-6 inline-flex h-14 w-14 items-center justify-center rounded-full border-2 border-pri/70 text-xs text-pri">A</span>
        <span className="absolute bottom-16 right-20 inline-flex h-12 w-12 items-center justify-center rounded-full border-2 border-mute/60 text-xs text-dim">B</span>
      </div>
      <p className="mt-3 text-[13px] text-mute">{t('Dragging the buttons in this preview comes in a later version.', 'このプレビューでのドラッグ配置は今後のバージョンで対応します。', '在这个预览里直接拖动按键的功能在后续版本提供。')}</p>
    </Modal>
  );
}

export function GamePage({ id }: { id: string }) {
  const t = useT();
  const game = gameById(id);
  const [liked, setLiked] = useState(false);
  const controls = new URLSearchParams(location.search).has('controls');
  if (!game) return <Empty>{t('This game was not found.', 'このゲームは見つかりませんでした。', '没有找到这个游戏。')}</Empty>;
  const more = GAMES.filter((x) => x.id !== game.id && x.category === game.category).concat(GAMES.filter((x) => x.id !== game.id && x.category !== game.category)).slice(0, 4);
  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_320px]">
      <div className="min-w-0">
        <Player game={game} />
        <div className="mt-4 flex flex-wrap items-start justify-between gap-3">
          <div className="min-w-0">
            <h1 className="text-2xl font-semibold tracking-tight">{game.title}</h1>
            <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-[14px] text-dim">
              <span>{t('by', '作者', '作者')} <span className="text-ink">{game.creator}</span></span>
              <Pill>{categoryName(game.category, t)}</Pill>
              <span className="num flex items-center gap-1"><Users size={14} />{compact(game.plays)}</span>
              <span className="num flex items-center gap-1"><Star size={14} />{game.rating.toFixed(1)}</span>
              <span className="num flex items-center gap-1"><Clock size={14} />{t(`${game.minutes} min`, `${game.minutes} 分`, `${game.minutes} 分钟`)}</span>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Button kind={liked ? 'primary' : 'soft'} onClick={() => setLiked(!liked)}><Heart size={17} /><span className="num">{compact(game.likes + (liked ? 1 : 0))}</span></Button>
            <Button onClick={() => { navigator.clipboard?.writeText(location.href); toast(t('Link copied', 'リンクをコピーしました', '链接已复制')); }}><Share2 size={17} />{t('Share', '共有', '分享')}</Button>
            {game.forkable && <Button onClick={() => toast(t('Forking opens in a later phase', 'フォークは今後のフェーズで公開します', 'Fork 功能在后续阶段开放'))}><GitFork size={17} />Fork</Button>}
            <IconButton label={t('Report', '報告', '举报')} onClick={() => toast(t('Thanks. Our team will take a look.', 'ありがとうございます。確認します。', '谢谢，我们会查看。'))}><Flag size={18} /></IconButton>
          </div>
        </div>
        <p className="mt-4 text-dim">{game.blurb}</p>
      </div>
      <aside className="min-w-0 space-y-6">
        <Card>
          <div className="flex items-center gap-2 border-b border-line px-4 py-3 font-semibold"><Trophy size={18} className="text-pri" />{t('Leaderboard', 'リーダーボード', '排行榜')}</div>
          <ol className="p-2">
            {LEADERBOARD.map((x, i) => (
              <li key={x.name} className="flex items-center gap-3 rounded-xl px-2 py-1.5">
                <span className={cx('num w-5 text-center font-semibold', i < 3 ? 'text-pri' : 'text-mute')}>{i + 1}</span>
                <span className="flex-1 truncate">{x.name}</span>
                <span className="num text-dim">{x.score.toLocaleString()}</span>
              </li>
            ))}
          </ol>
        </Card>
        <div>
          <h2 className="mb-3 font-semibold">{t('More like this', 'こちらもおすすめ', '相似游戏')}</h2>
          <div className="grid grid-cols-2 gap-3">{more.map((x) => <GameCard key={x.id} game={x} />)}</div>
        </div>
      </aside>
      {controls && <ControlsModal onClose={() => navigate('/g/' + game.id)} />}
    </div>
  );
}
