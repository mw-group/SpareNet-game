// A call with friends beside the game: voice for everyone who is signed in, a camera picture for subscribers.
// Sound and pictures go through the call server; this page gets its pass from our own server, which decides who
// may enter and who may show a camera. The call library is fetched only when a call begins.

import { Check, Link2, Mic, MicOff, Phone, PhoneOff, Sparkles, UserPlus, Video, VideoOff } from 'lucide-react';
import { useCallback, useEffect, useRef, useState } from 'react';
import type { Participant, Room, Track } from 'livekit-client';
import { useSession } from './account';
import { ApiError, api, errorText, useApi } from './api';
import { Avatar } from './avatar';
import { useLang, useT } from './i18n';
import { openAddFriend, openDial, usePeople } from './store/people';
import { Button, IconButton, Modal, copyText, cx, toast } from './ui';

/** A call's code as it stands in an invitation link: capital letters and digits. */
const cleanCode = (text: string | null) => (text ?? '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 12);
/** Letters that are not mistaken for one another when read aloud or typed. */
function newCode(): string {
  const letters = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  return [...crypto.getRandomValues(new Uint8Array(8))].map((b) => letters[b % letters.length]).join('');
}

export interface Call {
  /** 'off': not in a call. 'joining': the pass is asked for or the connection is being made. 'on': in the call. */
  status: 'off' | 'joining' | 'on';
  code: string;
  /** The code of an invitation in the page's address that was not taken up yet. */
  invited: string;
  room: Room | null;
  /** Whether this member may show a camera (the subscription). */
  camera: boolean;
  /** The most people one call holds. */
  max: number;
  /** Why the last try to enter failed, in the reader's language. */
  problem: string;
  /** Enters a call and gives its code, or '' when that did not work. */
  join(code?: string): Promise<string>;
  leave(): void;
}

/**
 * One call for the page it is used on. It ends when the page is left. `tick` in the result changes whenever
 * someone enters or leaves, speaks, or switches a microphone or camera, so that the page draws again.
 * `gameId` is the game of the page: a call from a friend that was accepted for this game is entered at once.
 */
export function useCall(gameId?: string): Call & { tick: number } {
  const t = useT();
  const { me, signIn } = useSession();
  const [status, setStatus] = useState<Call['status']>('off');
  const [code, setCode] = useState('');
  const [camera, setCamera] = useState(false);
  const [max, setMax] = useState(4);
  const [problem, setProblem] = useState('');
  const [tick, setTick] = useState(0);
  const [invited, setInvited] = useState(() => { const c = cleanCode(new URLSearchParams(location.search).get('call')); return c.length >= 6 ? c : ''; });
  const room = useRef<Room | null>(null);
  // Where the sound of the others is played: elements outside the page's own tree, removed with the call.
  const sounds = useRef<HTMLDivElement | null>(null);
  // The code of the call that is on, and whether one is being entered: read where the drawn state is too old.
  const at = useRef('');
  const entering = useRef(false);

  const end = useCallback(() => {
    const r = room.current;
    room.current = null;
    if (r) { r.removeAllListeners(); void r.disconnect(); }
    // Friends who are still being rung are left in peace.
    if (at.current) api('/call/ring/stop', { code: at.current }).catch(() => {});
    at.current = ''; entering.current = false;
    sounds.current?.remove();
    sounds.current = null;
    setStatus('off'); setCode('');
    usePeople.setState({ call: '', calling: [] });
  }, []);
  useEffect(() => end, [end]);

  const join = useCallback(async (wanted?: string): Promise<string> => {
    if (!me) { signIn(); return ''; }
    if (room.current || entering.current) return '';
    entering.current = true;
    const c = cleanCode(wanted ?? '') || newCode();
    setStatus('joining'); setProblem('');
    try {
      const pass = await api<{ url: string; token: string; camera: boolean; people: number }>('/call/join', { code: c });
      const { Room, RoomEvent, Track } = await import('livekit-client');
      const r = new Room({ adaptiveStream: true, dynacast: true });
      const box = document.createElement('div');
      box.hidden = true;
      document.body.appendChild(box);
      sounds.current = box;
      const again = () => setTick((n) => n + 1);
      for (const e of [RoomEvent.ParticipantConnected, RoomEvent.ParticipantDisconnected, RoomEvent.TrackMuted, RoomEvent.TrackUnmuted, RoomEvent.LocalTrackPublished, RoomEvent.LocalTrackUnpublished, RoomEvent.ActiveSpeakersChanged, RoomEvent.TrackUnpublished]) r.on(e, again);
      r.on(RoomEvent.TrackSubscribed, (track) => { if (track.kind === Track.Kind.Audio) box.appendChild(track.attach()); again(); });
      r.on(RoomEvent.TrackUnsubscribed, (track) => { for (const el of track.detach()) el.remove(); again(); });
      // The connection ended from the other side: the call server closed it, or this member entered again elsewhere.
      r.on(RoomEvent.Disconnected, () => { if (room.current === r) { end(); toast(t('call.ended')); } });
      room.current = r;
      // On a developer's own machine the call can be looked at from the browser's console.
      if (/^(127\.0\.0\.1|localhost)$/.test(location.hostname)) (window as { mwCall?: Room }).mwCall = r;
      await r.connect(pass.url, pass.token);
      at.current = c; entering.current = false;
      usePeople.setState({ call: c });
      setCamera(pass.camera); setMax(pass.people); setCode(c); setInvited(''); setStatus('on');
      // Everyone begins with the microphone on and no picture. A refused microphone leaves the member listening.
      try { await r.localParticipant.setMicrophoneEnabled(true); } catch { toast(t('call.noMicrophone'), true); }
      again();
      return c;
    } catch (e) {
      end();
      const text = e instanceof ApiError ? errorText(e, t) : t('call.couldNotConnect');
      setProblem(text); toast(text, true);
      return '';
    }
  }, [me, signIn, end, t]);

  // A friend's call was accepted on the ringing card: it is entered here, in place of a call that was on.
  const accepted = usePeople((x) => x.accepted);
  useEffect(() => {
    if (!accepted || !me || accepted.game !== gameId) return;
    usePeople.setState({ accepted: null });
    if (at.current === accepted.code) return;
    if (room.current) end();
    void join(accepted.code);
  }, [accepted, me, gameId]);

  return { status, code, invited, room: room.current, camera, max, problem, join, leave: end, tick };
}

/** The link that brings a friend to this game and into this call (and into the game's room when there is one). */
export function inviteLink(gameId: string, code: string, gameRoom?: string | null): string {
  return `${location.origin}/g/${gameId}?call=${code}${gameRoom ? '&room=' + gameRoom : ''}`;
}

interface Friend { id: string; name: string; avatar?: string | null; plus?: boolean }

/**
 * Friends are ticked and called: the call begins (or the one that is on is used) and each of them gets a ringing
 * card on whatever page of the site they have open. Someone who is not a friend yet gets the link instead.
 */
function DialDialog({ call, gameId, gameRoom, ticked, onClose }: { call: Call; gameId: string; gameRoom?: string | null; ticked: string[]; onClose: () => void }) {
  const t = useT();
  const friends = useApi<{ friends: Friend[] }>('/friends');
  const [picked, setPicked] = useState<string[]>(ticked);
  const [busy, setBusy] = useState(false);
  // Seats left: the call's size without the member and without those who are in already.
  const seats = Math.max(0, call.max - 1 - (call.room ? call.room.remoteParticipants.size : 0));
  const list = friends.data?.friends ?? [];
  const toggle = (id: string) => setPicked((now) => (now.includes(id) ? now.filter((x) => x !== id) : now.length < seats ? [...now, id] : now));
  /** The call this goes into: the one that is on, an invitation that waits, or a new one. */
  const enter = async () => (call.status === 'on' ? call.code : call.join(call.invited || undefined));
  const ring = async () => {
    setBusy(true);
    const code = await enter();
    if (code) {
      try { await api('/call/ring', { code, game: gameId, to: picked }); toast(t('call.ringing')); onClose(); }
      catch (e) { toast(errorText(e, t), true); }
    }
    setBusy(false);
  };
  const link = async () => {
    setBusy(true);
    const code = await enter();
    if (code) { copyText(inviteLink(gameId, code, gameRoom), t('call.linkCopied')); onClose(); }
    setBusy(false);
  };
  return (
    <Modal title={t('call.dialTitle')} onClose={onClose}
      footer={<>
        <Button disabled={busy} onClick={() => void link()} data-dial-link><Link2 size={16} />{t('call.copyLink')}</Button>
        <Button kind="primary" disabled={busy || !picked.length} onClick={() => void ring()} data-dial-go><Phone size={16} />{t('call.dial', { count: picked.length })}</Button>
      </>}>
      <div data-dial={picked.length}>
        <p className="text-[14px] text-dim">{t('call.dialHint', { max: seats })}</p>
        {!friends.data ? <div className="py-6 text-center text-dim">{friends.error ? errorText(friends.error, t) : t('common.loading')}</div>
          : list.length ? (
            <ul className="mt-3 max-h-72 space-y-1 overflow-y-auto overscroll-contain">
              {list.map((f) => {
                const on = picked.includes(f.id);
                return (
                  <li key={f.id}>
                    <button type="button" role="checkbox" aria-checked={on} disabled={!on && picked.length >= seats} onClick={() => toggle(f.id)} data-dial-friend={f.id}
                      className={cx('flex w-full cursor-pointer items-center gap-3 rounded-xl border px-3 py-2 text-left transition disabled:cursor-default disabled:opacity-40', on ? 'border-pri bg-pri-s' : 'border-transparent hover:bg-soft')}>
                      <Avatar id={f.id} name={f.name} avatar={f.avatar} plus={f.plus} size={36} />
                      <span className="min-w-0 flex-1 truncate font-medium">{f.name}</span>
                      <span className={cx('flex h-5 w-5 shrink-0 items-center justify-center rounded-md border', on ? 'border-pri bg-pri text-pri-ink' : 'border-line')}>{on && <Check size={14} />}</span>
                    </button>
                  </li>
                );
              })}
            </ul>
          ) : <p className="mt-3 rounded-2xl border border-line px-3 py-4 text-center text-[14px] text-dim" data-dial-empty>{t('call.noFriendsYet')}</p>}
        <button type="button" onClick={openAddFriend} data-dial-add className="mt-3 flex cursor-pointer items-center gap-1.5 text-[13px] text-dim hover:text-ink"><UserPlus size={15} />{t('social.addFriends')}</button>
      </div>
    </Modal>
  );
}

/** The telephone in the game's bar: opens the window for calling friends. Shown only where calls are open. */
export function InviteButton({ call, gameId, gameRoom, className }: { call: Call; gameId: string; gameRoom?: string | null; className?: string }) {
  const t = useT();
  const { me, signIn } = useSession();
  const open = useApi<{ open: boolean }>('/call');
  const dial = usePeople((x) => x.dial);
  const can = !!open.data?.open;
  // Other windows (a player's card, the call itself) ask for the calling window through this page.
  useEffect(() => { usePeople.setState({ canDial: can }); return () => usePeople.setState({ canDial: false, dial: null }); }, [can]);
  if (!can) return null;
  return (
    <>
      <IconButton label={t('call.invite')} onClick={() => (me ? openDial() : signIn())} data-action="invite" className={cx(className, call.status === 'on' && 'text-pri hover:text-pri')}><Phone size={19} /></IconButton>
      {dial && me && <DialDialog call={call} gameId={gameId} gameRoom={gameRoom} ticked={dial} onClose={() => usePeople.setState({ dial: null })} />}
    </>
  );
}

/** One person in the call: the camera picture when there is one, otherwise the first letter of the name. */
function Tile({ person, own }: { person: Participant; own: boolean }) {
  const t = useT();
  const video = useRef<HTMLVideoElement | null>(null);
  const pub = [...person.videoTrackPublications.values()].find((p) => p.source === 'camera');
  const track: Track | undefined = pub && !pub.isMuted ? pub.track : undefined;
  useEffect(() => {
    const el = video.current;
    if (!el || !track) return;
    track.attach(el);
    return () => { track.detach(el); };
  }, [track]);
  const name = person.name || person.identity;
  return (
    <div data-tile={person.identity} data-video={track ? 'on' : 'off'}
      className={cx('relative aspect-video overflow-hidden rounded-2xl border bg-soft transition-colors', person.isSpeaking ? 'border-pri' : 'border-line')}>
      {track
        ? <video ref={video} autoPlay playsInline muted className={cx('h-full w-full object-cover', own && '-scale-x-100')} />
        : <div className="flex h-full w-full items-center justify-center"><span className="flex h-12 w-12 items-center justify-center rounded-full bg-pri/20 text-xl font-semibold text-pri">{name.slice(0, 1).toUpperCase()}</span></div>}
      <span className="absolute inset-x-1.5 bottom-1.5 flex items-center gap-1 text-[12px] text-white">
        <span className="flex min-w-0 items-center gap-1 rounded-full bg-black/60 px-2 py-0.5">
          {!person.isMicrophoneEnabled && <MicOff size={12} className="shrink-0" />}
          <span className="truncate">{own ? t('call.you', { name }) : name}</span>
        </span>
      </span>
    </div>
  );
}

/**
 * The call beside the game, in place of what stands there otherwise: everyone's tile like in a video meeting, and
 * the member's own switches. Before the call it shows an invitation that waits to be taken up.
 */
export function CallPanel({ call, gameId, gameRoom }: { call: Call; gameId: string; gameRoom?: string | null }) {
  const t = useT();
  const [plus, setPlus] = useState(false);
  const [busy, setBusy] = useState(false);
  const [leaving, setLeaving] = useState(false);
  const rung = usePeople((x) => x.calling);
  const room = call.room;
  if (call.status !== 'on' || !room) {
    return (
      <div className="rounded-3xl border border-line bg-panel p-4" data-call="invited">
        <h2 className="font-semibold">{t('call.invitedTitle')}</h2>
        <p className="mt-1 text-[14px] text-dim">{t('call.invitedText')}</p>
        {call.problem && <p className="mt-2 text-[14px] text-err" data-call-problem>{call.problem}</p>}
        <Button kind="primary" className="mt-3" disabled={call.status === 'joining'} onClick={() => void call.join(call.invited)}><Mic size={16} />{call.status === 'joining' ? t('call.joining') : t('call.join')}</Button>
      </div>
    );
  }
  const me = room.localParticipant;
  const people: Participant[] = [me, ...room.remoteParticipants.values()];
  const micOn = me.isMicrophoneEnabled, camOn = me.isCameraEnabled;
  // Friends who were called and are not in yet. Someone who accepted shows up as a tile a moment later.
  const said: Record<string, string> = { ringing: t('call.stateRinging'), declined: t('call.stateDeclined'), missed: t('call.stateMissed') };
  const calling = rung.filter((c) => said[c.state] && !room.remoteParticipants.has(c.id));
  const mic = async () => { try { await me.setMicrophoneEnabled(!micOn); } catch { toast(t('call.noMicrophone'), true); } };
  const cam = async () => {
    if (!call.camera) { setPlus(true); return; }
    setBusy(true);
    try {
      // A small picture on purpose: the call server is shared, and beside a game nobody needs more.
      if (camOn) await me.setCameraEnabled(false);
      else await me.setCameraEnabled(true, { resolution: { width: 320, height: 180, frameRate: 15 } }, { simulcast: false, videoEncoding: { maxBitrate: 150_000, maxFramerate: 15 } });
    } catch { toast(t('call.noCamera'), true); }
    setBusy(false);
  };
  return (
    <div className="rounded-3xl border border-line bg-panel p-3" data-call="on" data-code={call.code} data-people={people.length}>
      <div className="mb-2 flex items-center justify-between gap-2 px-1">
        <h2 className="font-semibold">{t('call.title')}</h2>
        <span className="num text-[13px] text-dim">{t('call.count', { count: people.length, max: call.max })}</span>
      </div>
      <div className={cx('grid gap-2', people.length > 1 ? 'grid-cols-2 lg:grid-cols-1 xl:grid-cols-2' : 'grid-cols-1')}>
        {people.map((p) => <Tile key={p.identity} person={p} own={p === me} />)}
      </div>
      {!!calling.length && (
        <ul className="mt-2 space-y-1 px-1 text-[13px]">
          {calling.map((c) => (
            <li key={c.id} data-calling={c.state} className="flex items-center gap-2 text-dim">
              <Phone size={13} className={cx('shrink-0', c.state === 'ringing' && 'animate-pulse text-pri')} /><span className="min-w-0 flex-1 truncate">{c.name}</span><span className="shrink-0">{said[c.state]}</span>
            </li>
          ))}
        </ul>
      )}
      {people.length === 1 && !calling.length && <p className="mt-2 px-1 text-[13px] text-dim">{t('call.waiting')}</p>}
      <div className="mt-3 flex items-center justify-center gap-1">
        <IconButton label={micOn ? t('call.micOff') : t('call.micOn')} onClick={mic} data-call-mic={micOn ? 'on' : 'off'} className={cx(!micOn && 'text-err hover:text-err')}>{micOn ? <Mic size={19} /> : <MicOff size={19} />}</IconButton>
        <IconButton label={camOn ? t('call.camOff') : t('call.camOn')} onClick={cam} disabled={busy} data-call-cam={camOn ? 'on' : 'off'}>{camOn ? <Video size={19} /> : <VideoOff size={19} />}</IconButton>
        {people.length < call.max && <IconButton label={t('call.addPeople')} onClick={() => openDial()} data-call-add><UserPlus size={19} /></IconButton>}
        <IconButton label={t('call.copyLink')} onClick={() => copyText(inviteLink(gameId, call.code, gameRoom), t('call.linkCopied'))}><Link2 size={19} /></IconButton>
        <IconButton label={t('call.leave')} onClick={() => setLeaving(true)} data-call-leave className="text-err hover:text-err"><PhoneOff size={19} /></IconButton>
      </div>
      {!call.camera && <button type="button" onClick={() => setPlus(true)} className="mt-2 flex w-full items-center justify-center gap-1.5 rounded-full px-3 py-1.5 text-[13px] text-dim transition hover:bg-soft hover:text-ink"><Sparkles size={14} />{t('call.cameraNeedsPlus')}</button>}
      {plus && <PlusDialog onClose={() => setPlus(false)} />}
      {leaving && (
        <Modal title={t('call.leaveTitle')} onClose={() => setLeaving(false)}
          footer={<><Button onClick={() => setLeaving(false)}>{t('common.cancel')}</Button><Button kind="danger" onClick={call.leave} data-call-leave-yes><PhoneOff size={16} />{t('call.leave')}</Button></>}>
          <p className="text-dim">{t('call.leaveText')}</p>
        </Modal>
      )}
    </div>
  );
}

interface PlusState { open: boolean; priceUsd: number; plus: { until: string; ending: boolean } | null }

/** The subscription: what it gives and costs, the way to the payment page, and for a subscriber the way to stop it. */
export function PlusDialog({ onClose }: { onClose: () => void }) {
  const t = useT();
  const { lang } = useLang();
  const { me, signIn } = useSession();
  const state = useApi<PlusState>('/plus');
  const [busy, setBusy] = useState(false);
  const mine = state.data?.plus;
  const subscribe = async () => {
    if (!me) { signIn(); return; }
    setBusy(true);
    try { location.href = (await api<{ url: string }>('/plus/subscribe', { from: location.pathname + location.search })).url; }
    catch (e) { toast(errorText(e, t), true); setBusy(false); }
  };
  const change = async (what: 'stop' | 'resume') => {
    setBusy(true);
    try { await api('/plus/' + what, {}); state.reload(); toast(what === 'stop' ? t('plus.stopped') : t('plus.resumed')); }
    catch (e) { toast(errorText(e, t), true); }
    setBusy(false);
  };
  const day = (iso: string) => new Date(iso).toLocaleDateString(lang, { year: 'numeric', month: 'long', day: 'numeric' });
  return (
    <Modal title="Nendory Plus" onClose={onClose} wide
      footer={!state.data ? undefined : mine
        ? (mine.ending
          ? <Button kind="primary" disabled={busy} onClick={() => void change('resume')}>{t('plus.resume')}</Button>
          : <Button disabled={busy} onClick={() => void change('stop')}>{t('plus.stop')}</Button>)
        : <Button kind="primary" disabled={busy || !state.data.open} onClick={() => void subscribe()} data-plus-subscribe>{t('plus.subscribe', { price: state.data.priceUsd })}</Button>}>
      {!state.data ? <div className="py-6 text-center text-dim">{t('common.loading')}</div> : (
        // One sentence a line from the tablet width up; a phone is too narrow for that and wraps.
        <div className="space-y-3 text-[15px] sm:whitespace-nowrap" data-plus={mine ? 'yes' : 'no'}>
          <p>{t('plus.what')}</p>
          <p>{t('plus.noAds')}</p>
          <p className="text-dim">{t('plus.voiceIsFree')}</p>
          {mine
            ? <p className="rounded-2xl border border-line px-3 py-2 text-[14px]">{mine.ending ? t('plus.endsOn', { day: day(mine.until) }) : t('plus.renewsOn', { day: day(mine.until) })}</p>
            : state.data.open
              ? <div className="text-[14px] text-dim"><p>{t('plus.terms', { price: state.data.priceUsd })}</p><p>{t('plus.termsStop')}</p></div>
              : <p className="text-[14px] text-dim">{t('plus.notOpen')}</p>}
        </div>
      )}
    </Modal>
  );
}

/**
 * A subscriber coming back from the payment page carries `plus=<page id>` in the address: the server is asked
 * what came of it, `done` is called when the subscription stands (a failed payment is said in a toast), and the
 * address is tidied so that a reload does not ask again.
 */
export function usePlusReturn(done?: () => void) {
  const t = useT();
  const { me } = useSession();
  const asked = useRef(false);
  useEffect(() => {
    const at = new URL(location.href);
    const session = at.searchParams.get('plus');
    if (!session || !me || asked.current) return;
    asked.current = true;
    at.searchParams.delete('plus');
    history.replaceState(history.state, '', at.pathname + at.search + at.hash);
    api<{ ok: boolean }>('/plus/confirm', { session })
      .then((r) => { if (r.ok) done?.(); else toast(t('plus.notPaid'), true); })
      .catch((e) => toast(errorText(e, t), true));
  }, [me]);
}
