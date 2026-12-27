// Company admin, running the service: generation jobs, models and prices, usage of the last 30 days, the staff log.

import { Ban, BellRing, Copy, RotateCcw, Save, TicketPlus, X } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api, errorText, useApi } from '../api';
import { day, usd } from '../data';
import { useT, type T } from '../i18n';
import { SearchBox, useList } from '../list';
import { Button, Card, Empty, Field, Modal, PageHead, Pager, Pill, Stat, Table, copyText, cx, inputClass, toast, usePaged } from '../ui';

interface Setting { key: string; kind: 'text' | 'number' | 'ips' | 'origins'; value: string; standard: string; min: number | null; max: number | null }

/** Name and explanation of every setting the server knows. A key missing here still shows, under its own name. */
function settingText(key: string, t: T): { group: 'models' | 'prices' | 'access' | 'gate'; label: string; hint: string } {
  switch (key) {
    case 'model_plan': return { group: 'models', label: t('common.gameDesign'), hint: t('adminOps.turnsTheCreatorS') };
    case 'model_code': return { group: 'models', label: t('adminOps.programAndFixes'), hint: t('adminOps.writesTheGameChanges') };
    case 'model_review': return { group: 'models', label: t('adminOps.reviewBeforeListing'), hint: t('adminOps.readsEveryGameBefore') };
    case 'model_image': return { group: 'models', label: t('adminOps.pictures'), hint: t('adminOps.drawsSpritesAndBackgrounds') };
    case 'image_redraws': return { group: 'models', label: t('adminOps.pictureRedraws'), hint: t('adminOps.pictureRedrawsHint') };
    case 'model_sound': return { group: 'models', label: t('common.sound'), hint: t('adminOps.leaveEmptyWhileSounds') };
    case 'markup_percent': return { group: 'prices', label: t('adminOps.markupOnCost'), hint: t('adminOps.addedToWhatA') };
    case 'build_micro_per_second': return { group: 'prices', label: t('adminOps.buildCostPerSecond'), hint: t('adminOps.whatOneSecondOf') };
    case 'invite_credit_usd': return { group: 'prices', label: t('adminOps.creditForANew'), hint: t('adminOps.appliesToInvitationsMade') };
    case 'admin_ips': return { group: 'access', label: t('staff.companyAddresses'), hint: t('staff.companyAddressesHint') };
    case 'gate_origins': return { group: 'gate', label: t('gate.origins'), hint: t('gate.originsHint') };
    case 'gate_token_minutes': return { group: 'gate', label: t('gate.tokenMinutes'), hint: t('gate.tokenMinutesHint') };
    case 'gate_rotate_hours': return { group: 'gate', label: t('gate.rotateHours'), hint: t('gate.rotateHoursHint') };
    case 'gate_overlap_hours': return { group: 'gate', label: t('gate.overlapHours'), hint: t('gate.overlapHoursHint') };
    default: return { group: 'prices', label: key, hint: '' };
  }
}

interface GateKey { n: number; made_at: string; until: string; voided_at: string | null; signing: boolean; good: boolean }
interface GateState { keys: GateKey[]; reports: { day: string; game_id: string; reason: string; origin: string; n: number }[]; runs: { day: number; signed: number } }

