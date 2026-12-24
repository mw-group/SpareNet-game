// Company admin: the overview figures, every account, the company accounts, and trying a game without leaving the admin.

import { Ban, ShieldPlus, Trash2, TrendingDown, TrendingUp } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api, errorText, useApi } from '../api';
import { CHART, DayChart } from '../charts';
import { day, usd, type Game } from '../data';
import { compact, useT, type T } from '../i18n';
import { SearchBox, SortTh, useList, type Sort } from '../list';
import { useSession } from '../store/session';
import { useSettings } from '../store/settings';
import { Button, Card, Empty, Field, Modal, PageHead, Pager, Pill, Select, Table, cx, inputClass, playUrl, toast } from '../ui';

type Level = 'super' | 'ops' | 'finance';
export const levelName = (level: Level, t: T) => (level === 'super' ? t('staff.levelSuper') : level === 'ops' ? t('staff.levelOps') : t('staff.levelFinance'));

// ───────── Trying a game ─────────

/**
 * The game itself in a window over the admin page, also when it is not listed yet.
 * Nothing is counted: no play, no score and no statistics leave this window.
 */
export function TrialModal({ game, onClose }: { game: Game; onClose: () => void }) {
  const t = useT();
  const tall = game.orientation === 'portrait';
  return (
    <Modal title={t('staff.trying', { title: game.title })} onClose={onClose} wide footer={<Button onClick={onClose}>{t('common.close')}</Button>}>
      {game.playable ? (
        <div className="mx-auto overflow-hidden rounded-xl bg-black" style={{ aspectRatio: tall ? '9 / 16' : '16 / 9', maxHeight: '68vh', width: tall ? 'min(100%, 38vh)' : '100%' }}>
          <iframe data-trial={game.id} src={playUrl(game.id, 'index.html')} title={game.title} allow="fullscreen; gamepad; autoplay" sandbox="allow-scripts allow-same-origin allow-pointer-lock" className="h-full w-full border-0" />
        </div>
      ) : <Empty>{t('staff.notBuilt')}</Empty>}
      <p className="mt-3 text-[13px] text-mute">{t('staff.tryingIsNotCounted')}</p>
    </Modal>
  );
}

// ───────── Overview ─────────

interface Series { perDay: number[]; sum: number; was: number; growth: number | null }
interface Dashboard {
  days: number; names: string[];
  people: { totalUsers: number; newUsers: Series; usersSoFar: number[]; plays: Series; players: Series; jobsDone: Series; jobsFailed: Series; gamesMade: Series } | null;
  money: { income: Series; usage: Series; cost: Series; top: { name: string; email: string; micro: number }[] } | null;
}

/** One figure of the period, with how it moved against the period before. `calm` is for figures where more is not better. */
function Figure({ label, value, series, calm, t }: { label: string; value: string; series: Series; calm?: boolean; t: T }) {
  const g = series.growth;
  return (
    <Card className="p-4">
      <div className="text-[13px] text-dim">{label}</div>
      <div className="num mt-1 text-2xl font-semibold">{value}</div>
      <div className={cx('num mt-1 flex items-center gap-1 text-xs', g === null || calm ? 'text-mute' : g >= 0 ? 'text-ok' : 'text-err')}>
        {g === null ? t('staff.nothingBefore') : <>{g >= 0 ? <TrendingUp size={14} /> : <TrendingDown size={14} />}{t('staff.againstBefore', { percent: (g > 0 ? '+' : '') + g })}</>}
      </div>
    </Card>
  );
}

