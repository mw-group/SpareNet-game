// Creator studio: make a game from one sentence, manage games and assets, see credit and earnings.

import {
  ChartColumn, CreditCard, Eye, EyeOff, FileAudio, FileImage, FileJson, Film, ImagePlus, Music, Search, Send, Sparkles, Trash2, Upload, Volume2, Wand2, Workflow, type LucideIcon,
} from 'lucide-react';
import { useBoards } from '../store/board';
import { useEffect, useMemo, useState, type FormEvent, type ReactNode } from 'react';
import { useSession } from '../account';
import { api, errorText, useApi } from '../api';
import { CATEGORIES, STATUS_TONE, categoryName, day, statusName, usd, type Game, type GameStatus } from '../data';
import { MAX_TAGS, TagPicker, type Tag } from '../tags';
import { compact, useLang, useT, type Key, type T } from '../i18n';
import { navigate } from '../router';
import { UploadModal, hear, ownFile, type Library, type LibraryAsset } from './own';
import { Button, Card, Cover, Empty, Field, Modal, PageHead, Pager, Pill, Select, Stat, Switch, Table, cx, inputClass, toast, usePaged } from '../ui';

interface Job { id: number; game_id: string; kind: string; status: 'queued' | 'running' | 'done' | 'failed'; step: string | null; error: string | null }
/** One line of what a job did. The server sends a code; the words are ours, in the reader's language. */
export interface JobEvent { id: number; step: string; code: string; data: Record<string, string | number>; at: string }

const EVENT_TEXT: Record<string, Key> = {
  'plan.start': 'job.planStart', 'plan.done': 'job.planDone', 'plan.read': 'job.planRead',
  'art.start': 'job.artStart', 'art.listed': 'job.artListed', 'art.image': 'job.artImage', 'art.image_failed': 'job.artImageFailed', 'art.image_again': 'job.artImageAgain', 'art.cover': 'job.artCover', 'art.cover_failed': 'job.artCoverFailed',
  'art.sounds': 'job.artSounds', 'art.sound_failed': 'job.artSoundFailed',
  'sound.start': 'job.soundStart', 'sound.sounds': 'job.artSounds', 'sound.sound_failed': 'job.artSoundFailed',
  'code.start': 'job.codeStart', 'code.check': 'job.codeCheck', 'code.fix': 'job.codeFix',
  'texts.start': 'job.textsStart', 'texts.done': 'job.textsDone', 'texts.failed': 'job.textsFailed',
  'build.start': 'job.buildStart', 'build.rebuild': 'job.buildStart', 'build.repair': 'job.buildRepair', 'build.review': 'job.buildReview', 'build.unchanged': 'job.unchanged',
};
export const ERROR_TEXT: Record<string, Key> = {
  limit: 'job.errLimit', total: 'job.errTotal', credit: 'job.errCredit', time: 'job.errTime', declined: 'job.errDeclined', code: 'job.errCode',
  build: 'job.errBuild', answer: 'job.errService', service: 'job.errService', cancelled: 'job.errCancelled', interrupted: 'job.errInterrupted',
};

/** The words for one line of progress, or nothing for a line that is not shown. */
export function eventText(e: JobEvent, t: T, lang: string): string | null {
  if (e.code === 'reviewed') return t(e.data.verdict === 'pass' ? 'job.reviewedPass' : 'job.reviewedOther');
  // What the model says it changed comes in all three languages.
  if (e.code === 'summary') return String(e.data[lang] ?? e.data.en ?? '');
  const key = EVENT_TEXT[`${e.step}.${e.code}`];
  // A title comes in all three languages too; the reader gets their own.
  return key ? t(key, { ...e.data, ...(e.data[lang] && e.code === 'done' ? { title: e.data[lang] } : {}) }) : null;
}

// ───────── New game ─────────

// Starting points offered under the idea box; the texts are in the language files.
const IDEAS: Key[] = ['studio.ideaFox', 'studio.ideaCafe', 'studio.ideaMeteors', 'studio.ideaGarden'];

