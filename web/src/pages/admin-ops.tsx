// Company admin, running the service: generation jobs, models and prices, usage of the last 30 days, the staff log.

import { Play, RotateCcw, Save, X } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api, errorText, useApi } from '../api';
import { usd } from '../data';
import { useT, type T } from '../i18n';
import { Button, Card, Empty, Field, Modal, PageHead, Pager, Pill, Stat, Table, inputClass, toast, usePaged } from '../ui';

interface Setting { key: string; kind: 'text' | 'number'; value: string; standard: string; min: number | null; max: number | null }

/** Name and explanation of every setting the server knows. A key missing here still shows, under its own name. */
function settingText(key: string, t: T): { group: 'models' | 'prices'; label: string; hint: string } {
  switch (key) {
    case 'model_plan': return { group: 'models', label: t('common.gameDesign'), hint: t('adminOps.turnsTheCreatorS') };
    case 'model_code': return { group: 'models', label: t('adminOps.programAndFixes'), hint: t('adminOps.writesTheGameChanges') };
    case 'model_review': return { group: 'models', label: t('adminOps.reviewBeforeListing'), hint: t('adminOps.readsEveryGameBefore') };
    case 'model_image': return { group: 'models', label: t('adminOps.pictures'), hint: t('adminOps.drawsSpritesAndBackgrounds') };
    case 'model_sound': return { group: 'models', label: t('common.sound'), hint: t('adminOps.leaveEmptyWhileSounds') };
    case 'markup_percent': return { group: 'prices', label: t('adminOps.markupOnCost'), hint: t('adminOps.addedToWhatA') };
    case 'build_micro_per_second': return { group: 'prices', label: t('adminOps.buildCostPerSecond'), hint: t('adminOps.whatOneSecondOf') };
    case 'run_limit_usd': return { group: 'prices', label: t('adminOps.stopOneGenerationAt'), hint: t('adminOps.aSingleGenerationStops') };
    case 'gen_total_limit_usd': return { group: 'prices', label: t('adminOps.stopAllGenerationsAt'), hint: t('adminOps.allGenerationsTogetherStop') };
    case 'gen_pictures': return { group: 'models', label: t('adminOps.picturesByTheImage'), hint: t('adminOps.onOrOffOff') };
    case 'invite_credit_usd': return { group: 'prices', label: t('adminOps.creditForANew'), hint: t('adminOps.appliesToInvitationsMade') };
    default: return { group: 'prices', label: key, hint: '' };
  }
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
  const group = (name: 'models' | 'prices') => list.filter((s) => settingText(s.key, t).group === name).map((s) => {
    const text = settingText(s.key, t);
    const value = draft[s.key] ?? s.value;
    return (
      <Field key={s.key} label={text.label} hint={text.hint + (value !== s.standard ? ' ' + t('adminOps.standardIs', { standard: s.standard || t('adminOps.empty') }) : '')}>
        <div className="flex gap-2">
          <input className={inputClass} value={value} inputMode={s.kind === 'number' ? 'decimal' : 'text'} spellCheck={false} autoComplete="off" aria-label={text.label}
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
        </div>
      ) : <Empty>{data.error ? errorText(data.error, t) : t('common.loading')}</Empty>}
      <p className="mt-4 text-[13px] text-mute">{t('adminOps.theGenerationServiceIs')}</p>
    </>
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
  id: number; kind: 'generate' | 'edit'; status: 'queued' | 'running' | 'done' | 'failed'; step: string | null; error: string | null; started: boolean;
  cost_micro: number; created_at: string; game_id: string | null; title: string | null; creator: string; email: string; ask: string | null;
}

/** Every run costs the company money, so none begins by itself: a member of staff starts each one here. */
export function JobsPage() {
  const t = useT();
  const data = useApi<{ jobs: GenJob[]; spentMicro: number; totalLimitMicro: number; runLimitMicro: number }>('/admin/jobs');
  const [asking, setAsking] = useState<GenJob | null>(null);
  const d = data.data;
  const paged = usePaged(d?.jobs ?? []);
  // Jobs under way change by themselves; the list follows them.
  const live = (d?.jobs ?? []).some((j) => j.status === 'running' || (j.status === 'queued' && j.started));
  useEffect(() => {
    if (!live) return;
    const id = setInterval(data.reload, 2000);
    return () => clearInterval(id);
  }, [live, data.reload]);
  const act = async (job: GenJob, what: 'start' | 'cancel') => {
    try { await api(`/admin/jobs/${job.id}/${what}`, {}); toast(t(what === 'start' ? 'adminJobs.started' : 'adminJobs.cancelled')); data.reload(); }
    catch (e) { toast(errorText(e, t), true); }
  };
  const state = (j: GenJob): { text: string; tone?: 'ok' | 'err' | 'warn' } =>
    j.status === 'done' ? { text: t('common.done'), tone: 'ok' } : j.status === 'failed' ? { text: `${t('adminOps.failed')}: ${j.error ?? ''}`, tone: 'err' }
      : j.status === 'running' ? { text: t('adminJobs.running', { step: j.step ?? '' }), tone: 'warn' } : { text: t(j.started ? 'adminJobs.inLine' : 'adminJobs.waiting') };
  if (!d) return <><PageHead title={t('common.generationJobs')} /><Empty>{data.error ? errorText(data.error, t) : t('common.loading')}</Empty></>;
  return (
    <>
      <PageHead title={t('common.generationJobs')} sub={t('adminJobs.sub')} />
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <Stat label={t('adminJobs.spentOfTotal')} value={usd(d.spentMicro)} hint={t('adminJobs.ofLimit', { limit: usd(d.totalLimitMicro) })} />
        <Stat label={t('adminJobs.perRun')} value={usd(d.runLimitMicro)} />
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
                        <div className="flex justify-end gap-1">
                          {!j.started && <Button size="sm" kind="primary" onClick={() => setAsking(j)}><Play size={15} />{t('adminJobs.start')}</Button>}
                          <Button size="sm" kind="ghost" onClick={() => act(j, 'cancel')}><X size={15} />{t('common.cancel')}</Button>
                        </div>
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
      {asking && (
        <Modal title={t('adminJobs.startThisRun')} onClose={() => setAsking(null)} onSubmit={() => { void act(asking, 'start'); setAsking(null); }}
          footer={<><Button onClick={() => setAsking(null)}>{t('common.cancel')}</Button><Button kind="primary" type="submit">{t('adminJobs.start')}</Button></>}>
          <p className="break-words">{asking.ask}</p>
          <p className="mt-3 text-dim">{t('adminJobs.itMayCostUpTo', { limit: usd(d.runLimitMicro) })}</p>
        </Modal>
      )}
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
    case 'prompt_flagged': return t('adminOps.promptFlagged');
    case 'prompt_ok': return t('adminOps.promptReadFine');
    case 'prompt_unmarked': return t('adminOps.promptMarkRemoved');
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
  const paged = usePaged(lines);
  return (
    <>
      <PageHead title={t('common.log')} sub={t('adminOps.whatStaffAndThe')} />
      <Card>
        {lines.length ? (
          <>
            <Table head={<tr><th>{t('common.when')}</th><th>{t('adminOps.who')}</th><th>{t('adminOps.what')}</th><th>{t('adminOps.on')}</th><th>{t('adminOps.detail')}</th></tr>}>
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
