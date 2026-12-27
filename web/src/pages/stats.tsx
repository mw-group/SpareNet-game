// Creator studio: how one game is being played. The numbers come from the notes the engine sends
// (engine/cocos/analytics.ts); they are counted per visit and never say who played.

import { ArrowLeft } from 'lucide-react';
import { useState } from 'react';
import { errorText, useApi } from '../api';
import type { Game } from '../data';
import { compact, useT, type Key, type T } from '../i18n';
import { navigate } from '../router';
import { Button, Card, Empty, PageHead, Select, Stat, Table } from '../ui';

interface Stats {
  days: number;
  total: { visits: number; seconds: number; avg_seconds: number; avg_load_ms: number; visits_with_errors: number };
  byDay: { day: string; visits: number; seconds: number }[];
  byDevice: { device: string; visits: number }[];
  byCountry: { country: string; visits: number }[];
  scenes: { scene: string; visits: number }[];
  events: { name: string; times: number; visits: number }[];
  faults?: { message: string; times: number; visits: number; last: string }[];
}

const DEVICE: Record<string, Key> = { phone: 'stats.phone', tablet: 'stats.tablet', desktop: 'stats.desktop' };
const PERIODS = [7, 30, 90];

/** A length of time in the reader's words: seconds below a minute, minutes and seconds below an hour, then hours and minutes. */
function span(seconds: number, t: T): string {
  const s = Math.max(0, Math.round(seconds));
  if (s < 60) return t('stats.sec', { s });
  if (s < 3600) return t('stats.minSec', { m: Math.floor(s / 60), s: s % 60 });
  return t('stats.hourMin', { h: Math.floor(s / 3600), m: Math.floor((s % 3600) / 60) });
}

/** Every day of the period, also the ones without a visit, oldest first. */
function allDays(days: number, rows: Stats['byDay']): Stats['byDay'] {
  const known = new Map(rows.map((r) => [r.day, r]));
  const out: Stats['byDay'] = [];
  const today = Date.now();
  for (let i = days - 1; i >= 0; i--) {
    const day = new Date(today - i * 86_400_000).toISOString().slice(0, 10);
    out.push(known.get(day) ?? { day, visits: 0, seconds: 0 });
  }
  return out;
}

/** Rows of a name, a bar as long as its share of the largest value, and the value. */
function Bars({ rows }: { rows: { name: string; value: number }[] }) {
  const top = Math.max(1, ...rows.map((r) => r.value));
  return (
    <div className="space-y-2">
      {rows.map((r) => (
        <div key={r.name} className="flex items-center gap-3 text-[13px]">
          <div className="w-32 shrink-0 truncate text-dim" title={r.name}>{r.name}</div>
          <div className="h-2 min-w-0 flex-1 rounded-full bg-line"><div className="h-2 rounded-full bg-pri" style={{ width: `${(r.value / top) * 100}%` }} /></div>
          <div className="num w-12 shrink-0 text-right">{compact(r.value)}</div>
        </div>
      ))}
    </div>
  );
}