/** The gate's signing keys (numbers and times only) and the checks that failed. Super admins only. */
function GateKeys() {
  const t = useT();
  const data = useApi<GateState>('/admin/gate');
  const [busy, setBusy] = useState(false);
  const act = async (path: string, done: string) => {
    setBusy(true);
    try { await api(path, {}); toast(done); data.reload(); } catch (e) { toast(errorText(e, t), true); }
    setBusy(false);
  };
  if (!data.data) return data.error ? <Empty>{errorText(data.error, t)}</Empty> : null;
  const { keys, reports, runs } = data.data;
  const at = (iso: string) => new Date(iso).toLocaleString();
  return (
    <div className="mt-2 grid gap-5 lg:grid-cols-2" data-gate>
      <div>
        <div className="mb-2 flex items-center justify-between gap-3">
          <div><h3 className="font-semibold">{t('gate.keys')}</h3><p className="text-[13px] text-mute">{t('gate.keysHint')}</p></div>
          <Button kind="soft" disabled={busy} onClick={() => act('/admin/gate/rotate', t('gate.rotateAsked'))}><RotateCcw size={15} />{t('gate.rotateNow')}</Button>
        </div>
        {keys.length ? (
          <Table head={<tr><th>{t('gate.keyNo')}</th><th>{t('gate.made')}</th><th>{t('gate.until')}</th><th>{t('common.state')}</th><th /></tr>}>
            {keys.map((k) => (
              <tr key={k.n}>
                <td>{k.n}</td><td>{at(k.made_at)}</td><td>{at(k.until)}</td>
                <td>{k.voided_at ? <Pill tone="err">{t('gate.voided')}</Pill> : k.signing && k.n === keys[0].n ? <Pill tone="ok">{t('gate.signing')}</Pill> : k.good ? <Pill>{t('gate.good')}</Pill> : <Pill>{t('gate.past')}</Pill>}</td>
                <td className="text-right">{k.good && <Button kind="ghost" size="sm" disabled={busy} onClick={() => { if (window.confirm(t('gate.voidAsk', { n: k.n }))) void act(`/admin/gate/keys/${k.n}/void`, t('common.saved')); }}><Ban size={14} />{t('gate.void')}</Button>}</td>
              </tr>
            ))}
          </Table>
        ) : <Empty>{t('gate.noKeys')}</Empty>}
        <p className="mt-3 text-[13px] text-mute">{t('gate.playsDay', { n: runs.day, signed: runs.signed })}</p>
      </div>
      <div>
        <h3 className="mb-2 font-semibold">{t('gate.reports')}</h3>
        {reports.length ? (
          <Table head={<tr><th>{t('common.date')}</th><th>{t('common.game')}</th><th>{t('gate.reason')}</th><th>{t('gate.origin')}</th><th className="text-right">{t('adminOps.count')}</th></tr>}>
            {reports.map((r, i) => <tr key={i}><td>{r.day}</td><td>{r.game_id || '-'}</td><td>{r.reason}</td><td className="break-all">{r.origin || '-'}</td><td className="text-right">{r.n}</td></tr>)}
          </Table>
        ) : <Empty>{t('gate.noReports')}</Empty>}
      </div>
    </div>
  );
}

export function SettingsPage() {
  const t = useT();
  const data = useApi<{ settings: Setting[] }>('/admin/settings');
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const list = data.data?.settings ?? [];
  useEffect(() => { if (data.data) setDraft(Object.fromEntries(data.data.settings.map((s) => [s.key, s.value]))); }, [data.data]);
  const changed = list.filter((s) => (draft[s.key] ?? s.value) !== s.value);
  const save = async () => {
    setBusy(true);
    try {
      await api('/admin/settings', { values: Object.fromEntries(changed.map((s) => [s.key, draft[s.key]])) });
      toast(t('common.saved'));
      data.reload();
    } catch (e) { toast(errorText(e, t), true); }
    setBusy(false);
  };
  const group = (name: 'models' | 'prices' | 'access' | 'gate') => list.filter((s) => settingText(s.key, t).group === name).map((s) => {
    const text = settingText(s.key, t);
    const value = draft[s.key] ?? s.value;
    return (
      <Field key={s.key} label={text.label} hint={text.hint + (value !== s.standard ? ' ' + t('adminOps.standardIs', { standard: s.standard || t('adminOps.empty') }) : '')}>
        <div className="flex gap-2">
          <input className={inputClass} data-setting={s.key} value={value} inputMode={s.kind === 'number' ? 'decimal' : 'text'} spellCheck={false} autoComplete="off" aria-label={text.label}
            onChange={(e) => setDraft((d) => ({ ...d, [s.key]: e.target.value }))} />
          {value !== s.standard && <Button kind="ghost" onClick={() => setDraft((d) => ({ ...d, [s.key]: s.standard }))}><RotateCcw size={15} />{t('adminOps.standard')}</Button>}
        </div>
      </Field>
    );
  });
  return (
    <>
      <PageHead title={t('common.modelsAndPrices')} sub={t('adminOps.whichModelDoesEach')}>
        <Button kind="primary" disabled={busy || !changed.length} onClick={save}><Save size={17} />{changed.length ? t('adminOps.saveChangeS', { n: changed.length }) : t('adminOps.nothingToSave')}</Button>
      </PageHead>
      {list.length ? (
        <div className="grid gap-5 lg:grid-cols-2">
          <Card className="p-5"><h2 className="mb-4 text-lg font-semibold">{t('adminOps.models')}</h2>{group('models')}</Card>
          <Card className="p-5"><h2 className="mb-4 text-lg font-semibold">{t('adminOps.pricesAndLimits')}</h2>{group('prices')}</Card>
          <Card className="p-5 lg:col-span-2"><h2 className="mb-4 text-lg font-semibold">{t('staff.access')}</h2>{group('access')}</Card>
          <Card className="p-5 lg:col-span-2"><h2 className="text-lg font-semibold">{t('gate.title')}</h2><p className="mb-4 mt-1 text-[13px] text-mute">{t('gate.sub')}</p><div className="grid gap-x-5 lg:grid-cols-2">{group('gate')}</div><GateKeys /></Card>
          <AppNotice />
        </div>
      ) : <Empty>{data.error ? errorText(data.error, t) : t('common.loading')}</Empty>}
      <p className="mt-4 text-[13px] text-mute">{t('adminOps.theGenerationServiceIs')}</p>
    </>
  );
}

