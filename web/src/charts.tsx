// Charts of the console pages. One look for all of them: quiet grid, the site's own text colours, a fixed set of series colours.

import type { ReactNode } from 'react';
import { Area, Bar, CartesianGrid, ComposedChart, Legend, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Card } from './ui';

/** Series colours, in the order they are handed out. `bad` is for failures only. */
export const CHART = { blue: '#338ced', orange: '#e76624', green: '#00a888', amber: '#d28e05', pink: '#e24d8b', bad: '#dc3c3d' };

export interface Series { key: string; label: string; color: string; as: 'bar' | 'line' | 'area'; stack?: string; right?: boolean }

/**
 * Figures per day. `rows` has one object per day with `day` and one number per series key.
 * `format` turns a value into its text for the axis and the tooltip. A series with `right` gets its own scale on the right.
 */
export function DayChart({ title, rows, series, format = String, children }: { title: string; rows: Record<string, number | string>[]; series: Series[]; format?: (n: number) => string; children?: ReactNode }) {
  const tick = { fill: 'var(--dim)', fontSize: 12 };
  const right = series.some((s) => s.right);
  return (
    <Card className="p-4">
      <div className="mb-3 flex items-center justify-between gap-3"><h3 className="font-semibold">{title}</h3>{children}</div>
      <div className="h-64" data-chart={title}>
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={rows} margin={{ top: 4, right: right ? 0 : 8, bottom: 0, left: 0 }}>
            <CartesianGrid stroke="var(--line)" strokeOpacity={0.6} vertical={false} />
            {/* MM-DD is enough on the axis: the year is in the table below. */}
            <XAxis dataKey="day" tick={tick} tickLine={false} axisLine={{ stroke: 'var(--line)' }} tickFormatter={(d: string) => d.slice(5)} minTickGap={24} />
            <YAxis yAxisId="left" tick={tick} tickLine={false} axisLine={false} width={56} allowDecimals={false} tickFormatter={format} />
            {right && <YAxis yAxisId="right" orientation="right" tick={tick} tickLine={false} axisLine={false} width={48} allowDecimals={false} />}
            <Tooltip cursor={{ fill: 'var(--soft)', opacity: 0.5 }} formatter={(v, name) => [series.find((s) => s.label === name)?.right ? String(v) : format(Number(v)), name]}
              contentStyle={{ background: 'var(--panel)', border: '1px solid var(--line)', borderRadius: 10, color: 'var(--ink)', fontSize: 13 }} labelStyle={{ color: 'var(--dim)' }} itemStyle={{ color: 'var(--ink)' }} />
            <Legend iconType="circle" iconSize={8} wrapperStyle={{ fontSize: 12, color: 'var(--dim)' }} />
            {series.map((s) => {
              const axis = s.right ? 'right' : 'left';
              // Nothing moves when the page opens or the period changes: animated charts tire the eyes.
              if (s.as === 'bar') return <Bar key={s.key} yAxisId={axis} dataKey={s.key} name={s.label} fill={s.color} stackId={s.stack} radius={s.stack ? 0 : [3, 3, 0, 0]} maxBarSize={28} isAnimationActive={false} />;
              if (s.as === 'area') return <Area key={s.key} yAxisId={axis} dataKey={s.key} name={s.label} type="monotone" stroke={s.color} fill={s.color} fillOpacity={0.14} strokeWidth={2} dot={false} isAnimationActive={false} />;
              return <Line key={s.key} yAxisId={axis} dataKey={s.key} name={s.label} type="monotone" stroke={s.color} strokeWidth={2} dot={false} isAnimationActive={false} />;
            })}
          </ComposedChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}
