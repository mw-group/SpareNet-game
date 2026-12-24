// The workbench of one game: everything that was done to make it, laid out on a canvas the creator can move
// around. Each run (the first generation, then every change) is a row of boxes from the creator's words to a
// game that can be played right here. The program itself is never shown, only what was done to it.

import { Check, CircleAlert, CircleDashed, Code2, Hammer, Lightbulb, Loader, MessageSquareText, Music, Palette, Pencil, Play, Send, ShieldCheck, Volume2, type LucideIcon } from 'lucide-react';
import { useCallback, useEffect, useMemo, useState, type ReactNode } from 'react';
import { useSession } from '../account';
import { ApiError, api, errorText } from '../api';
import { Canvas, type CanvasEdge, type CanvasNode } from '../canvas';
import { STATUS_TONE, statusName, usd, type Game } from '../data';
import { useLang, useT, type T } from '../i18n';
import { navigate } from '../router';
import { Button, Empty, Modal, Pill, cx, inputClass, playUrl, toast } from '../ui';
import { ERROR_TEXT, eventText, type JobEvent } from './studio';

type Texts = Partial<Record<string, string>>;
interface Run { id: number; kind: 'generate' | 'edit'; status: 'queued' | 'running' | 'done' | 'failed'; step: string | null; error: string | null; ask: string; costMicro: number; events: JobEvent[] }
interface Board {
  game: Game; creditMicro: number; jobs: Run[];
  plan: { title?: Texts; blurb?: Texts; loop?: string; end?: string; score?: string; difficulty?: string; actions: { name?: string; does?: string }[]; scenes: { name?: string; what?: string }[] } | null;
  art: { style?: string; view?: string; palette: { hex?: string; role?: string }[]; images: Item[]; sounds: Item[]; music: Item | null } | null;
  assets: { kind: string; name: string; file: string }[];
}
interface Item { name: string; for?: string; prompt?: string }
type Tone = NonNullable<CanvasNode['tone']>;

const STAGES = ['plan', 'art', 'code', 'build'] as const;
const active = (r: Run) => r.status === 'queued' || r.status === 'running';

/** How far a run is: the tone of each of its four stages. */
function tones(r: Run): Record<(typeof STAGES)[number], Tone> {
  const has = (step: string, code: string) => r.events.some((e) => e.step === step && e.code === code);
  const done = [has('plan', 'done') || has('plan', 'read'), has('code', 'start'), has('build', 'start'), r.status === 'done'];
  if (r.status === 'done') done.fill(true);
  const at = done.indexOf(false);
  const out = {} as Record<(typeof STAGES)[number], Tone>;
  STAGES.forEach((s, i) => { out[s] = done[i] ? 'done' : i === at && r.status === 'failed' ? 'bad' : i === at && r.status === 'running' ? 'now' : 'wait'; });
  return out;
}

/** The top line of a box: what it is, and how it stands. */
function Head({ icon: Icon, title, tone, right }: { icon: LucideIcon; title: string; tone: Tone; right?: ReactNode }) {
  return (
    <div className="flex items-center gap-2 border-b border-line px-3 py-2.5">
      <span className={cx('inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-lg', tone === 'done' ? 'bg-ok/20 text-ok' : tone === 'now' ? 'bg-pri text-pri-ink' : tone === 'bad' ? 'bg-err/20 text-err' : 'bg-soft text-dim')}><Icon size={16} /></span>
      <span className="min-w-0 flex-1 truncate font-medium">{title}</span>
      {right}
      {tone === 'done' ? <Check size={16} className="shrink-0 text-ok" /> : tone === 'now' ? <Loader size={16} className="shrink-0 animate-spin text-pri" style={{ animationDuration: '2.4s' }} />
        : tone === 'bad' ? <CircleAlert size={16} className="shrink-0 text-err" /> : <CircleDashed size={16} className="shrink-0 text-mute" />}
    </div>
  );
}
const Body = ({ children, className }: { children: ReactNode; className?: string }) => <div data-canvas-own-wheel className={cx('h-[calc(100%-49px)] overflow-y-auto p-3 text-[13px] leading-relaxed', className)}>{children}</div>;
const Waiting = ({ text }: { text: string }) => <div className="text-mute">{text}</div>;
function Fact({ label, children }: { label: string; children: ReactNode }) {
  if (!children) return null;
  return <div className="mt-2 first:mt-0"><div className="text-xs text-mute">{label}</div><div className="text-dim">{children}</div></div>;
}
/** What the steps of one stage said so far, oldest first. */
function Lines({ run, steps }: { run: Run; steps: string[] }) {
  const t = useT();
  const lang = useLang().lang;
  const lines = run.events.filter((e) => steps.includes(e.step)).map((e) => ({ id: e.id, text: e.code === 'files' ? t('board.wroteFiles', e.data) : eventText(e, t, lang) })).filter((l) => l.text);
  return <ol className="space-y-1">{lines.map((l, i) => <li key={l.id} className={i === lines.length - 1 ? 'text-ink' : 'text-dim'}>{l.text}</li>)}</ol>;
}