const NOTICE_LANGS = ['en', 'ja', 'zh'] as const;

/** One notice to everyone who has the app: a title and a text per language, each sent to the readers of that language. */
function AppNotice() {
  const t = useT();
  const data = useApi<{ open: boolean; sent: { at: string; detail: string }[] }>('/admin/notices');
  const blank = () => Object.fromEntries(NOTICE_LANGS.map((l) => [l, ''])) as Record<string, string>;
  const [title, setTitle] = useState(blank), [text, setText] = useState(blank);
  const [asking, setAsking] = useState(false), [busy, setBusy] = useState(false);
  const filled = NOTICE_LANGS.filter((l) => title[l].trim() || text[l].trim());
  const whole = filled.length > 0 && filled.every((l) => title[l].trim() && text[l].trim());
  const send = async () => {
    setAsking(false); setBusy(true);
    try {
      const r = await api<{ sent: string[] }>('/admin/notices', { title, text });
      toast(t('notice.sent', { langs: r.sent.join(', ') }));
      setTitle(blank()); setText(blank()); data.reload();
    } catch (e) { toast(errorText(e, t), true); }
    setBusy(false);
  };
  if (!data.data) return null;
  return (
    <Card className="p-5 lg:col-span-2" data-app-notice>
      <h2 className="text-lg font-semibold">{t('notice.title')}</h2>
      <p className="mb-4 mt-1 text-[13px] text-mute">{data.data.open ? t('notice.sub') : t('notice.closed')}</p>
      {data.data.open && (
        <>
          <div className="grid gap-x-5 lg:grid-cols-3">
            {NOTICE_LANGS.map((l) => (
              <div key={l}>
                <Field label={`${t('notice.heading')} (${l})`}><input value={title[l]} onChange={(e) => setTitle({ ...title, [l]: e.target.value })} maxLength={60} className={inputClass} data-notice-title={l} /></Field>
                <Field label={`${t('notice.text')} (${l})`}><textarea value={text[l]} onChange={(e) => setText({ ...text, [l]: e.target.value })} maxLength={180} rows={3} className={inputClass} data-notice-text={l} /></Field>
              </div>
            ))}
          </div>
          <div className="mt-2 flex items-center gap-3">
            <Button kind="primary" disabled={busy || !whole} onClick={() => setAsking(true)} data-action="notice-send"><BellRing size={17} />{t('notice.send')}</Button>
            <span className="text-[13px] text-mute">{t('notice.hint')}</span>
          </div>
          {data.data.sent.length > 0 && (
            <ul className="mt-4 space-y-1 text-[13px] text-dim">
              {data.data.sent.map((s) => <li key={s.at}><span className="num text-mute">{day(s.at)}</span> {s.detail}</li>)}
            </ul>
          )}
        </>
      )}
      {asking && (
        <Modal title={t('notice.sure')} onClose={() => setAsking(false)} onSubmit={send}
          footer={<><Button onClick={() => setAsking(false)}>{t('common.cancel')}</Button><Button kind="primary" type="submit">{t('notice.send')}</Button></>}>
          <p className="text-dim">{t('notice.sureHint', { langs: filled.join(', ') })}</p>
          {filled.map((l) => <p key={l} className="mt-3"><b>{title[l]}</b><br />{text[l]}</p>)}
        </Modal>
      )}
    </Card>
  );
}

