// Creator studio: make a game from one sentence, manage games and assets, see credit and earnings.

import {
  ChartColumn, Check, CircleDashed, Code2, Eye, EyeOff, FileAudio, FileImage, FileJson, Film, Hammer, ImagePlus, Lightbulb, Loader, Music, Palette, Pencil,
  Play, Search, Send, Sparkles, Upload, Wand2, type LucideIcon,
} from 'lucide-react';
import { useEffect, useMemo, useState, type FormEvent } from 'react';
import { useSession } from '../account';
import { api, errorText, useApi } from '../api';
import { CATEGORIES, STATUS_TONE, categoryName, day, statusName, usd, type Game, type GameStatus } from '../data';
import { MAX_TAGS, TagPicker, type Tag } from '../tags';
import { compact, useLang, useT, type Key, type T } from '../i18n';
import { navigate } from '../router';
import { Button, Card, Cover, Empty, Field, Modal, PageHead, Pager, Pill, Select, Stat, Table, cx, inputClass, toast, usePaged } from '../ui';

interface Job { id: number; game_id: string; kind: string; status: 'queued' | 'running' | 'done' | 'failed'; step: string | null; error: string | null }
/** One line of what a job did. The server sends a code; the words are ours, in the reader's language. */
interface JobEvent { id: number; step: string; code: string; data: Record<string, string | number>; at: string }

const EVENT_TEXT: Record<string, Key> = {
  'plan.start': 'job.planStart', 'plan.done': 'job.planDone', 'plan.read': 'job.planRead',
  'art.start': 'job.artStart', 'art.listed': 'job.artListed', 'art.image': 'job.artImage', 'art.image_failed': 'job.artImageFailed',
  'art.sounds': 'job.artSounds', 'art.sound_failed': 'job.artSoundFailed',
  'code.start': 'job.codeStart', 'code.check': 'job.codeCheck', 'code.fix': 'job.codeFix',
  'build.start': 'job.buildStart', 'build.rebuild': 'job.buildStart', 'build.repair': 'job.buildRepair', 'build.review': 'job.buildReview', 'build.unchanged': 'job.unchanged',
};
const ERROR_TEXT: Record<string, Key> = {
  limit: 'job.errLimit', total: 'job.errTotal', credit: 'job.errCredit', time: 'job.errTime', declined: 'job.errDeclined', code: 'job.errCode',
  build: 'job.errBuild', answer: 'job.errService', service: 'job.errService', cancelled: 'job.errCancelled', interrupted: 'job.errInterrupted',
};

/** The words for one line of progress, or nothing for a line that is not shown. */
function eventText(e: JobEvent, t: T, lang: string): string | null {
  if (e.code === 'reviewed') return t(e.data.verdict === 'pass' ? 'job.reviewedPass' : 'job.reviewedOther');
  // What the model says it changed comes in all three languages.
  if (e.code === 'summary') return String(e.data[lang] ?? e.data.en ?? '');
  const key = EVENT_TEXT[`${e.step}.${e.code}`];
  // A title comes in all three languages too; the reader gets their own.
  return key ? t(key, { ...e.data, ...(e.data[lang] && e.code === 'done' ? { title: e.data[lang] } : {}) }) : null;
}

/** A job and what it did so far. Asks the server every moment while the job is under way, only for what is new. */
function useJob(id: number | null) {
  const [state, set] = useState<{ job: Job | null; events: JobEvent[] }>({ job: null, events: [] });
  useEffect(() => {
    set({ job: null, events: [] });
    if (id === null) return;
    let alive = true, last = 0, timer: ReturnType<typeof setTimeout> | undefined;
    const ask = async () => {
      let over = false;
      try {
        const r = await api<{ job: Job; events: JobEvent[] }>(`/studio/jobs/${id}?after=${last}`);
        if (!alive) return;
        if (r.events.length) last = r.events[r.events.length - 1].id;
        set((s) => ({ job: r.job, events: [...s.events, ...r.events] }));
        over = r.job.status === 'done' || r.job.status === 'failed';
      } catch { /* The next round asks again. */ }
      if (alive && !over) timer = setTimeout(ask, 1500);
    };
    void ask();
    return () => { alive = false; clearTimeout(timer); };
  }, [id]);
  return state;
}

