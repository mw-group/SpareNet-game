// Other players, on top of whatever page is open: a player's card, the window for adding a friend, the
// subscription window, and a call from a friend that rings. All of it opens over the page, so a game is never left.

import { Copy, Gamepad2, Phone, PhoneOff, UserPlus } from 'lucide-react';
import { useEffect, useState, type ReactNode } from 'react';
import { api, errorText, refreshAll, useApi } from './api';
import { Avatar } from './avatar';
import { CallDock, PlusDialog, usePlusReturn } from './call';
import { PlusParty } from './party';
import { day } from './data';
import { useT } from './i18n';
import { navigate } from './router';
import { useSession } from './store/session';
import { openDial, openPlayer, usePeople, type Calling, type Ring } from './store/people';
import { Button, Cover, Modal, Pill, PlusMark, copyText, cx, inputClass, toast } from './ui';

/** A player's picture or name: pressing it opens the player's card over the page. */
export function PlayerLink({ id, className, children }: { id: string; className?: string; children: ReactNode }) {
  return <button type="button" onClick={() => openPlayer(id)} data-player={id} className={cx('cursor-pointer text-left', className)}>{children}</button>;
}

// ───────── Adding a friend ─────────

const pretty = (code: string) => code.slice(0, 4) + '-' + code.slice(4);

/** The member's own friend code, to copy or to send as a link. */
export function FriendCode({ code }: { code?: string }) {
  const t = useT();
  return (
    <>
      <div className="text-[14px] text-dim">{t('social.yourFriendCode')}</div>
      <div className="mt-1 flex flex-wrap items-center gap-3">
        <span className="num text-2xl font-semibold tracking-[0.12em]" data-friend-code>{code ? pretty(code) : '····-····'}</span>
        {code && <Button onClick={() => copyText(pretty(code), t('social.codeCopied'))}><Copy size={16} />{t('common.copy')}</Button>}
        {code && <Button onClick={() => copyText(`${location.origin}/friends?add=${code}`, t('common.linkCopied'))}>{t('social.copyInviteLink')}</Button>}
      </div>
      <p className="mt-2 text-[13px] text-dim">{t('social.giveThisCodeTo')}</p>
    </>
  );
}

/** A friend's code is typed in: they become friends at once when the other one asked already, otherwise a request goes out. */
export function AddByCode({ initial = '', onAdded }: { initial?: string; onAdded?: () => void }) {
  const t = useT();
  const [code, setCode] = useState(initial);
  const [busy, setBusy] = useState(false);
  const add = async () => {
    if (!code.trim() || busy) return;
    setBusy(true);
    try {
      const r = await api<{ name: string; friends: boolean }>('/friends', { code });
      setCode('');
      toast(r.friends ? t('social.youAndAreFriends', { name: r.name }) : t('social.requestSentTo', { name: r.name }));
      onAdded?.();
    } catch (e) { toast(errorText(e, t), true); }
    setBusy(false);
  };
  return (
    <>
      <div className="text-[14px] text-dim">{t('social.addAFriendBy')}</div>
      <form className="mt-2 flex gap-2" onSubmit={(e) => { e.preventDefault(); void add(); }}>
        <input value={code} onChange={(e) => setCode(e.target.value)} maxLength={12} autoCapitalize="characters" autoComplete="off" spellCheck={false} data-friend-input
          placeholder="ABCD-2345" className={cx(inputClass, 'num uppercase tracking-[0.12em]')} />
        <Button kind="primary" type="submit" disabled={!code.trim() || busy}><UserPlus size={16} />{t('common.add')}</Button>
      </form>
    </>
  );
}

function AddFriendDialog({ onClose }: { onClose: () => void }) {
  const t = useT();
  const data = useApi<{ code: string }>('/friends');
  return (
    <Modal title={t('social.addFriends')} onClose={onClose} footer={<Button kind="primary" onClick={onClose}>{t('common.done')}</Button>}>
      <div className="space-y-6" data-add-friend>
        <div><FriendCode code={data.data?.code} /></div>
        <div><AddByCode onAdded={refreshAll} /></div>
      </div>
    </Modal>
  );
}

// ───────── A player's card ─────────

interface PlayerCard {
  player: { id: string; name: string; bio: string; joined: string; avatar: string | null; plus: boolean; friend: 'self' | 'friends' | 'asked' | 'asking' | 'none'; hidden: boolean };
  recent: { id: string; title: string; cover: [string, string]; at: string }[];
  playing: { id: string; title: string } | null;
}