export function BoardPage({ id }: { id: string }) {
  const t = useT();
  const lang = useLang().lang;
  const { reload: reloadMe } = useSession();
  const [board, setBoard] = useState<Board | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  const [turn, setTurn] = useState(0);
  const [ask, setAsk] = useState('');
  const [busy, setBusy] = useState(false);
  const [shown, setShown] = useState<Item | null>(null);

  // Asked again every moment while something is being made, and once more whenever something was sent.
  useEffect(() => {
    let alive = true, timer: ReturnType<typeof setTimeout> | undefined;
    const load = async () => {
      let again = false;
      try {
        const b = await api<Board>(`/studio/games/${id}/board`);
        if (!alive) return;
        setBoard(b); setError(null);
        again = b.jobs.some(active);
      } catch (e) { if (alive) { setError(e as ApiError); again = (e as ApiError).status === 0; } }
      if (alive && again) timer = setTimeout(load, 1500);
    };
    void load();
    return () => { alive = false; clearTimeout(timer); };
  }, [id, turn]);

  const working = !!board?.jobs.some(active);
  const lastStatus = board?.jobs[board.jobs.length - 1]?.status;
  // The credit in the page frame follows once a run has been paid for.
  useEffect(() => { if (lastStatus === 'done') reloadMe(); }, [lastStatus, reloadMe]);

  const send = useCallback(async () => {
    if (ask.trim().length < 4) { toast(t('studio.sayWhatShouldChange'), true); return; }
    setBusy(true);
    try { await api(`/studio/games/${id}/edit`, { ask: ask.trim() }); setAsk(''); setTurn((n) => n + 1); }
    catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  }, [ask, id, t]);
  const submit = useCallback(async () => {
    try { await api(`/studio/games/${id}/submit`, {}); toast(t('studio.sentForReview')); setTurn((n) => n + 1); } catch (e) { toast(errorText(e, t), true); }
  }, [id, t]);

  const file = useCallback((path: string) => `/api/studio/games/${id}/files/assets/${path}`, [id]);
  const listen = useCallback((path: string) => { void new Audio(file(path)).play().catch(() => toast(t('board.cannotPlaySound'), true)); }, [file, t]);

  const { nodes, edges } = useMemo(() => {
    const nodes: CanvasNode[] = [], edges: CanvasEdge[] = [];
    if (!board) return { nodes, edges };
    const { game, plan, art } = board;
    const say = (v?: Texts) => v?.[lang] ?? v?.en ?? '';
    let y = 0;
    board.jobs.forEach((run, index) => {
      const k = `r${run.id}-`, tone = tones(run), first = run.kind === 'generate', last = index === board.jobs.length - 1;
      const line = (from: string, to: string) => { const target = nodes.find((n) => n.id === k + to); edges.push({ from: k + from, to: k + to, tone: target?.tone === 'done' ? 'done' : target?.tone === 'now' ? 'now' : 'wait' }); };

      nodes.push({ id: k + 'ask', x: 0, y, w: 260, h: 170, tone: 'done', content: (
        <>
          <Head icon={first ? Lightbulb : Pencil} title={first ? t('board.idea') : t('board.change', { n: index + 1 })} tone="done" />
          <Body>
            <div className="whitespace-pre-wrap text-ink">{run.ask}</div>
            <div className="num mt-2 text-xs text-mute" data-run-cost>{t('board.spent', { cost: usd(run.costMicro) })}</div>
          </Body>
        </>
      ) });

      nodes.push({ id: k + 'plan', x: 320, y, w: 320, h: first ? 320 : 130, tone: tone.plan, content: (
        <>
          <Head icon={MessageSquareText} title={t('studio.plan')} tone={tone.plan} />
          <Body>
            {!first ? <Lines run={run} steps={['plan']} /> : tone.plan !== 'done' || !plan ? <Waiting text={tone.plan === 'now' ? t('job.planStart') : t('board.notYet')} /> : (
              <>
                <div className="text-base font-semibold text-ink">{say(plan.title)}</div>
                <div className="text-dim">{say(plan.blurb)}</div>
                <Fact label={t('board.howToPlay')}>{plan.loop}</Fact>
                <Fact label={t('board.howItEnds')}>{plan.end}</Fact>
                <Fact label={t('board.difficulty')}>{plan.difficulty}</Fact>
                <Fact label={t('board.controls')}>{plan.actions.length ? plan.actions.map((a) => a.does).filter(Boolean).join(' / ') : null}</Fact>
              </>
            )}
          </Body>
        </>
      ) });
      line('ask', 'plan');

      // The pictures of this run: the whole list for the first one, later only what a change added.
      const drawn = new Set(run.events.filter((e) => e.step === 'art' && e.code === 'image').map((e) => String(e.data.name)));
      const failed = new Set(run.events.filter((e) => e.step === 'art' && e.code === 'image_failed').map((e) => String(e.data.name)));
      const listed = run.events.find((e) => e.step === 'art' && e.code === 'listed');
      const wanted = first && Number(listed?.data.images ?? 0) > 0 ? art?.images ?? [] : (art?.images ?? []).filter((i) => drawn.has(i.name) || failed.has(i.name));
      const sounds = first && tone.art !== 'wait' && listed ? [...(art?.sounds ?? []), ...(art?.music ? [art.music] : [])] : [];
      const made = (kind: string, name: string) => board.assets.find((a) => a.name === name && (kind === 'image' ? a.kind === 'image' : a.kind !== 'image'));

      nodes.push({ id: k + 'art', x: 700, y, w: 300, h: first ? 320 : 130, tone: tone.art, content: (
        <>
          <Head icon={Palette} title={t('studio.artAndSound')} tone={tone.art} />
          <Body>
            {!first ? <Lines run={run} steps={['art']} /> : !listed || !art ? <Waiting text={tone.art === 'now' ? t('job.artStart') : t('board.notYet')} /> : (
              <>
                <Fact label={t('board.style')}>{art.style}</Fact>
                <Fact label={t('board.view')}>{art.view}</Fact>
                {art.palette.length > 0 && <div className="mt-2 flex flex-wrap gap-1.5">{art.palette.map((c, i) => <span key={i} title={c.role} className="h-6 w-6 rounded-md border border-line" style={{ background: /^#[0-9a-f]{3,8}$/i.test(c.hex ?? '') ? c.hex : 'transparent' }} />)}</div>}
                <div className="mt-2 text-dim">{t('board.listCounts', { images: wanted.length, sounds: sounds.length })}</div>
                {wanted.length === 0 && <div className="mt-1 text-mute">{t('board.drawnWithShapes')}</div>}
              </>
            )}
          </Body>
        </>
      ) });
      line('plan', 'art');

      wanted.forEach((item, i) => {
        const ready = !!made('image', item.name), bad = failed.has(item.name);
        nodes.push({ id: `${k}img-${item.name}`, x: 1060 + (i % 2) * 156, y: y + Math.floor(i / 2) * 166, w: 140, h: 150, tone: ready ? 'done' : bad ? 'bad' : tone.art === 'now' ? 'now' : 'wait', content: (
          <button type="button" data-tile="image" disabled={!ready} onClick={() => setShown(item)} className="flex h-full w-full flex-col text-left">
            <span className="flex min-h-0 flex-1 items-center justify-center bg-soft">
              {ready ? <img src={file(`img/${item.name}.png`)} alt={item.name} className="fade-in max-h-full max-w-full object-contain" /> : bad ? <CircleAlert size={22} className="text-err" /> : <CircleDashed size={22} className="text-mute" />}
            </span>
            <span className="truncate px-2 py-1.5 text-xs text-dim">{item.name}</span>
          </button>
        ) });
      });
      const imageRows = Math.ceil(wanted.length / 2);
      sounds.forEach((item, i) => {
        const a = made('sound', item.name);
        nodes.push({ id: `${k}snd-${item.name}`, x: 1060, y: y + imageRows * 166 + i * 62, w: 296, h: 50, tone: a ? 'done' : tone.art === 'now' ? 'now' : 'wait', content: (
          <div className="flex h-full items-center gap-2 px-2" data-tile="sound">
            <button type="button" aria-label={t('board.listen')} title={item.prompt} disabled={!a} onClick={() => a && listen(a.file)}
              className={cx('inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-full', a ? 'bg-pri-s text-pri hover:bg-pri hover:text-pri-ink' : 'bg-soft text-mute')}>{a?.kind === 'music' ? <Music size={15} /> : <Volume2 size={15} />}</button>
            <span className="min-w-0 flex-1 truncate text-[13px]">{item.name}</span>
            <span className="max-w-28 truncate text-xs text-mute">{item.for}</span>
          </div>
        ) });
      });
      const tiles = nodes.filter((n) => n.id.startsWith(k + 'img-') || n.id.startsWith(k + 'snd-')).map((n) => n.id.slice(k.length));

      nodes.push({ id: k + 'code', x: 1420, y, w: 300, h: 240, tone: tone.code, content: (
        <>
          <Head icon={Code2} title={t('common.program')} tone={tone.code} />
          <Body>{tone.code === 'wait' ? <Waiting text={t('board.notYet')} /> : <Lines run={run} steps={['code']} />}</Body>
        </>
      ) });
      nodes.push({ id: k + 'build', x: 1780, y, w: 280, h: 240, tone: tone.build, content: (
        <>
          <Head icon={Hammer} title={t('studio.build')} tone={tone.build} />
          <Body>
            {tone.build === 'now' && <div className="mb-3 h-1.5 overflow-hidden rounded-full bg-line"><div className="calm-bar h-full w-2/5 rounded-full bg-pri" /></div>}
            {tone.build === 'wait' ? <Waiting text={t('board.notYet')} /> : <Lines run={run} steps={['build']} />}
            {run.status === 'failed' && <div className="mt-2 text-err" data-run-error>{t(ERROR_TEXT[run.error ?? ''] ?? 'studio.theGenerationFailedNothing')}</div>}
          </Body>
        </>
      ) });
      for (const tile of tiles) { line('art', tile); edges.push({ from: k + tile, to: k + 'code', tone: tone.code === 'wait' ? 'wait' : 'done' }); }
      if (tiles.length === 0) line('art', 'code');
      line('code', 'build');

      let tall = Math.max(first ? 320 : 240, imageRows * 166 + sounds.length * 62);
      if (last) {
        const [gw, gh] = game.screen, wide = gw >= gh, w = wide ? 520 : 300, h = Math.round((w * gh) / gw) + 49;
        const ready = game.playable && run.status !== 'running';
        nodes.push({ id: k + 'play', x: 2120, y, w, h, tone: ready ? 'done' : 'wait', content: (
          <>
            <Head icon={Play} title={t('studio.tryIt')} tone={ready ? 'done' : 'wait'} right={ready ? <button type="button" className="text-xs text-pri hover:underline" onClick={() => navigate('/g/' + game.id)}>{t('board.openGamePage')}</button> : null} />
            <div className="h-[calc(100%-49px)] bg-black" data-canvas-own-wheel>
              {ready ? <iframe key={run.id + run.status} data-board-game src={playUrl(game.id, 'index.html') + '?v=' + run.id} title={game.title} allow="fullscreen; gamepad; autoplay" sandbox="allow-scripts allow-same-origin allow-pointer-lock" className="h-full w-full border-0" />
                : <div className="flex h-full items-center justify-center p-4 text-center text-[13px] text-mute">{working ? t('board.playWhenBuilt') : t('studio.notBuiltYet')}</div>}
            </div>
          </>
        ) });
        line('build', 'play');
        const reviewable = game.playable && !working && (game.status === 'draft' || game.status === 'rejected' || game.status === 'unlisted');
        nodes.push({ id: k + 'review', x: 2120 + w + 60, y, w: 270, h: 210, tone: game.status === 'listed' ? 'done' : game.status === 'review' ? 'now' : game.status === 'rejected' ? 'bad' : 'wait', content: (
          <>
            <Head icon={ShieldCheck} title={t('board.review')} tone={game.status === 'listed' ? 'done' : game.status === 'review' ? 'now' : game.status === 'rejected' ? 'bad' : 'wait'} />
            <Body>
              <Pill tone={STATUS_TONE[game.status]}>{statusName(game.status, t)}</Pill>
              {game.status === 'rejected' && game.reviewNote && <div className="mt-2 text-dim">{game.reviewNote}</div>}
              <div className="mt-2 text-dim">{t(game.status === 'review' ? 'board.inReview' : game.status === 'listed' ? 'board.isListed' : 'board.whenHappy')}</div>
              {reviewable && <Button kind="primary" size="sm" className="mt-3" data-action="submit" onClick={submit}><Send size={15} />{t('studio.submit')}</Button>}
            </Body>
          </>
        ) });
        line('play', 'review');
        tall = Math.max(tall, h);
      }
      y += tall + 90;
    });
    return { nodes, edges };
  }, [board, lang, t, file, listen, submit, working]);

  if (!board) return <Empty>{error ? errorText(error, t) : t('common.loading')}</Empty>;
  const total = board.jobs.reduce((n, r) => n + r.costMicro, 0);
  return (
    <div className="flex h-[calc(100dvh-7.5rem)] min-h-[520px] flex-col gap-3 max-sm:h-auto" data-board>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="min-w-0">
          <h1 className="truncate text-xl font-semibold tracking-tight">{board.game.title}</h1>
          <p className="text-[13px] text-dim">{t('board.sub')}</p>
        </div>
        <div className="flex flex-wrap items-center gap-2 text-[13px]">
          <Pill tone={STATUS_TONE[board.game.status]}>{statusName(board.game.status, t)}</Pill>
          <span className="num rounded-full bg-soft px-3 py-1 text-dim" data-board-total>{t('board.spentInAll', { cost: usd(total) })}</span>
          <Button size="sm" onClick={() => navigate('/studio/games')}>{t('common.myGames')}</Button>
        </div>
      </div>
      <Canvas id={'game:' + id} nodes={nodes} edges={edges} className="min-h-0 flex-1" />
      <form className="flex items-end gap-2" onSubmit={(e) => { e.preventDefault(); void send(); }}>
        <textarea value={ask} onChange={(e) => setAsk(e.target.value)} rows={1} maxLength={2000} disabled={working || busy || !board.game.playable} data-board-ask
          onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); void send(); } }}
          placeholder={working ? t('board.waitForThisRun') : board.game.playable ? t('board.askForAChange') : t('board.changeAfterFirstBuild')} className={cx(inputClass, 'h-11 min-h-11 flex-1 resize-none py-2.5')} />
        <Button kind="primary" type="submit" disabled={working || busy || !board.game.playable}><Send size={16} />{t('studio.sendToTheAi')}</Button>
      </form>
      {shown && (
        <Modal title={shown.name} onClose={() => setShown(null)} wide footer={<Button onClick={() => setShown(null)}>{t('common.close')}</Button>}>
          <div className="flex justify-center rounded-xl bg-soft p-4"><img src={file(`img/${shown.name}.png`)} alt={shown.name} className="max-h-[50vh] max-w-full object-contain" /></div>
          {shown.for && <p className="mt-3 text-dim">{shown.for}</p>}
          {shown.prompt && <p className="mt-2 text-[13px] text-mute">{shown.prompt}</p>}
        </Modal>
      )}
    </div>
  );
}