function JobLog({ events }: { events: JobEvent[] }) {
  const t = useT();
  const lang = useLang().lang;
  const lines = events.map((e) => ({ id: e.id, text: eventText(e, t, lang) })).filter((l) => l.text);
  if (lines.length === 0) return null;
  return (
    <Card className="mt-3 max-h-64 overflow-y-auto p-4">
      <ol className="space-y-1.5 text-[14px]">
        {lines.map((l, i) => (
          <li key={l.id} className={cx('flex gap-3', i === lines.length - 1 ? 'text-ink' : 'text-dim')}>
            <span className="num w-6 shrink-0 text-right text-mute">{i + 1}</span><span className="min-w-0 break-words">{l.text}</span>
          </li>
        ))}
      </ol>
    </Card>
  );
}

// ───────── New game ─────────

interface Step { id: string; icon: LucideIcon; title: string; detail: string; who: string }

function steps(t: T): Step[] {
  return [
    { id: 'plan', icon: Lightbulb, title: t('studio.plan'), detail: t('studio.rulesGoalsDifficultyCurve'), who: 'Claude' },
    { id: 'art', icon: Palette, title: t('studio.artAndSound'), detail: t('studio.charactersBackgroundsEffects'), who: 'OpenAI' },
    { id: 'code', icon: Code2, title: t('common.program'), detail: t('studio.gameCodeWrittenAgainst'), who: 'Claude' },
    { id: 'build', icon: Hammer, title: t('studio.build'), detail: t('studio.packagedForWebPhone'), who: t('studio.buildServer') },
    { id: 'try', icon: Play, title: t('studio.tryIt'), detail: t('studio.playItYourselfThen'), who: t('studio.you') },
  ];
}

// Starting points offered under the idea box; the texts are in the language files.
const IDEAS: Key[] = ['studio.ideaFox', 'studio.ideaCafe', 'studio.ideaMeteors', 'studio.ideaGarden'];