function PlayerDialog({ id, onClose }: { id: string; onClose: () => void }) {
  const t = useT();
  const { me, signIn } = useSession();
  const card = useApi<PlayerCard>('/users/' + encodeURIComponent(id));
  const canDial = usePeople((s) => s.canDial);
  const [busy, setBusy] = useState(false);
  const p = card.data?.player;
  const go = (to: string) => { onClose(); navigate(to); };
  const befriend = async () => {
    if (!p) return;
    if (!me) { signIn(); return; }
    setBusy(true);
    try {
      if (p.friend === 'asking') { await api(`/friends/${p.id}/accept`, {}); toast(t('social.youAndAreFriends', { name: p.name })); }
      else {
        const r = await api<{ name: string; friends: boolean }>('/friends', { id: p.id });
        toast(r.friends ? t('social.youAndAreFriends', { name: r.name }) : t('social.requestSentTo', { name: r.name }));
      }
      refreshAll();
    } catch (e) { toast(errorText(e, t), true); }
    setBusy(false);
  };
  return (
    <Modal title={t('people.player')} onClose={onClose}
      footer={p && (
        <>
          <Button onClick={() => go(p.friend === 'self' ? '/profile' : '/u/' + p.id)}>{p.friend === 'self' ? t('common.profile') : t('people.seePage')}</Button>
          {p.friend === 'none' && <Button kind="primary" disabled={busy} onClick={() => void befriend()} data-card-add><UserPlus size={16} />{t('people.addFriend')}</Button>}
          {p.friend === 'asked' && <Button disabled>{t('people.asked')}</Button>}
          {p.friend === 'asking' && <Button kind="primary" disabled={busy} onClick={() => void befriend()}>{t('people.acceptFriend')}</Button>}
          {p.friend === 'friends' && canDial && <Button kind="primary" onClick={() => { onClose(); openDial([p.id]); }} data-card-call><Phone size={16} />{t('people.call')}</Button>}
        </>
      )}>
      {!p || !card.data ? <div className="py-8 text-center text-dim">{card.error ? errorText(card.error, t) : t('common.loading')}</div> : (
        <div data-player-card={p.id} data-friend={p.friend} data-plus={p.plus ? 'yes' : 'no'}>
          <div className="flex items-center gap-4">
            <Avatar id={p.id} name={p.name} avatar={p.avatar} plus={p.plus} size={72} />
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-2">
                <span className="truncate text-lg font-semibold">{p.name}</span>
                {p.plus && <PlusMark />}
                {p.friend === 'friends' && <Pill tone="ok">{t('people.friend')}</Pill>}
              </div>
              <div className="mt-0.5 text-[13px] text-dim">{t('people.joined', { day: day(p.joined) })}</div>
            </div>
          </div>
          {p.bio && <p className="mt-3 whitespace-pre-wrap break-words text-[15px]">{p.bio}</p>}
          {card.data.playing && (
            <button type="button" onClick={() => go('/g/' + card.data!.playing!.id)} data-playing={card.data.playing.id}
              className="mt-3 flex w-full cursor-pointer items-center gap-2 rounded-2xl border border-pri/40 bg-pri-s px-3 py-2 text-left transition hover:brightness-110">
              <Gamepad2 size={17} className="shrink-0 text-pri" /><span className="min-w-0 flex-1 truncate">{t('people.playingNow', { game: card.data.playing.title })}</span>
            </button>
          )}
          <h3 className="mt-4 text-[14px] font-medium text-dim">{t('people.recentGames')}</h3>
          {p.hidden ? <p className="mt-2 text-[14px] text-dim" data-plays="hidden">{t('people.playsHidden')}</p>
            : card.data.recent.length ? (
              <div className="mt-2 grid grid-cols-3 gap-2" data-plays={card.data.recent.length}>
                {card.data.recent.map((g) => (
                  <button key={g.id} type="button" onClick={() => go('/g/' + g.id)} className="min-w-0 cursor-pointer text-left transition hover:brightness-110">
                    <Cover id={g.id} colors={g.cover} title="" className="aspect-[5/4] w-full overflow-hidden rounded-xl" />
                    <span className="mt-1 block truncate text-[13px]">{g.title}</span>
                  </button>
                ))}
              </div>
            ) : <p className="mt-2 text-[14px] text-dim" data-plays="0">{t('people.noPlaysYet')}</p>}
        </div>
      )}
    </Modal>
  );
}

// ───────── A call that rings ─────────

/** Two soft notes every two seconds while a call rings. A browser that lets no sound out yet stays silent. */
function useRingTone(on: boolean) {
  useEffect(() => {
    if (!on) return;
    let ctx: AudioContext;
    try { ctx = new AudioContext(); } catch { return; }
    const ring = () => {
      if (ctx.state !== 'running') return;
      for (const [pitch, at] of [[660, 0], [880, 0.2]] as const) {
        const o = ctx.createOscillator(), g = ctx.createGain(), from = ctx.currentTime + at;
        o.frequency.value = pitch;
        g.gain.setValueAtTime(0.0001, from);
        g.gain.exponentialRampToValueAtTime(0.12, from + 0.02);
        g.gain.exponentialRampToValueAtTime(0.0001, from + 0.18);
        o.connect(g).connect(ctx.destination);
        o.start(from); o.stop(from + 0.2);
      }
    };
    ring();
    const timer = setInterval(ring, 2000);
    return () => { clearInterval(timer); void ctx.close(); };
  }, [on]);
}