export function OverviewPage() {
  const t = useT();
  const [days, setDays] = useState('30');
  const data = useApi<Dashboard>(`/admin/dashboard?days=${days}`);
  const d = data.data;
  const p = d?.people, m = d?.money;
  // The newest day first: that is the one looked at most.
  const rows = d ? d.names.map((name, i) => ({ name, i })).reverse() : [];
  // The charts read oldest to newest, left to right.
  const perDay = d ? d.names.map((day, i) => ({
    day,
    ...(p ? { fresh: p.newUsers.perDay[i], soFar: p.usersSoFar[i], plays: p.plays.perDay[i], players: p.players.perDay[i], made: p.gamesMade.perDay[i], done: p.jobsDone.perDay[i], failed: p.jobsFailed.perDay[i] } : {}),
    ...(m ? { income: m.income.perDay[i] / 1e6, usage: m.usage.perDay[i] / 1e6, cost: m.cost.perDay[i] / 1e6 } : {}),
  })) : [];
  const dollars = (n: number) => '$' + (Math.abs(n) >= 100 ? Math.round(n).toLocaleString() : n.toFixed(2));
  return (
    <>
      <PageHead title={t('staff.overview')} sub={t('staff.overviewSub')}>
        <Select value={days} onChange={setDays} label={t('staff.period')} className="w-40" options={['7', '30', '90'].map((n) => ({ value: n, label: t('staff.lastDays', { n }) }))} />
      </PageHead>
      {!d ? <Empty>{data.error ? errorText(data.error, t) : t('common.loading')}</Empty> : (
        <>
          {p && (
            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-5" data-figures="people">
              <Figure t={t} label={t('staff.newUsers')} value={compact(p.newUsers.sum)} series={p.newUsers} />
              <Card className="p-4"><div className="text-[13px] text-dim">{t('staff.allUsers')}</div><div className="num mt-1 text-2xl font-semibold">{compact(p.totalUsers)}</div></Card>
              <Figure t={t} label={t('common.plays')} value={compact(p.plays.sum)} series={p.plays} />
              <Figure t={t} label={t('staff.gamesMade')} value={compact(p.gamesMade.sum)} series={p.gamesMade} />
              <Figure t={t} label={t('staff.runsFailed')} value={`${p.jobsFailed.sum} / ${p.jobsDone.sum + p.jobsFailed.sum}`} series={p.jobsFailed} calm />
            </div>
          )}
          {m && (
            <div className={cx('grid gap-3 sm:grid-cols-3', p && 'mt-3')} data-figures="money">
              <Figure t={t} label={t('staff.income')} value={usd(m.income.sum)} series={m.income} />
              <Figure t={t} label={t('staff.usage')} value={usd(m.usage.sum)} series={m.usage} />
              <Figure t={t} label={t('staff.cost')} value={usd(m.cost.sum)} series={m.cost} calm />
            </div>
          )}
          <div className="mt-5 grid gap-3 xl:grid-cols-2" data-charts>
            {p && <DayChart title={t('staff.chartAccounts')} rows={perDay} series={[
              { key: 'fresh', label: t('staff.newUsers'), color: CHART.blue, as: 'bar' },
              { key: 'soFar', label: t('staff.allUsers'), color: CHART.green, as: 'line', right: true },
            ]} />}
            {p && <DayChart title={t('staff.chartPlays')} rows={perDay} series={[
              { key: 'plays', label: t('common.plays'), color: CHART.blue, as: 'area' },
              { key: 'players', label: t('staff.players'), color: CHART.orange, as: 'line' },
            ]} />}
            {p && <DayChart title={t('staff.chartRuns')} rows={perDay} series={[
              { key: 'done', label: t('staff.runsDone'), color: CHART.green, as: 'bar', stack: 'runs' },
              { key: 'failed', label: t('staff.runsFailed'), color: CHART.bad, as: 'bar', stack: 'runs' },
              { key: 'made', label: t('staff.gamesMade'), color: CHART.amber, as: 'line' },
            ]} />}
            {m && <DayChart title={t('staff.chartMoney')} rows={perDay} format={dollars} series={[
              { key: 'income', label: t('staff.income'), color: CHART.green, as: 'bar' },
              { key: 'usage', label: t('staff.usage'), color: CHART.blue, as: 'line' },
              { key: 'cost', label: t('staff.cost'), color: CHART.orange, as: 'line' },
            ]} />}
          </div>
          <h2 className="mb-3 mt-8 text-lg font-semibold">{t('staff.byDay')}</h2>
          <Card>
            <Table head={<tr><th>{t('common.date')}</th>
              {p && <><th className="text-right">{t('staff.newUsers')}</th><th className="text-right">{t('staff.allUsers')}</th><th className="text-right">{t('common.plays')}</th><th className="text-right">{t('staff.players')}</th><th className="text-right">{t('staff.gamesMade')}</th><th className="text-right">{t('staff.runsDone')}</th><th className="text-right">{t('staff.runsFailed')}</th></>}
              {m && <><th className="text-right">{t('staff.income')}</th><th className="text-right">{t('staff.usage')}</th><th className="text-right">{t('staff.cost')}</th></>}</tr>}>
              {rows.map(({ name, i }) => (
                <tr key={name}>
                  <td className="num whitespace-nowrap text-dim">{name}</td>
                  {p && <><td className="num text-right">{p.newUsers.perDay[i]}</td><td className="num text-right text-dim">{p.usersSoFar[i]}</td><td className="num text-right">{p.plays.perDay[i]}</td><td className="num text-right">{p.players.perDay[i]}</td><td className="num text-right">{p.gamesMade.perDay[i]}</td><td className="num text-right">{p.jobsDone.perDay[i]}</td><td className={cx('num text-right', p.jobsFailed.perDay[i] > 0 && 'text-err')}>{p.jobsFailed.perDay[i]}</td></>}
                  {m && <><td className="num text-right">{usd(m.income.perDay[i])}</td><td className="num text-right">{usd(m.usage.perDay[i])}</td><td className="num text-right">{usd(m.cost.perDay[i])}</td></>}
                </tr>
              ))}
            </Table>
          </Card>
          {m && m.top.length > 0 && (
            <>
              <h2 className="mb-3 mt-8 text-lg font-semibold">{t('staff.topSpenders')}</h2>
              <Card>
                <Table head={<tr><th>{t('common.creator')}</th><th className="text-right">{t('staff.usage')}</th></tr>}>
                  {m.top.map((x) => <tr key={x.email}><td><div className="font-medium">{x.name}</div><div className="text-[13px] text-dim">{x.email}</div></td><td className="num text-right">{usd(x.micro)}</td></tr>)}
                </Table>
              </Card>
            </>
          )}
          <p className="mt-4 text-[13px] text-mute">{t('staff.daysAreJapanTime')}</p>
        </>
      )}
    </>
  );
}