export function CreatePage() {
  const t = useT();
  const { reload } = useSession();
  // A sentence typed on the home page waits here, once.
  const [idea, setIdea] = useState(() => { try { const kept = sessionStorage.getItem('mw.idea') ?? ''; sessionStorage.removeItem('mw.idea'); return kept; } catch { return ''; } });
  const [category, setCategory] = useState('casual');
  const [tags, setTags] = useState<Tag[]>([]);
  const [orientation, setOrientation] = useState('portrait');
  const [busy, setBusy] = useState(false);
  const [jobId, setJobId] = useState<number | null>(null);
  const { job, events } = useJob(jobId);
  const list = steps(t);
  // The credit shown in the page frame follows once the job has been paid for.
  useEffect(() => { if (job?.status === 'done') reload(); }, [job?.status, reload]);

  const start = async () => {
    if (idea.trim().length < 4) { toast(t('studio.describeYourGameFirst'), true); return; }
    setBusy(true);
    try {
      const made = await api<{ id: string; job: number }>('/studio/games', { idea: idea.trim(), category, tags, orientation });
      setJobId(made.job);
      reload();
    } catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  };

  const at = !job ? -1 : job.status === 'done' ? list.length - 1 : Math.max(0, list.findIndex((s) => s.id === job.step));
  const locked = busy || (jobId !== null && job?.status !== 'failed' && job?.status !== 'done');

  return (
    <>
      <PageHead title={t('common.newGame')} sub={t('studio.describeItInOne')} />
      <Card className="p-4 sm:p-5">
        <textarea value={idea} onChange={(e) => setIdea(e.target.value)} disabled={locked} rows={3} maxLength={2000}
          placeholder={t('studio.aGameWhere')}
          className="w-full resize-none rounded-xl border border-line bg-panel p-4 text-lg outline-none placeholder:text-mute focus:border-pri" />
        <div className="mt-3 flex flex-wrap gap-2">
          {IDEAS.map((x) => {
            const text = t(x);
            return <button key={x} type="button" disabled={locked} onClick={() => setIdea(text)} className="rounded-full border border-line px-3 py-1.5 text-[13px] text-dim transition hover:border-pri hover:text-ink">{text}</button>;
          })}
        </div>
        <div className="mt-4 rounded-xl border border-line p-3 sm:p-4">
          <div className="mb-3 flex flex-wrap items-baseline gap-x-3 gap-y-1"><span className="font-medium">{t('common.tags')}</span><span className="text-[13px] text-dim">{t('studio.tagsHint')}</span></div>
          <TagPicker value={tags} max={MAX_TAGS} disabled={locked} onChange={setTags} />
        </div>
        <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap gap-2">
            <Select value={category} onChange={setCategory} label={t('studio.type')} className="w-56" options={CATEGORIES.map((c) => ({ value: c, label: categoryName(c, t) }))} />
            <Select value={orientation} onChange={setOrientation} label={t('studio.screen')} className="w-48" options={[
              { value: 'portrait', label: t('common.portrait') },
              { value: 'landscape', label: t('common.landscape') },
            ]} />
          </div>
          <div className="flex items-center gap-3">
            <span className="max-w-56 text-[13px] text-dim">{t('studio.theCostIsTaken')}</span>
            <Button kind="primary" size="lg" disabled={locked} onClick={start}><Wand2 size={18} />{t('studio.generate')}</Button>
          </div>
        </div>
        <p className="mt-3 text-[13px] text-mute" data-prompt-notice>{t('studio.whatYouWriteHere')}</p>
      </Card>

      {job && (
        <Card className={cx('mt-4 flex flex-wrap items-center justify-between gap-3 p-4', job.status === 'failed' ? 'border-err/50' : job.status === 'done' ? 'border-ok/50' : 'border-pri/50')}>
          <div className="flex min-w-0 items-center gap-3">
            {job.status === 'done' ? <Check size={20} className="shrink-0 text-ok" /> : job.status === 'failed' ? <CircleDashed size={20} className="shrink-0 text-err" /> : <Loader size={20} className="shrink-0 animate-spin text-pri" />}
            <span>
              {job.status === 'queued' && t('job.waitingInLine')}
              {job.status === 'running' && t('studio.yourGameIsBeing')}
              {job.status === 'done' && t('studio.yourGameIsReady')}
              {job.status === 'failed' && t(ERROR_TEXT[job.error ?? ''] ?? 'studio.theGenerationFailedNothing')}
            </span>
          </div>
          <div className="flex gap-2">
            {job.status === 'done' && <Button kind="primary" onClick={() => navigate('/g/' + job.game_id)}><Play size={16} />{t('studio.play')}</Button>}
            <Button onClick={() => navigate('/studio/games')}>{t('common.myGames')}</Button>
          </div>
        </Card>
      )}

      <JobLog events={events} />

      <h2 className="mb-3 mt-8 text-lg font-semibold">{t('studio.howYourGameGets')}</h2>
      <div className="grid gap-3 md:grid-cols-5">
        {list.map((s, i) => {
          const live = !!job && job.status === 'running';
          const state = job?.status === 'done' || (live && at > i) ? 'done' : live && at === i ? 'now' : 'wait';
          return (
            <Card key={s.id} className={cx('p-4 transition', state === 'now' && 'border-pri bg-pri-s', state === 'done' && 'border-ok/50')}>
              <div className="flex items-center justify-between">
                <span className={cx('inline-flex h-10 w-10 items-center justify-center rounded-xl', state === 'wait' ? 'bg-soft text-dim' : state === 'now' ? 'bg-pri text-pri-ink' : 'bg-ok/20 text-ok')}><s.icon size={20} /></span>
                {state === 'done' ? <Check size={18} className="text-ok" /> : state === 'now' ? <Loader size={18} className="animate-spin text-pri" /> : <CircleDashed size={18} className="text-mute" />}
              </div>
              <div className="mt-3 font-medium"><span className="num mr-1.5 text-mute">{i + 1}</span>{s.title}</div>
              <div className="mt-1 text-[13px] text-dim">{s.detail}</div>
              <div className="mt-3 text-xs text-mute">{s.who}</div>
            </Card>
          );
        })}
      </div>
    </>
  );
}