interface Usage {
  since: string;
  spent: { reason: string; n: number; micro: number }[];
  granted: { reason: string; n: number; micro: number }[];
  jobs: { kind: string; status: string; n: number }[];
  top: { name: string; email: string; micro: number }[];
}

function reasonName(reason: string, t: T): string {
  switch (reason) {
    case 'invite': return t('adminOps.invitationGift');
    case 'topup': return t('common.topUp');
    case 'generate': return t('adminOps.generatingGames');
    case 'edit': return t('adminOps.changingGames');
    case 'build': return t('adminOps.builds');
    case 'export': return t('adminOps.projectExport');
    case 'refund': return t('adminOps.refund');
    case 'adjust': return t('common.adjustment');
    default: return reason;
  }
}
function jobName(kind: string, t: T): string {
  return kind === 'generate' ? t('adminOps.generate') : kind === 'edit' ? t('adminOps.change') : kind === 'build' ? t('adminOps.build') : kind === 'export' ? t('adminOps.export') : kind;
}
function jobStatus(status: string, t: T): { text: string; tone: 'neutral' | 'pri' | 'ok' | 'err' } {
  return status === 'queued' ? { text: t('adminOps.waiting'), tone: 'neutral' } : status === 'running' ? { text: t('adminOps.running'), tone: 'pri' }
    : status === 'done' ? { text: t('common.done'), tone: 'ok' } : { text: t('adminOps.failed'), tone: 'err' };
}

// ───────── Generation jobs ─────────

interface GenJob {
  id: number; kind: 'generate' | 'edit'; status: 'queued' | 'running' | 'done' | 'failed'; step: string | null; error: string | null;
  cost_micro: number; created_at: string; game_id: string | null; title: string | null; creator: string; email: string; ask: string | null;
}