// ───────── Every account ─────────

interface Account { id: string; email: string; name: string; role: 'player' | 'creator' | 'admin'; admin_level: string | null; country: string | null; created_at: string; banned_at: string | null; games: number; plays: number }

export function UsersPage() {
  const t = useT();
  const { me } = useSession();
  const size = useSettings((s) => s.pageSize);
  const [query, setQuery] = useState('');
  const [asked, setAsked] = useState('');
  const [role, setRole] = useState('all');
  const [sort, setSort] = useState<Sort>({ by: null, dir: 'asc' });
  const [page, setPage] = useState(1);
  // The list is asked for a moment after the last key, not on every key.
  useEffect(() => { const id = setTimeout(() => { setAsked(query.trim()); setPage(1); }, 300); return () => clearTimeout(id); }, [query]);
  const data = useApi<{ users: Account[]; total: number }>(`/admin/users?q=${encodeURIComponent(asked)}&role=${role}&size=${size}&page=${page}${sort.by ? `&sort=${sort.by}&dir=${sort.dir}` : ''}`);
  const users = data.data?.users ?? [], total = data.data?.total ?? 0;
  const [stopping, setStopping] = useState<Account | null>(null);
  const suspend = async (u: Account, on: boolean) => {
    try { await api(`/admin/users/${u.id}/suspend`, { on }); toast(on ? t('admin.suspended') : t('admin.restored')); data.reload(); } catch (e) { toast(errorText(e, t), true); }
  };
  const th = (by: string, label: string) => <SortTh by={by} sort={sort} onSort={(s) => { setSort(s); setPage(1); }}>{label}</SortTh>;
  const roleName = (u: Account) => (u.role === 'admin' ? levelName(u.admin_level === 'ops' || u.admin_level === 'finance' ? u.admin_level : 'super', t) : u.role === 'creator' ? t('common.creator') : t('common.player'));
  return (
    <>
      <PageHead title={t('staff.users')} sub={t('staff.usersSub')} />
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <SearchBox value={query} onChange={setQuery} placeholder={t('staff.searchNameOrEmail')} />
        <Select value={role} onChange={(r) => { setRole(r); setPage(1); }} label={t('staff.kind')} className="w-44" options={[
          { value: 'all', label: t('common.all') }, { value: 'player', label: t('common.player') }, { value: 'creator', label: t('common.creator') }, { value: 'admin', label: t('staff.company') },
        ]} />
      </div>
      <Card>
        {users.length ? (
          <>
            <Table head={<tr>{th('name', t('staff.account'))}{th('role', t('staff.kind'))}<th>{t('common.status')}</th><th>{t('staff.country')}</th><th className="text-right">{t('admin.games')}</th><th className="text-right">{t('common.plays')}</th>{th('created', t('admin.since'))}<th /></tr>}>
              {users.map((u) => (
                <tr key={u.id} data-user={u.id}>
                  <td><div className="font-medium">{u.name}</div><div className="text-[13px] text-dim">{u.email}</div></td>
                  <td><Pill tone={u.role === 'admin' ? 'warn' : u.role === 'creator' ? 'ok' : 'neutral'}>{roleName(u)}</Pill></td>
                  <td><Pill tone={u.banned_at ? 'err' : 'ok'}>{u.banned_at ? t('admin.suspended2') : t('admin.active')}</Pill></td>
                  <td className="num text-dim">{u.country ?? '—'}</td>
                  <td className="num text-right">{u.games}</td>
                  <td className="num text-right">{compact(u.plays)}</td>
                  <td className="num text-dim">{day(u.created_at)}</td>
                  <td>
                    <div className="flex justify-end">
                      {u.role === 'admin' || u.id === me?.id ? null : u.banned_at
                        ? <Button size="sm" onClick={() => suspend(u, false)}>{t('admin.restore')}</Button>
                        : <Button size="sm" kind="ghost" onClick={() => setStopping(u)}><Ban size={15} />{t('admin.suspend')}</Button>}
                    </div>
                  </td>
                </tr>
              ))}
            </Table>
            <Pager total={total} page={page} pages={Math.max(1, Math.ceil(total / size))} size={size} setPage={setPage} setSize={(n) => { useSettings.getState().setPageSize(n); setPage(1); }} />
          </>
        ) : <div className="p-4"><Empty>{data.error ? errorText(data.error, t) : data.loading ? t('common.loading') : t('staff.noAccountsMatch')}</Empty></div>}
      </Card>
      {stopping && (
        <Modal title={t('staff.suspendThisAccount')} onClose={() => setStopping(null)} onSubmit={() => { void suspend(stopping, true); setStopping(null); }}
          footer={<><Button onClick={() => setStopping(null)}>{t('common.cancel')}</Button><Button kind="danger" type="submit">{t('admin.suspend')}</Button></>}>
          <p className="text-dim">{t('staff.suspendMeans', { name: stopping.name })}</p>
        </Modal>
      )}
    </>
  );
}