// ───────── My games ─────────

export function MyGamesPage() {
  const t = useT();
  const { reload: reloadMe } = useSession();
  const games = useApi<{ games: Game[] }>('/studio/games');
  const [status, setStatus] = useState('all');
  const [editing, setEditing] = useState<Game | null>(null);
  const [takingDown, setTakingDown] = useState<Game | null>(null);
  const rows = useMemo(() => (games.data?.games ?? []).filter((x) => status === 'all' || x.status === status), [games.data, status]);
  const paged = usePaged(rows);

  const act = async (path: string, done: string) => {
    try { await api(path, {}); toast(done); games.reload(); } catch (e) { toast(errorText(e, t), true); }
  };

  return (
    <>
      <PageHead title={t('common.myGames')} sub={t('studio.everyGameYouMake')}>
        <Select value={status} onChange={setStatus} label={t('common.status')} className="w-48" options={[
          { value: 'all', label: t('common.all') },
          ...(['draft', 'review', 'listed', 'rejected', 'unlisted'] as GameStatus[]).map((s) => ({ value: s, label: statusName(s, t) })),
        ]} />
        <Button kind="primary" onClick={() => navigate('/studio')}><Sparkles size={17} />{t('common.newGame')}</Button>
      </PageHead>
      <Card>
        {rows.length ? (
          <>
            <Table head={<tr><th>{t('common.game')}</th><th>{t('common.status')}</th><th className="text-right">{t('common.plays')}</th><th className="text-right">{t('common.earned')}</th><th>{t('studio.updated')}</th><th /></tr>}>
              {paged.rows.map((x) => (
                <tr key={x.id}>
                  <td>
                    <div className="flex items-center gap-3">
                      <Cover id={x.id} colors={x.cover} title="" className="h-11 w-16 shrink-0 rounded-lg" />
                      <div className="min-w-0"><div className="truncate font-medium">{x.title}</div><div className="truncate text-[13px] text-dim">{categoryName(x.category, t)}</div></div>
                    </div>
                  </td>
                  <td>
                    <Pill tone={STATUS_TONE[x.status]}>{statusName(x.status, t)}</Pill>
                    {x.status === 'rejected' && x.reviewNote && <div className="mt-1 max-w-xs text-[13px] text-dim">{x.reviewNote}</div>}
                    {x.status === 'draft' && !x.playable && <div className="mt-1 text-[13px] text-mute">{t('studio.notBuiltYet')}</div>}
                  </td>
                  <td className="num text-right">{compact(x.plays)}</td>
                  <td className="num text-right">{usd(x.earnedMicro ?? 0)}</td>
                  <td className="num text-dim">{day(x.updated)}</td>
                  <td>
                    <div className="flex justify-end gap-1">
                      <Button size="sm" kind="ghost" onClick={() => navigate('/g/' + x.id)}><Eye size={15} />{t('common.open')}</Button>
                      <Button size="sm" kind="ghost" data-action="stats" onClick={() => navigate(`/studio/games/${x.id}/stats`)}><ChartColumn size={15} />{t('studio.data')}</Button>
                      <Button size="sm" onClick={() => setEditing(x)}><Pencil size={15} />{t('studio.edit')}</Button>
                      {x.playable && (x.status === 'draft' || x.status === 'rejected' || x.status === 'unlisted') && (
                        <Button size="sm" kind="primary" onClick={() => act(`/studio/games/${x.id}/submit`, t('studio.sentForReview'))}><Send size={15} />{t('studio.submit')}</Button>
                      )}
                      {x.status === 'listed' && <Button size="sm" kind="danger" onClick={() => setTakingDown(x)}><EyeOff size={15} />{t('studio.takeDown')}</Button>}
                    </div>
                  </td>
                </tr>
              ))}
            </Table>
            <Pager {...paged} />
          </>
        ) : (
          <div className="p-4">
            <Empty>{games.error ? errorText(games.error, t) : games.loading ? t('common.loading') : status === 'all' ? t('studio.youHaveNotMade') : t('studio.noGamesInThis')}</Empty>
          </div>
        )}
      </Card>
      {editing && <EditModal game={editing} onClose={() => setEditing(null)} onSent={() => { setEditing(null); games.reload(); reloadMe(); }} />}
      {takingDown && (
        <Modal title={t('studio.takeThisGameDown')} onClose={() => setTakingDown(null)}
          onSubmit={() => { act(`/studio/games/${takingDown.id}/unlist`, t('studio.takenDown')); setTakingDown(null); }}
          footer={<><Button onClick={() => setTakingDown(null)}>{t('common.cancel')}</Button><Button kind="danger" type="submit">{t('studio.takeDown')}</Button></>}>
          <p className="text-dim">{t('studio.playersWillNoLonger', { title: takingDown.title })}</p>
        </Modal>
      )}
    </>
  );
}