export function CreatePage() {
  const t = useT();
  const { reload, me } = useSession();
  const estimate = useApi<{ lowMicro: number; highMicro: number; measured: number }>('/studio/estimate').data;
  const cost = estimate && { low: estimate.lowMicro, high: estimate.highMicro };
  const [asking, setAsking] = useState(false);
  // A sentence typed on the home page waits here, once.
  const [idea, setIdea] = useState(() => { try { const kept = sessionStorage.getItem('mw.idea') ?? ''; sessionStorage.removeItem('mw.idea'); return kept; } catch { return ''; } });
  const [category, setCategory] = useState('casual');
  const [tags, setTags] = useState<Tag[]>([]);
  const [orientation, setOrientation] = useState('portrait');
  const [busy, setBusy] = useState(false);

  // Nothing is generated before the creator has seen what will be made and what it is likely to cost, and said yes.
  const ask = () => {
    if (idea.trim().length < 4) { toast(t('studio.describeYourGameFirst'), true); return; }
    setAsking(true);
  };
  const start = async () => {
    setBusy(true);
    try {
      const made = await api<{ id: string; job: number }>('/studio/games', { idea: idea.trim(), category, tags, orientation, auto: useBoards.getState().auto });
      setAsking(false);
      reload();
      // Straight to the game's workbench, where every step can be watched.
      navigate('/studio/games/' + made.id);
    } catch (e) { toast(errorText(e, t), true); } finally { setBusy(false); }
  };

  const locked = busy;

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
            <Select value={orientation} onChange={setOrientation} label={t('studio.screen')} className="w-72" options={[
              { value: 'portrait', label: t('studio.ratioPortrait') },
              { value: 'landscape', label: t('studio.ratioLandscape') },
            ]} />
          </div>
          <div className="flex items-center gap-3">
            <span className="max-w-72 text-[13px] text-dim" data-estimate>
              {cost ? t('studio.likelyCost', { low: usd(cost.low), high: usd(cost.high), credit: usd(me?.creditMicro ?? 0) }) : t('studio.theCostIsTaken')}
              {estimate && estimate.measured < 3 && <span className="block text-mute">{t('studio.likelyCostRough')}</span>}
              {cost && (me?.creditMicro ?? 0) < cost.low && <span className="block text-warn">{t('studio.creditMayNotLast')}</span>}
            </span>
            <Button kind="primary" size="lg" disabled={locked} onClick={ask} data-action="generate"><Wand2 size={18} />{t('studio.generate')}</Button>
          </div>
        </div>
        <p className="mt-3 text-[13px] text-mute" data-prompt-notice>{t('studio.whatYouWriteHere')}</p>
      </Card>

      {asking && (
        <Modal title={t('studio.confirmTitle')} onClose={() => setAsking(false)} onSubmit={start}
          footer={<><Button onClick={() => setAsking(false)}>{t('common.cancel')}</Button><Button kind="primary" type="submit" disabled={busy} data-action="confirm-generate"><Wand2 size={16} />{t('studio.confirmGo')}</Button></>}>
          <dl className="space-y-3 text-[14px]" data-confirm>
            {([
              [t('studio.confirmIdea'), <span className="whitespace-pre-wrap break-words">{idea.trim()}</span>],
              [t('studio.type'), categoryName(CATEGORIES.find((c) => c === category) ?? 'casual', t)],
              [t('studio.screen'), t(orientation === 'landscape' ? 'studio.ratioLandscape' : 'studio.ratioPortrait')],
              [t('studio.confirmPictures'), t('studio.modelPro')],
              [t('studio.confirmSound'), t('studio.modelSynth')],
              [t('studio.confirmCost'), cost ? t('studio.confirmCostRange', { low: usd(cost.low), high: usd(cost.high) }) : t('studio.theCostIsTaken')],
              [t('studio.confirmCredit'), usd(me?.creditMicro ?? 0)],
            ] as [string, ReactNode][]).map(([name, value]) => (
              <div key={name} className="flex gap-4"><dt className="w-24 shrink-0 text-mute">{name}</dt><dd className="min-w-0 flex-1">{value}</dd></div>
            ))}
          </dl>
          <p className="mt-4 text-[13px] text-dim">{t('studio.confirmNote')}</p>
          {cost && (me?.creditMicro ?? 0) < cost.low && <p className="mt-1 text-[13px] text-warn">{t('studio.creditMayNotLast')}</p>}
        </Modal>
      )}
    </>
  );
}

// ───────── My games ─────────