/** The line of generation jobs: what each one asked for, where it stands and what it cost. Jobs run by themselves; a waiting one can be cancelled here. */
export function JobsPage() {
  const t = useT();
  const data = useApi<{ jobs: GenJob[]; spentMicro: number }>('/admin/jobs');
  const d = data.data;
  const paged = usePaged(d?.jobs ?? []);
  // Jobs under way change by themselves; the list follows them.
  const live = (d?.jobs ?? []).some((j) => j.status === 'running' || j.status === 'queued');
  useEffect(() => {
    if (!live) return;
    const id = setInterval(data.reload, 2000);
    return () => clearInterval(id);
  }, [live, data.reload]);
  const cancel = async (job: GenJob) => {
    try { await api(`/admin/jobs/${job.id}/cancel`, {}); toast(t('adminJobs.cancelled')); data.reload(); }
    catch (e) { toast(errorText(e, t), true); }
  };
  const state = (j: GenJob): { text: string; tone?: 'ok' | 'err' | 'warn' } =>
    j.status === 'done' ? { text: t('common.done'), tone: 'ok' } : j.status === 'failed' ? { text: `${t('adminOps.failed')}: ${j.error ?? ''}`, tone: 'err' }
      : j.status === 'running' ? { text: t('adminJobs.running', { step: j.step ?? '' }), tone: 'warn' } : { text: t('adminJobs.inLine') };
  if (!d) return <><PageHead title={t('common.generationJobs')} /><Empty>{data.error ? errorText(data.error, t) : t('common.loading')}</Empty></>;
  return (
    <>
      <PageHead title={t('common.generationJobs')} sub={t('adminJobs.sub')} />
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <Stat label={t('adminJobs.spentOfTotal')} value={usd(d.spentMicro)} />
      </div>
      <Card className="mt-5">
        {d.jobs.length ? (
          <>
            <Table head={<tr><th>#</th><th>{t('common.game')}</th><th>{t('adminJobs.ask')}</th><th>{t('common.status')}</th><th className="text-right">{t('adminJobs.cost')}</th><th /></tr>}>
              {paged.rows.map((j) => {
                const s = state(j);
                return (
                  <tr key={j.id} data-job={j.id}>
                    <td className="num text-mute">{j.id}</td>
                    <td>
                      <div className="font-medium">{j.title ?? j.game_id}</div>
                      <div className="text-[13px] text-dim">{t(j.kind === 'edit' ? 'adminJobs.change' : 'adminJobs.newGame')} · {j.creator || j.email}</div>
                    </td>
                    <td><div className="max-w-md break-words text-[14px]">{j.ask}</div></td>
                    <td><Pill tone={s.tone}>{s.text}</Pill></td>
                    <td className="num text-right">{usd(j.cost_micro)}</td>
                    <td>
                      {j.status === 'queued' && (
                        <div className="flex justify-end"><Button size="sm" kind="ghost" onClick={() => cancel(j)}><X size={15} />{t('common.cancel')}</Button></div>
                      )}
                    </td>
                  </tr>
                );
              })}
            </Table>
            <Pager {...paged} />
          </>
        ) : <div className="p-4"><Empty>{t('adminJobs.none')}</Empty></div>}
      </Card>
    </>
  );
}

export function UsagePage() {
  const t = useT();
  const data = useApi<Usage>('/admin/usage');
  const u = data.data;
  if (!u) return <><PageHead title={t('common.usage')} /><Empty>{data.error ? errorText(data.error, t) : t('common.loading')}</Empty></>;
  const sum = (rows: { micro: number }[]) => rows.reduce((a, r) => a + Number(r.micro), 0);
  const jobs = u.jobs.reduce((a, j) => a + Number(j.n), 0);
  const failed = u.jobs.filter((j) => j.status === 'failed').reduce((a, j) => a + Number(j.n), 0);
  return (
    <>
      <PageHead title={t('common.usage')} sub={t('adminOps.theLast30Days')} />
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <Stat label={t('adminOps.creditSpent')} value={usd(sum(u.spent))} />
        <Stat label={t('adminOps.creditGivenOrBought')} value={usd(sum(u.granted))} />
        <Stat label={t('adminOps.jobs')} value={String(jobs)} />
        <Stat label={t('adminOps.failedJobs')} value={String(failed)} hint={jobs ? `${Math.round((failed / jobs) * 100)}%` : undefined} />
      </div>
      <div className="mt-5 grid gap-5 lg:grid-cols-2">
        <div>
          <h2 className="mb-3 text-lg font-semibold">{t('adminOps.whereCreditWent')}</h2>
          <Card>
            {u.spent.length ? (
              <Table head={<tr><th>{t('adminOps.for')}</th><th className="text-right">{t('adminOps.times')}</th><th className="text-right">{t('common.amount')}</th></tr>}>
                {u.spent.map((r) => <tr key={r.reason}><td>{reasonName(r.reason, t)}</td><td className="num text-right">{r.n}</td><td className="num text-right">{usd(r.micro)}</td></tr>)}
              </Table>
            ) : <div className="p-4"><Empty>{t('adminOps.noCreditHasBeen')}</Empty></div>}
          </Card>
        </div>
        <div>
          <h2 className="mb-3 text-lg font-semibold">{t('adminOps.jobs')}</h2>
          <Card>
            {u.jobs.length ? (
              <Table head={<tr><th>{t('adminOps.kind')}</th><th>{t('common.state')}</th><th className="text-right">{t('adminOps.count')}</th></tr>}>
                {u.jobs.map((j) => { const s = jobStatus(j.status, t); return <tr key={j.kind + j.status}><td>{jobName(j.kind, t)}</td><td><Pill tone={s.tone}>{s.text}</Pill></td><td className="num text-right">{j.n}</td></tr>; })}
              </Table>
            ) : <div className="p-4"><Empty>{t('adminOps.noJobsYet')}</Empty></div>}
          </Card>
        </div>
      </div>
      <h2 className="mb-3 mt-8 text-lg font-semibold">{t('adminOps.creatorsWhoSpentThe')}</h2>
      <Card>
        {u.top.length ? (
          <Table head={<tr><th>{t('common.creator')}</th><th className="text-right">{t('common.amount')}</th></tr>}>
            {u.top.map((p) => <tr key={p.email}><td><div className="font-medium">{p.name}</div><div className="text-[13px] text-dim">{p.email}</div></td><td className="num text-right">{usd(p.micro)}</td></tr>)}
          </Table>
        ) : <div className="p-4"><Empty>{t('adminOps.nobodyHasSpentCredit')}</Empty></div>}
      </Card>
    </>
  );
}

interface LogLine { id: number; at: string; action: string; target: string | null; detail: string | null; by_name: string | null; by_email: string | null }

function actionName(action: string, t: T): string {
  switch (action) {
    case 'sign_up': return t('adminOps.newAccount');
    case 'invite_made': return t('adminOps.invitationMade');
    case 'invite_used': return t('adminOps.invitationUsed');
    case 'voucher_made': return t('adminOps.voucherMade');
    case 'voucher_used': return t('adminOps.voucherUsed');
    case 'voucher_void': return t('adminOps.voucherCancelled');
    case 'review_approve': return t('adminOps.reviewApproved');
    case 'review_reject': return t('adminOps.reviewRejected');
    case 'list': return t('adminOps.listed');
    case 'unlist': return t('adminOps.takenDown');
    case 'feature': return t('adminOps.recommended');
    case 'unfeature': return t('adminOps.noLongerRecommended');
    case 'feature_order': return t('adminOps.featuredRowReordered');
    case 'suspend': return t('adminOps.creatorSuspended');
    case 'restore': return t('adminOps.creatorRestored');
    case 'setting': return t('adminOps.settingChanged');
    case 'gate_rotate': return t('adminOps.gateRotate');
    case 'gate_void': return t('adminOps.gateVoid');
    case 'gate_level': return t('adminOps.gateLevel');
    case 'prompt_flagged': return t('adminOps.promptFlagged');
    case 'prompt_ok': return t('adminOps.promptReadFine');
    case 'prompt_unmarked': return t('adminOps.promptMarkRemoved');
    case 'job_failed': return t('adminOps.jobFailed');
    case 'creator_rights': return t('adminOps.creatorRights');
    case 'asset_upload': return t('adminOps.assetUploaded');
    case 'admin_add': return t('staff.logAdded');
    case 'admin_listed': return t('staff.logListed');
    case 'admin_level': return t('staff.logLevel');
    case 'admin_remove': return t('staff.logRemoved');
    default: return action;
  }
}
/** Date and time in the visitor's own time zone. */
function stamp(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  const two = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())} ${two(d.getHours())}:${two(d.getMinutes())}`;
}

export function LogPage() {
  const t = useT();
  const data = useApi<{ log: LogLine[] }>('/admin/log');
  const lines = data.data?.log ?? [];
  const list = useList(lines, { text: (l) => [l.by_name, l.by_email, actionName(l.action, t), l.target, l.detail].join(' '), sort: { when: (l) => l.at, who: (l) => l.by_name ?? '', what: (l) => actionName(l.action, t) } });
  const paged = list.paged;
  return (
    <>
      <PageHead title={t('common.log')} sub={t('adminOps.whatStaffAndThe')} />
      <div className="mb-4 flex"><SearchBox value={list.query} onChange={list.setQuery} placeholder={t('staff.searchTheLog')} /></div>
      <Card>
        {list.found.length ? (
          <>
            <Table head={<tr>{list.th('when', t('common.when'))}{list.th('who', t('adminOps.who'))}{list.th('what', t('adminOps.what'))}<th>{t('adminOps.on')}</th><th>{t('adminOps.detail')}</th></tr>}>
              {paged.rows.map((l) => (
                <tr key={l.id}>
                  <td className="num whitespace-nowrap text-dim">{stamp(l.at)}</td>
                  <td>{l.by_name ? <><div className="font-medium">{l.by_name}</div><div className="text-[13px] text-dim">{l.by_email}</div></> : <span className="text-dim">{t('adminOps.system')}</span>}</td>
                  <td>{actionName(l.action, t)}</td>
                  <td className="num break-all">{l.target ?? ''}</td>
                  <td className="max-w-[280px] break-words text-dim">{l.detail ?? ''}</td>
                </tr>
              ))}
            </Table>
            <Pager {...paged} />
          </>
        ) : <div className="p-4"><Empty>{data.error ? errorText(data.error, t) : data.loading ? t('common.loading') : t('adminOps.nothingHasBeenRecorded')}</Empty></div>}
      </Card>
    </>
  );
}
// ───────── Vouchers ─────────

interface Voucher { code: string; amount_micro: number; note: string | null; expires_at: string | null; created_at: string; used_at: string | null; void_at: string | null; used_email: string | null; used_name: string | null }

export function VouchersPage() {
  const t = useT();
  const data = useApi<{ vouchers: Voucher[]; now: string }>('/admin/vouchers');
  const [making, setMaking] = useState(false);
  const [form, setForm] = useState({ amount: '5', count: '1', days: '30', note: '' });
  const [made, setMade] = useState<string[] | null>(null);
  const [voiding, setVoiding] = useState<Voucher | null>(null);
  const d = data.data;
  const paged = usePaged(d?.vouchers ?? []);
  const open = (v: Voucher) => !v.used_at && !v.void_at && (!v.expires_at || !d || v.expires_at > d.now);
  const state = (v: Voucher): { text: string; tone?: 'ok' | 'err' | 'warn' } =>
    v.used_at ? { text: t('vouchers.usedBy', { who: v.used_name || v.used_email || '' }), tone: 'ok' } : v.void_at ? { text: t('vouchers.cancelled'), tone: 'err' }
      : open(v) ? { text: t('vouchers.unused') } : { text: t('vouchers.expired'), tone: 'warn' };
  const make = async () => {
    const amountUsd = Number(form.amount), count = Number(form.count), days = Number(form.days);
    if (!(amountUsd >= 0.01 && amountUsd <= 1000) || !Number.isInteger(count) || count < 1 || count > 100 || !Number.isInteger(days) || days < 0 || days > 3650) { toast(t('vouchers.enterNumbers'), true); return; }
    try {
      const r = await api<{ codes: string[] }>('/admin/vouchers', { amountUsd, count, days, note: form.note });
      setMade(r.codes); setMaking(false); data.reload();
    } catch (e) { toast(errorText(e, t), true); }
  };
  const cancel = async (v: Voucher) => {
    try { await api(`/admin/vouchers/${v.code}/void`, {}); toast(t('vouchers.cancelled')); data.reload(); } catch (e) { toast(errorText(e, t), true); }
  };
  const set = (key: keyof typeof form) => (e: { target: { value: string } }) => setForm({ ...form, [key]: e.target.value });
  const left = (d?.vouchers ?? []).filter(open);
  return (
    <>
      <PageHead title={t('common.vouchers')} sub={t('vouchers.sub')}>
        <Button kind="primary" onClick={() => setMaking(true)}><TicketPlus size={17} />{t('vouchers.make')}</Button>
      </PageHead>
      {!d ? <Empty>{data.error ? errorText(data.error, t) : t('common.loading')}</Empty> : (
        <>
          <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
            <Stat label={t('vouchers.left')} value={usd(left.reduce((n, v) => n + v.amount_micro, 0))} hint={String(left.length)} />
          </div>
          <Card className="mt-5">
            {d.vouchers.length ? (
              <>
                <Table head={<tr><th>{t('common.voucherCode')}</th><th className="text-right">{t('common.amount')}</th><th>{t('common.status')}</th><th>{t('vouchers.expires')}</th><th>{t('vouchers.madeOn')}</th><th /></tr>}>
                  {paged.rows.map((v) => {
                    const s = state(v);
                    return (
                      <tr key={v.code} data-voucher={v.code}>
                        <td>
                          <div className="num font-medium">{v.code}</div>
                          {v.note && <div className="max-w-xs break-words text-[13px] text-dim">{v.note}</div>}
                        </td>
                        <td className="num text-right">{usd(v.amount_micro)}</td>
                        <td><Pill tone={s.tone}>{s.text}</Pill></td>
                        <td className="num text-dim">{v.expires_at ? day(v.expires_at) : t('vouchers.never')}</td>
                        <td className="num text-dim">{day(v.created_at)}</td>
                        <td>
                          {open(v) && (
                            <div className="flex justify-end gap-1">
                              <Button size="sm" kind="ghost" onClick={() => copyText(v.code, t('vouchers.copied'))}><Copy size={15} />{t('common.copy')}</Button>
                              <Button size="sm" kind="ghost" onClick={() => setVoiding(v)}><Ban size={15} />{t('vouchers.cancelIt')}</Button>
                            </div>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </Table>
                <Pager {...paged} />
              </>
            ) : <div className="p-4"><Empty>{t('vouchers.none')}</Empty></div>}
          </Card>
        </>
      )}
      {making && (
        <Modal title={t('vouchers.make')} onClose={() => setMaking(false)} onSubmit={make}
          footer={<><Button onClick={() => setMaking(false)}>{t('common.cancel')}</Button><Button kind="primary" type="submit">{t('vouchers.make')}</Button></>}>
          <Field label={t('vouchers.amountUsd')}><input value={form.amount} onChange={set('amount')} autoFocus inputMode="decimal" className={cx(inputClass, 'num')} data-field="amount" /></Field>
          <Field label={t('vouchers.count')} hint={t('vouchers.countHint')}><input value={form.count} onChange={set('count')} inputMode="numeric" className={cx(inputClass, 'num')} data-field="count" /></Field>
          <Field label={t('vouchers.validDays')} hint={t('vouchers.validDaysHint')}><input value={form.days} onChange={set('days')} inputMode="numeric" className={cx(inputClass, 'num')} data-field="days" /></Field>
          <Field label={t('vouchers.note')} hint={t('vouchers.noteHint')}><input value={form.note} onChange={set('note')} maxLength={200} className={inputClass} data-field="note" /></Field>
        </Modal>
      )}
      {made && (
        <Modal title={t('vouchers.made')} onClose={() => setMade(null)}
          footer={<><Button onClick={() => copyText(made.join('\n'), t('vouchers.copied'))}><Copy size={16} />{t(made.length > 1 ? 'vouchers.copyAll' : 'common.copy')}</Button><Button kind="primary" onClick={() => setMade(null)}>{t('common.done')}</Button></>}>
          <div className="num max-h-72 space-y-1 overflow-y-auto rounded-xl bg-soft px-4 py-4 text-center text-lg font-semibold tracking-wider" data-made>
            {made.map((c) => <div key={c}>{c}</div>)}
          </div>
        </Modal>
      )}
      {voiding && (
        <Modal title={t('vouchers.cancelThis')} onClose={() => setVoiding(null)} onSubmit={() => { void cancel(voiding); setVoiding(null); }}
          footer={<><Button onClick={() => setVoiding(null)}>{t('vouchers.keep')}</Button><Button kind="primary" type="submit">{t('vouchers.cancelIt')}</Button></>}>
          <div className="num font-semibold">{voiding.code} · {usd(voiding.amount_micro)}</div>
          <p className="mt-3 text-dim">{t('vouchers.cancelHint')}</p>
        </Modal>
      )}
    </>
  );
}