function EditModal({ game, onClose, onSent }: { game: Game; onClose: () => void; onSent: () => void }) {
  const t = useT();
  const [ask, setAsk] = useState('');
  const [busy, setBusy] = useState(false);
  const history = useApi<{ versions: { n: number; prompt: string; created_at: string }[]; job: Job | null }>(`/studio/games/${game.id}/versions`);
  const send = async () => {
    if (ask.trim().length < 4) { toast(t('studio.sayWhatShouldChange'), true); return; }
    setBusy(true);
    try {
      await api(`/studio/games/${game.id}/edit`, { ask: ask.trim() });
      toast(t('studio.changeRequestQueued'));
      onSent();
    } catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  };
  return (
    <Modal title={game.title} onClose={onClose} onSubmit={send} wide
      footer={<><Button onClick={onClose}>{t('common.cancel')}</Button><Button kind="primary" type="submit" disabled={busy}>{t('studio.sendToTheAi')}</Button></>}>
      <Field label={t('studio.whatShouldChange')} hint={t('studio.changesCostCreditLike')}>
        <textarea value={ask} onChange={(e) => setAsk(e.target.value)} rows={4} autoFocus maxLength={2000} placeholder={t('studio.makeTheMeteorsSlower')} className={cx(inputClass, 'h-auto py-3')} />
      </Field>
      <div className="mt-4 text-[13px] text-dim">{t('studio.versions')}</div>
      <ol className="mt-2 space-y-1.5">
        {(history.data?.versions ?? []).map((v) => (
          <li key={v.n} className="flex gap-3 rounded-xl bg-soft px-3 py-2">
            <span className="num shrink-0 text-mute">v{v.n}</span>
            <span className="min-w-0 flex-1 break-words">{v.prompt}</span>
            <span className="num shrink-0 text-[13px] text-mute">{day(v.created_at)}</span>
          </li>
        ))}
      </ol>
      {history.data?.job && history.data.job.status !== 'done' && (
        <p className="mt-3 text-[13px] text-mute">{history.data.job.status === 'failed' ? t('studio.theLastJobFailed') : t('studio.theLastRequestIs')}</p>
      )}
    </Modal>
  );
}

// ───────── Assets ─────────

interface Asset { id: number; name: string; kind: 'image' | 'sheet' | 'sound' | 'music' | 'data'; bytes: number; created_at: string; used: number }