export function StatsPage({ id }: { id: string }) {
  const t = useT();
  const [days, setDays] = useState('30');
  const game = useApi<{ game: Game }>(`/games/${id}`);
  const stats = useApi<Stats>(`/studio/games/${id}/stats?days=${days}`);
  const s = stats.data;
  const perDay = s ? allDays(s.days, s.byDay) : [];
  const most = Math.max(1, ...perDay.map((d) => d.visits));
  return (
    <>
      <PageHead title={game.data?.game.title ?? t('stats.title')} sub={t('stats.sub')}>
        <Select value={days} onChange={setDays} label={t('stats.period')} className="w-44" options={PERIODS.map((n) => ({ value: String(n), label: t('stats.lastDays', { n }) }))} />
        <Button onClick={() => navigate('/studio/games')}><ArrowLeft size={16} />{t('common.myGames')}</Button>
      </PageHead>
      {!s || !s.total.visits ? (
        <Card className="p-4"><Empty>{stats.error ? errorText(stats.error, t) : stats.loading ? t('common.loading') : t('stats.nothingYet')}</Empty></Card>
      ) : (
        <div className="space-y-4" data-stats>
          <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
            <Stat label={t('stats.visits')} value={compact(s.total.visits)} />
            <Stat label={t('stats.totalTime')} value={span(s.total.seconds, t)} />
            <Stat label={t('stats.avgTime')} value={span(s.total.avg_seconds, t)} />
            <Stat label={t('stats.avgLoad')} value={t('stats.secOne', { s: (s.total.avg_load_ms / 1000).toFixed(1) })} />
            <Stat label={t('stats.faulty')} value={`${Math.round((s.total.visits_with_errors / s.total.visits) * 100)}%`} hint={t('stats.faultyHint')} />
          </div>
          <Card className="p-4">
            <div className="mb-3 font-medium">{t('stats.perDay')}</div>
            <div className="flex h-36 items-end gap-[2px]" data-stats-days>
              {perDay.map((d) => (
                <div key={d.day} className="flex h-full min-w-0 flex-1 items-end" title={`${d.day}  ${d.visits}`}>
                  <div className={d.visits ? 'w-full rounded-t bg-pri' : 'w-full rounded-t bg-line'} style={{ height: d.visits ? `${Math.max(4, (d.visits / most) * 100)}%` : '2px' }} />
                </div>
              ))}
            </div>
            <div className="num mt-2 flex justify-between text-xs text-mute"><span>{perDay[0]?.day}</span><span>{perDay[perDay.length - 1]?.day}</span></div>
          </Card>
          <div className="grid gap-4 lg:grid-cols-2">
            <Card className="p-4">
              <div className="mb-3 font-medium">{t('stats.devices')}</div>
              <Bars rows={s.byDevice.map((d) => ({ name: DEVICE[d.device] ? t(DEVICE[d.device]) : t('stats.unknown'), value: d.visits }))} />
            </Card>
            <Card className="p-4">
              <div className="mb-3 font-medium">{t('stats.countries')}</div>
              <Bars rows={s.byCountry.map((c) => ({ name: c.country || t('stats.unknown'), value: c.visits }))} />
            </Card>
          </div>
          <Card className="p-4">
            <div className="font-medium">{t('stats.scenes')}</div>
            <p className="mb-3 mt-1 text-[13px] text-dim">{t('stats.scenesHint')}</p>
            <Bars rows={s.scenes.map((x) => ({ name: x.scene, value: x.visits }))} />
          </Card>
          {s.events.length > 0 && (
            <Card>
              <div className="px-4 pt-4 font-medium">{t('stats.events')}</div>
              <p className="px-4 pb-2 pt-1 text-[13px] text-dim">{t('stats.eventsHint')}</p>
              <Table head={<tr><th>{t('stats.event')}</th><th className="text-right">{t('stats.times')}</th><th className="text-right">{t('stats.inVisits')}</th></tr>}>
                {s.events.map((e) => (
                  <tr key={e.name}><td className="num">{e.name}</td><td className="num text-right">{compact(e.times)}</td><td className="num text-right">{compact(e.visits)}</td></tr>
                ))}
              </Table>
            </Card>
          )}
          {(s.faults?.length ?? 0) > 0 && (
            <Card>
              <div className="px-4 pt-4 font-medium">{t('stats.faults')}</div>
              <p className="px-4 pb-2 pt-1 text-[13px] text-dim">{t('stats.faultsHint')}</p>
              <Table head={<tr><th>{t('stats.fault')}</th><th className="text-right">{t('stats.times')}</th><th className="text-right">{t('stats.inVisits')}</th></tr>}>
                {s.faults!.map((f) => (
                  <tr key={f.message}><td className="num break-all">{f.message}</td><td className="num text-right">{compact(f.times)}</td><td className="num text-right">{compact(f.visits)}</td></tr>
                ))}
              </Table>
            </Card>
          )}
          <p className="text-xs text-mute">{t('stats.privacy')}</p>
        </div>
      )}
    </>
  );
}