// ───────── Company accounts ─────────

interface Staff { id: string; email: string; name: string; level: Level; created_at: string }

export function AdminsPage() {
  const t = useT();
  const { me } = useSession();
  const data = useApi<{ admins: Staff[] }>('/admin/admins');
  const list = useList(data.data?.admins ?? [], { text: (a) => a.name + ' ' + a.email, sort: { name: (a) => a.name, level: (a) => a.level, since: (a) => a.created_at } });
  const [adding, setAdding] = useState(false);
  const [email, setEmail] = useState('');
  const [level, setLevel] = useState('ops');
  const [removing, setRemoving] = useState<Staff | null>(null);
  const levels = [{ value: 'ops', label: levelName('ops', t) }, { value: 'finance', label: levelName('finance', t) }];
  const give = async (to: string, as: string, done: string) => {
    try { await api('/admin/admins', { email: to, level: as }); toast(done); setAdding(false); setEmail(''); data.reload(); } catch (e) { toast(errorText(e, t), true); }
  };
  const remove = async (a: Staff) => {
    try { await api(`/admin/admins/${a.id}/remove`, {}); toast(t('staff.removed')); data.reload(); } catch (e) { toast(errorText(e, t), true); }
  };
  return (
    <>
      <PageHead title={t('staff.admins')} sub={t('staff.adminsSub')}>
        <Button kind="primary" data-action="add-admin" onClick={() => setAdding(true)}><ShieldPlus size={17} />{t('staff.addAdmin')}</Button>
      </PageHead>
      <div className="mb-4 grid gap-3 text-[14px] sm:grid-cols-3">
        {(['super', 'ops', 'finance'] as Level[]).map((l) => (
          <Card key={l} className="p-4"><div className="font-medium">{levelName(l, t)}</div><div className="mt-1 text-dim">{l === 'super' ? t('staff.superCan') : l === 'ops' ? t('staff.opsCan') : t('staff.financeCan')}</div></Card>
        ))}
      </div>
      <div className="mb-4 flex"><SearchBox value={list.query} onChange={list.setQuery} placeholder={t('staff.searchNameOrEmail')} /></div>
      <Card>
        {list.found.length ? (
          <>
            <Table head={<tr>{list.th('name', t('staff.account'))}{list.th('level', t('staff.level'))}{list.th('since', t('admin.since'))}<th /></tr>}>
              {list.paged.rows.map((a) => (
                <tr key={a.id} data-admin={a.email}>
                  <td><div className="font-medium">{a.name}</div><div className="text-[13px] text-dim">{a.email}</div></td>
                  <td>{a.level === 'super' || a.id === me?.id
                    ? <Pill tone="warn">{levelName(a.level, t)}</Pill>
                    : <Select value={a.level} className="w-40" options={levels} onChange={(to) => give(a.email, to, t('staff.levelChanged'))} />}</td>
                  <td className="num text-dim">{day(a.created_at)}</td>
                  <td><div className="flex justify-end">{a.level !== 'super' && a.id !== me?.id && <Button size="sm" kind="danger" onClick={() => setRemoving(a)}><Trash2 size={15} />{t('staff.remove')}</Button>}</div></td>
                </tr>
              ))}
            </Table>
            <Pager {...list.paged} />
          </>
        ) : <div className="p-4"><Empty>{data.error ? errorText(data.error, t) : data.loading ? t('common.loading') : t('staff.noAccountsMatch')}</Empty></div>}
      </Card>
      <p className="mt-4 text-[13px] text-mute">{t('staff.superIsSetElsewhere')}</p>
      {adding && (
        <Modal title={t('staff.addAdmin')} onClose={() => setAdding(false)} onSubmit={() => give(email.trim(), level, t('staff.added'))}
          footer={<><Button onClick={() => setAdding(false)}>{t('common.cancel')}</Button><Button kind="primary" type="submit" disabled={!email.trim()}>{t('common.add')}</Button></>}>
          <Field label={t('staff.email')} hint={t('staff.emailHint')}>
            <input data-admin-email value={email} onChange={(e) => setEmail(e.target.value)} autoFocus type="email" placeholder="name@example.com" className={inputClass} />
          </Field>
          <Field label={t('staff.level')}><Select value={level} onChange={setLevel} options={levels} className="w-full" /></Field>
        </Modal>
      )}
      {removing && (
        <Modal title={t('staff.removeThisAdmin')} onClose={() => setRemoving(null)} onSubmit={() => { void remove(removing); setRemoving(null); }}
          footer={<><Button onClick={() => setRemoving(null)}>{t('common.cancel')}</Button><Button kind="danger" type="submit">{t('staff.remove')}</Button></>}>
          <p className="text-dim">{t('staff.removeMeans', { name: removing.name })}</p>
        </Modal>
      )}
    </>
  );
}