const KIND_ICON: Record<Asset['kind'], LucideIcon> = { image: FileImage, sheet: Film, sound: FileAudio, music: Music, data: FileJson };

function kindName(k: Asset['kind'], t: T) {
  return k === 'image' ? t('studio.image') : k === 'sheet' ? t('studio.animation') : k === 'sound' ? t('studio.sound') : k === 'music' ? t('studio.music') : t('studio.data');
}

function size(bytes: number): string {
  return bytes >= 1048576 ? (bytes / 1048576).toFixed(1) + ' MB' : bytes >= 1024 ? Math.round(bytes / 1024) + ' KB' : bytes + ' B';
}

export function AssetsPage() {
  const t = useT();
  const assets = useApi<{ assets: Asset[] }>('/studio/assets');
  const [kind, setKind] = useState('all');
  const [query, setQuery] = useState('');
  const rows = useMemo(() => (assets.data?.assets ?? []).filter((a) => (kind === 'all' || a.kind === kind) && a.name.toLowerCase().includes(query.toLowerCase())), [assets.data, kind, query]);
  const later = () => toast(t('studio.thisNeedsFileStorage'));
  return (
    <>
      <PageHead title={t('common.assetLibrary')} sub={t('studio.oneAssetCanBe')}>
        <Button onClick={later}><Upload size={17} />{t('studio.upload')}</Button>
        <Button kind="primary" onClick={later}><ImagePlus size={17} />{t('studio.generate2')}</Button>
      </PageHead>
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <div className="flex h-10 min-w-52 flex-1 items-center gap-2 rounded-[10px] border border-line bg-panel px-3 focus-within:border-pri sm:max-w-xs">
          <Search size={16} className="text-mute" />
          <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder={t('studio.searchAssets')} className="w-full bg-transparent outline-none placeholder:text-mute" />
        </div>
        <Select value={kind} onChange={setKind} label={t('studio.type2')} className="w-48" options={[
          { value: 'all', label: t('common.all') },
          ...(['image', 'sheet', 'sound', 'music', 'data'] as Asset['kind'][]).map((k) => ({ value: k, label: kindName(k, t) })),
        ]} />
      </div>
      {rows.length ? (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
          {rows.map((a) => {
            const Icon = KIND_ICON[a.kind];
            return (
              <div key={a.id} className="overflow-hidden rounded-2xl border border-line bg-card">
                <div className="flex aspect-[4/3] items-center justify-center bg-soft"><Icon size={34} className="text-dim" /></div>
                <div className="p-3">
                  <div className="truncate font-medium">{a.name}</div>
                  <div className="mt-1 flex items-center justify-between gap-2 text-[13px] text-dim"><span>{kindName(a.kind, t)} · {size(a.bytes)}</span>
                    <Pill tone={a.used ? 'pri' : 'neutral'}>{t('studio.games', { used: a.used })}</Pill></div>
                </div>
              </div>
            );
          })}
        </div>
      ) : <Empty>{assets.error ? errorText(assets.error, t) : assets.loading ? t('common.loading') : assets.data?.assets.length ? t('studio.noAssetsMatch') : t('studio.noAssetsYetThe')}</Empty>}
    </>
  );
}

// ───────── Earnings ─────────

function reasonName(reason: string, t: T, ref?: string | null): string {
  if (ref?.startsWith('voucher:')) return t('studio.voucherCredit');
  switch (reason) {
    case 'invite': return t('studio.invitationCredit');
    case 'topup': return t('common.topUp');
    case 'generate': return t('studio.generatedAGame');
    case 'edit': return t('studio.changedAGame');
    case 'build': return t('studio.build');
    case 'export': return t('studio.projectExport');
    case 'refund': return t('studio.refund');
    case 'ad': return t('studio.adRevenueShare85');
    case 'pay': return t('studio.paymentShare85');
    case 'payout': return t('studio.paidOut');
    default: return t('common.adjustment');
  }
}