/** A friend is calling: who, for which game, and the two answers. Accepting goes to that game and into the call. */
function RingCard() {
  const t = useT();
  const rings = usePeople((s) => s.rings);
  // Answered here already; the server's list follows a moment later.
  const [gone, setGone] = useState<number[]>([]);
  // Once the server's list has let go of it, it is forgotten here too: the same friend may ring again in the same call.
  useEffect(() => { setGone((g) => (g.some((id) => !rings.some((r) => r.id === id)) ? g.filter((id) => rings.some((r) => r.id === id)) : g)); }, [rings]);
  const ring: Ring | undefined = rings.find((r) => !gone.includes(r.id));
  useRingTone(!!ring);
  if (!ring) return null;
  const answer = async (accept: boolean) => {
    setGone((g) => [...g, ring.id]);
    try {
      const r = await api<{ code: string; game: string }>(`/call/rings/${ring.id}/answer`, { accept });
      if (accept) { usePeople.setState({ accepted: { game: r.game, code: r.code } }); navigate('/g/' + r.game); }
    } catch (e) { toast(errorText(e, t), true); }
  };
  return (
    <div role="alertdialog" aria-label={t('call.incoming', { name: ring.from.name })} data-ring={ring.id} data-ring-game={ring.game.id}
      className="fixed right-4 top-20 z-[70] w-[min(22rem,calc(100vw-2rem))] rounded-2xl border border-pri/50 bg-panel p-4 shadow-[0_16px_48px_rgba(0,0,0,.5)]">
      <div className="flex items-center gap-3">
        <Avatar id={ring.from.id} name={ring.from.name} avatar={ring.from.avatar} plus={ring.from.plus} size={44} />
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-1.5 font-semibold"><Phone size={15} className="shrink-0 animate-pulse text-pri" /><span className="truncate">{t('call.incoming', { name: ring.from.name })}</span></div>
          <div className="truncate text-[14px] text-dim">{t('call.incomingText', { game: ring.game.title })}</div>
        </div>
      </div>
      <div className="mt-3 flex justify-end gap-2">
        <Button onClick={() => void answer(false)} data-ring-decline><PhoneOff size={16} />{t('call.decline')}</Button>
        <Button kind="primary" onClick={() => void answer(true)} data-ring-accept><Phone size={16} />{t('call.accept')}</Button>
      </div>
    </div>
  );
}

/**
 * The server is asked every few seconds whether a friend is calling and how this member's own calls stand, and is
 * told which game is open. A page in the background asks less often; a call rings for half a minute, so it is
 * still noticed.
 */
function usePulse(userId: string | null) {
  useEffect(() => {
    if (!userId) { usePeople.setState({ rings: [], calling: [] }); return; }
    let alive = true, timer = 0;
    const ask = async () => {
      const s = usePeople.getState();
      const q = new URLSearchParams();
      if (s.playing) q.set('playing', s.playing);
      if (s.call) q.set('call', s.call);
      try {
        const r = await api<{ rings: Ring[]; calling: Calling[] }>('/pulse' + (q.size ? '?' + q : ''));
        if (alive) usePeople.setState({ rings: r.rings, calling: r.calling });
      } catch { /* asked again at the next turn */ }
      if (alive) timer = window.setTimeout(ask, document.visibilityState !== 'visible' ? 15_000 : usePeople.getState().call ? 3000 : 6000);
    };
    void ask();
    return () => { alive = false; clearTimeout(timer); };
  }, [userId]);
}

/** Mounted once for the whole site. */
export function PeopleHost() {
  const { me, reload } = useSession();
  const player = usePeople((s) => s.player);
  const adding = usePeople((s) => s.adding);
  const plus = usePeople((s) => s.plus);
  // A company account has no friends and takes no calls.
  usePulse(me && me.role !== 'admin' ? me.id : null);
  const party = usePeople((s) => s.party);
  usePlusReturn(() => { usePeople.setState({ plus: false, party: true }); void reload(); });
  return (
    <>
      {player && <PlayerDialog id={player} onClose={() => usePeople.setState({ player: null })} />}
      {adding && me && <AddFriendDialog onClose={() => usePeople.setState({ adding: false })} />}
      {plus && <PlusDialog onClose={() => usePeople.setState({ plus: false })} />}
      {me && <RingCard />}
      <CallDock />
      {party && <PlusParty onClose={() => usePeople.setState({ party: false })} />}
    </>
  );
}