export function MyGamesPage() {
  const t = useT();
  const { reload: reloadMe } = useSession();
  const games = useApi<{ games: Game[] }>('/studio/games');
  const [status, setStatus] = useState('all');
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
                      <Button size="sm" data-action="board" onClick={() => navigate('/studio/games/' + x.id)}><Workflow size={15} />{t('board.open')}</Button>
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

// ───────── Assets ─────────

type Asset = LibraryAsset;

const KIND_ICON: Record<Asset['kind'], LucideIcon> = { image: FileImage, sheet: Film, sound: FileAudio, music: Music, data: FileJson };

function kindName(k: Asset['kind'], t: T) {
  return k === 'image' ? t('studio.image') : k === 'sheet' ? t('studio.animation') : k === 'sound' ? t('studio.sound') : k === 'music' ? t('studio.music') : t('studio.data');
}

function size(bytes: number): string {
  return bytes >= 1048576 ? (bytes / 1048576).toFixed(1) + ' MB' : bytes >= 1024 ? Math.round(bytes / 1024) + ' KB' : bytes + ' B';
}

export function AssetsPage() {
  const t = useT();
  const assets = useApi<Library>('/studio/assets');
  const [uploading, setUploading] = useState(false);
  const [dropping, setDropping] = useState<Asset | null>(null);
  // Bringing own files is a right the company gives to a creator. Without it the button says so.
  const upload = () => { if (assets.data?.mayUpload) setUploading(true); else toast(t('own.noRight'), true); };
  const drop = async () => {
    if (!dropping) return;
    try { await api(`/studio/assets/${dropping.id}/delete`, {}); toast(t('own.removed')); setDropping(null); assets.reload(); }
    catch (e) { toast(errorText(e, t), true); }
  };
  const [kind, setKind] = useState('all');
  const [query, setQuery] = useState('');
  const rows = useMemo(() => (assets.data?.assets ?? []).filter((a) => (kind === 'all' || a.kind === kind) && a.name.toLowerCase().includes(query.toLowerCase())), [assets.data, kind, query]);
  const later = () => toast(t('studio.thisNeedsFileStorage'));
  return (
    <>
      <PageHead title={t('common.assetLibrary')} sub={t('studio.oneAssetCanBe')}>
        <Button onClick={upload} data-action="own-upload"><Upload size={17} />{t('studio.upload')}</Button>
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
                <div className="flex aspect-[4/3] items-center justify-center bg-soft">
                  {a.preview && a.kind === 'image' ? <img src={ownFile(a.id)} alt="" loading="lazy" draggable={false} data-asset-picture className="h-full w-full object-contain p-2" />
                    : a.own ? <button type="button" aria-label={t('board.listen')} onClick={() => hear(a.id, t('board.cannotPlaySound'))} className="inline-flex h-14 w-14 items-center justify-center rounded-full bg-pri-s text-pri hover:bg-pri hover:text-pri-ink"><Volume2 size={22} /></button>
                    : <Icon size={34} className="text-dim" />}
                </div>
                <div className="p-3">
                  <div className="truncate font-medium">{a.name}</div>
                  {a.game && <div className="truncate text-[13px] text-mute">{t('studio.assetFrom', { game: a.game })}</div>}
                  {a.own && <div className="truncate text-[13px] text-mute" data-own-asset>{t('own.uploadedByMe')}</div>}
                  <div className="mt-1 flex items-center justify-between gap-2 text-[13px] text-dim"><span>{kindName(a.kind, t)} · {size(a.bytes)}</span>
                    <Pill tone={a.used ? 'pri' : 'neutral'}>{t('studio.games', { used: a.used })}</Pill></div>
                  {a.own && !a.used && <button type="button" className="mt-2 inline-flex items-center gap-1 text-[13px] text-dim hover:text-err" data-action="own-remove" onClick={() => setDropping(a)}><Trash2 size={14} />{t('own.remove')}</button>}
                </div>
              </div>
            );
          })}
        </div>
      ) : <Empty>{assets.error ? errorText(assets.error, t) : assets.loading ? t('common.loading') : assets.data?.assets.length ? t('studio.noAssetsMatch') : t('studio.noAssetsYetThe')}</Empty>}
      {uploading && assets.data && <UploadModal limits={assets.data.limits} onClose={() => setUploading(false)} onDone={() => { setUploading(false); assets.reload(); }} />}
      {dropping && (
        <Modal title={t('own.removeTitle')} onClose={() => setDropping(null)} onSubmit={() => void drop()}
          footer={<><Button onClick={() => setDropping(null)}>{t('common.cancel')}</Button><Button kind="primary" type="submit" data-action="own-remove-yes">{t('own.remove')}</Button></>}>
          <p className="text-dim">{t('own.removeAsk', { name: dropping.name })}</p>
        </Modal>
      )}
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
  const credit = useApi<{ balanceMicro: number; ledger: { delta_micro: number; reason: string; ref: string | null; at: string }[]; rateOfStandard: number; topup: { open: boolean; amounts: number[]; minUsd: number; maxUsd: number } }>('/studio/credit');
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
  // Top-up by card. The amount is one of the offered ones, or one the creator types.
  const shop = credit.data?.topup;
  const [pick, setPick] = useState<number | 'other'>(10);
  const [other, setOther] = useState('');
  const [paying, setPaying] = useState(false);
  const amount = pick === 'other' ? Number(other) : pick;
  const amountOk = !!shop && Number.isFinite(amount) && amount >= shop.minUsd && amount <= shop.maxUsd && Math.abs(amount * 100 - Math.round(amount * 100)) < 1e-6;
  const pay = async (e: FormEvent) => {
    e.preventDefault();
    if (!amountOk) return;
    setPaying(true);
    try {
      const r = await api<{ url: string }>('/studio/topup', { usd: amount });
      // The payment page belongs to the payment service: a full page change, and the creator comes back here.
      location.assign(r.url);
    } catch (err) { toast(errorText(err, t), true); setPaying(false); }
  };
  // Back from the payment page: the address names the payment. Ask the server once, then tidy the address.
  useEffect(() => {
    const session = new URLSearchParams(location.search).get('paid');
    if (!session) return;
    history.replaceState(null, '', location.pathname);
    (async () => {
      try {
        const r = await api<{ paid: boolean; amountMicro: number }>('/studio/topup/confirm', { session });
        if (r.paid) { credit.reload(); await reload(); toast(t('studio.topUpAdded', { amount: usd(r.amountMicro) })); }
        else toast(t('studio.topUpNotPaid'), true);
      } catch (err) { toast(errorText(err, t), true); }
    })();
    // Once per visit: the address is tidied before the answer comes.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  return (
    <>
      <PageHead title={t('common.creditAndPayouts')} sub={t('studio.creationCreditPaysFor')} />
      <div className="grid gap-3 sm:grid-cols-3">
        <Stat label={t('common.creationCredit')} value={credit.data ? usd(credit.data.balanceMicro) : '—'} hint={t('studio.usedForGeneratingAnd')} />
        <Stat label={t('studio.earningsNotYetPaid')} value={earned.data ? usd(earned.data.unpaidMicro) : '—'} hint={t('studio.yourShareIs85')} />
        <Stat label={t('studio.nextPayout')} value="—" hint={t('studio.payoutsStartOncePayment')} />
      </div>
      {credit.data && credit.data.rateOfStandard < 100 && <p className="mt-3 text-[14px] text-ok" data-own-rate>{t('studio.yourRate', { percent: credit.data.rateOfStandard })}</p>}
      <Card className="mt-5 p-4">
        <div className="font-semibold" data-topup>{t('studio.topUp')}</div>
        {shop?.open ? (
          <form onSubmit={pay}>
            <div className="mt-1 text-[14px] text-dim">{t('studio.topUpHint')}</div>
            <div className="mt-3 flex flex-wrap gap-2">
              {shop.amounts.map((a) => (
                <Button key={a} kind={pick === a ? 'primary' : undefined} onClick={() => setPick(a)} data-topup-amount={a}><span className="num">${a}</span></Button>
              ))}
              <Button kind={pick === 'other' ? 'primary' : undefined} onClick={() => setPick('other')} data-topup-amount="other">{t('studio.topUpOther')}</Button>
            </div>
            {pick === 'other' && (
              <div className="mt-3 max-w-[220px]">
                <input value={other} onChange={(e) => setOther(e.target.value)} inputMode="decimal" autoComplete="off" autoFocus placeholder={String(shop.minUsd)} className={cx(inputClass, 'num')} data-topup-other />
                <div className="mt-1.5 text-xs text-mute">{t('studio.topUpRange', { min: shop.minUsd, max: shop.maxUsd })}</div>
              </div>
            )}
            <div className="mt-4"><Button kind="primary" type="submit" disabled={paying || !amountOk} data-action="topup"><CreditCard size={17} />{t('studio.topUpPay', { amount: amountOk ? usd(amount * 1_000_000) : '—' })}</Button></div>
          </form>
        ) : <div className="mt-1 text-[14px] text-dim" data-topup-closed>{credit.data ? t('studio.topUpClosed') : t('common.loading')}</div>}
      </Card>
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