export function EarningsPage() {
  const t = useT();
  const credit = useApi<{ balanceMicro: number; ledger: { delta_micro: number; reason: string; ref: string | null; at: string }[] }>('/studio/credit');
  const earned = useApi<{ unpaidMicro: number; ledger: { title: string; source: string; share_micro: number; at: string }[] }>('/studio/earnings');
  const rows = useMemo(() => [
    ...(credit.data?.ledger ?? []).map((r) => ({ at: r.at, what: reasonName(r.reason, t, r.ref), kind: t('common.credit'), amount: r.delta_micro })),
    ...(earned.data?.ledger ?? []).map((r) => ({ at: r.at, what: `${reasonName(r.source, t)} · ${r.title}`, kind: t('common.earnings'), amount: r.share_micro })),
  ].sort((a, b) => b.at.localeCompare(a.at)), [credit.data, earned.data, t]);
  const paged = usePaged(rows);
  const failed = credit.error ?? earned.error;
  const { reload } = useSession();
  const [code, setCode] = useState('');
  const [busy, setBusy] = useState(false);
  const redeem = async (e: FormEvent) => {
    e.preventDefault();
    if (!code.trim()) return;
    setBusy(true);
    try {
      const r = await api<{ addedMicro: number }>('/vouchers/redeem', { code: code.trim() });
      setCode(''); credit.reload(); await reload();
      toast(t('studio.voucherAdded', { amount: usd(r.addedMicro) }));
    } catch (err) { toast(errorText(err, t), true); } finally { setBusy(false); }
  };
  return (
    <>
      <PageHead title={t('common.creditAndPayouts')} sub={t('studio.creationCreditPaysFor')} />
      <div className="grid gap-3 sm:grid-cols-3">
        <Stat label={t('common.creationCredit')} value={credit.data ? usd(credit.data.balanceMicro) : '—'} hint={t('studio.usedForGeneratingAnd')} />
        <Stat label={t('studio.earningsNotYetPaid')} value={earned.data ? usd(earned.data.unpaidMicro) : '—'} hint={t('studio.yourShareIs85')} />
        <Stat label={t('studio.nextPayout')} value="—" hint={t('studio.payoutsStartOncePayment')} />
      </div>
      <Card className="mt-5 p-4">
        <div className="font-semibold">{t('studio.useAVoucher')}</div>
        <div className="mt-1 text-[14px] text-dim">{t('studio.voucherHint')}</div>
        <form onSubmit={redeem} className="mt-3 flex max-w-md gap-2">
          <input value={code} onChange={(e) => setCode(e.target.value)} spellCheck={false} autoComplete="off" placeholder={t('common.voucherCode')} className={cx(inputClass, 'num')} data-voucher-input />
          <Button kind="primary" type="submit" disabled={busy || !code.trim()}>{t('studio.redeem')}</Button>
        </form>
      </Card>
      <Card className="mt-5">
        <div className="border-b border-line px-4 py-3 font-semibold">{t('studio.history')}</div>
        {rows.length ? (
          <>
            <Table head={<tr><th>{t('common.date')}</th><th>{t('studio.item')}</th><th>{t('studio.account')}</th><th className="text-right">{t('common.amount')}</th></tr>}>
              {paged.rows.map((r, i) => (
                <tr key={i}><td className="num text-dim">{day(r.at)}</td><td>{r.what}</td><td className="text-dim">{r.kind}</td><td className={cx('num text-right', r.amount < 0 ? 'text-dim' : 'text-ok')}>{r.amount < 0 ? '−' : '+'}{usd(Math.abs(r.amount))}</td></tr>
              ))}
            </Table>
            <Pager {...paged} />
          </>
        ) : <div className="p-4"><Empty>{failed ? errorText(failed, t) : credit.loading || earned.loading ? t('common.loading') : t('studio.nothingHereYet')}</Empty></div>}
      </Card>
    </>
  );
}
