// Showing a game live and watching somebody play, without a call and without video: the game itself
// sends what is on its screen as data and a watcher's copy of the game draws it again
// (engine/cocos/live.ts, server/shows.ts). This file is the site's part: the player's switch,
// the list of who shows a game right now, and the strip above a game that is being watched.

import { Radio } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { useSession } from './account';
import { api, errorText, useApi } from './api';
import { Avatar } from './avatar';
import { useT } from './i18n';
import { navigate } from './router';
import { Button, Card, IconButton, cx, toast } from './ui';

export interface LiveShow { id: string; since: string; user: { id: string; name: string; avatar: string | null; plus: boolean } }

export interface Show { on: boolean; id: string; watching: number; toggle(): void; again(): void; heard(watching: number): void }

/**
 * The player's own show of one game. `tell` posts a message to the game; `playing` says the game runs.
 * Showing is the player's choice and off until they press the switch; it ends with the game.
 */
export function useShow(gameId: string, tell: (message: object) => void, playing: boolean): Show {
  const t = useT();
  const { me, signIn } = useSession();
  const [show, setShow] = useState<{ key: string; id: string } | null>(null);
  const [watching, setWatching] = useState(0);
  const now = useRef(show);
  now.current = show;
  const stop = () => {
    if (!now.current) return;
    tell({ mw: 'live', key: null });
    setShow(null); setWatching(0);
    api('/live/stop', {}).catch(() => {});
  };
  const start = async () => {
    if (!me) { signIn(); return; }
    if (!playing) { toast(t('player.startTheGameFirst')); return; }
    try {
      const s = await api<{ key: string; id: string }>('/live/start', { game: gameId });
      setShow(s);
      tell({ mw: 'live', key: s.key });
      toast(t('live.started'));
    } catch (e) { toast(errorText(e, t)); }
  };
  // The list of who is showing forgets a page that went silent.
  useEffect(() => {
    if (!show) return;
    const timer = setInterval(() => { api('/live/beat', { id: show.id }).catch(() => {}); }, 20_000);
    return () => clearInterval(timer);
  }, [show?.id]);
  useEffect(() => { if (!playing) stop(); }, [playing]);
  useEffect(() => () => { if (now.current) api('/live/stop', {}).catch(() => {}); }, [gameId]);
  return {
    on: !!show, id: show?.id ?? '', watching,
    toggle: () => { if (now.current) stop(); else void start(); },
    // A game that was started anew knows nothing of the show: it is told again.
    again: () => { if (now.current) tell({ mw: 'live', key: now.current.key }); },
    heard: setWatching,
  };
}

/** The switch in the game's bar. While showing it is red and says how many watch. */
export function LiveButton({ show, className }: { show: Show; className?: string }) {
  const t = useT();
  return (
    <span className="flex items-center" data-live={show.on ? 'on' : 'off'}>
      <IconButton label={show.on ? t('live.stop') : t('live.start')} aria-pressed={show.on} onClick={show.toggle} data-action="live" className={cx(className, show.on && 'text-err hover:text-err')}>
        <Radio size={19} />
      </IconButton>
      {show.on && <span className="num -ml-1 mr-1 text-[12px] text-err" title={t('live.watching', { n: show.watching })} data-live-watching>{show.watching}</span>}
    </span>
  );
}

/** Who shows this game right now. Nothing at all when nobody does. */
export function LiveList({ gameId, mine, watching }: { gameId: string; mine?: string; watching?: string }) {
  const t = useT();
  const list = useApi<{ live: LiveShow[] }>('/live?game=' + encodeURIComponent(gameId));
  useEffect(() => { const timer = setInterval(list.reload, 15_000); return () => clearInterval(timer); }, [gameId]);
  const shows = (list.data?.live ?? []).filter((s) => s.id !== mine);
  if (shows.length === 0) return null;
  return (
    <Card className="p-4" >
      <div className="mb-3 flex items-center gap-2 font-semibold" data-live-list><Radio size={17} className="text-err" />{t('live.now')}</div>
      <div className="space-y-1">
        {shows.map((s) => (
          <button key={s.id} type="button" data-live-show={s.id} onClick={() => navigate(`/g/${gameId}?watch=${s.id}`)}
            className={cx('flex w-full cursor-pointer items-center gap-3 rounded-xl px-2 py-2 text-left transition hover:bg-white/5', watching === s.id && 'bg-white/5')}>
            <Avatar id={s.user.id} name={s.user.name} avatar={s.user.avatar} plus={s.user.plus} size={34} />
            <span className="min-w-0 flex-1 truncate">{s.user.name}</span>
            <span className="shrink-0 text-[13px] text-pri">{watching === s.id ? t('live.watchingNow') : t('live.watch')}</span>
          </button>
        ))}
      </div>
    </Card>
  );
}

/** Above a game that is being watched: whose play it is, and the way out. */
export function WatchStrip({ gameId, show, state }: { gameId: string; show: string; state: 'waiting' | 'on' | 'end' }) {
  const t = useT();
  const list = useApi<{ live: LiveShow[] }>('/live?game=' + encodeURIComponent(gameId));
  const who = list.data?.live.find((s) => s.id === show)?.user;
  return (
    <div className="mb-3 flex items-center justify-between gap-3 rounded-2xl border border-err/40 bg-err/10 px-4 py-2.5" data-watch-strip={state}>
      <span className="flex min-w-0 items-center gap-2.5">
        <Radio size={17} className="shrink-0 text-err" />
        {who && <Avatar id={who.id} name={who.name} avatar={who.avatar} plus={who.plus} size={28} />}
        <span className="truncate text-[14px]">
          {state === 'end' ? t('live.ended') : state === 'waiting' ? t('live.waiting') : who ? t('live.watchingOf', { name: who.name }) : t('live.watchingSomeone')}
        </span>
      </span>
      <Button size="sm" kind={state === 'end' ? 'primary' : undefined} onClick={() => navigate('/g/' + gameId)} data-action="watch-leave">{state === 'end' ? t('live.playMyself') : t('live.leave')}</Button>
    </div>
  );
}
