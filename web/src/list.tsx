// One way to search, sort and page a list, shared by the console pages.

import { ArrowDown, ArrowUp, ChevronsUpDown, Search } from 'lucide-react';
import { useMemo, useState, type ReactNode } from 'react';
import { cx, usePaged } from './ui';

/** Which column a list is sorted by. `by` null means the order the rows came in. */
export interface Sort { by: string | null; dir: 'asc' | 'desc' }

/** A click on a heading goes from unsorted to ascending, to descending, and back to unsorted. */
export function nextSort(sort: Sort, by: string): Sort {
  if (sort.by !== by) return { by, dir: 'asc' };
  return sort.dir === 'asc' ? { by, dir: 'desc' } : { by: null, dir: 'asc' };
}

/** A table heading that sorts by its column when pressed. */
export function SortTh({ by, sort, onSort, right, children }: { by: string; sort: Sort; onSort: (next: Sort) => void; right?: boolean; children: ReactNode }) {
  const on = sort.by === by;
  const Icon = !on ? ChevronsUpDown : sort.dir === 'asc' ? ArrowUp : ArrowDown;
  return (
    <th className={cx(right && 'text-right')} aria-sort={!on ? 'none' : sort.dir === 'asc' ? 'ascending' : 'descending'}>
      <button type="button" data-sort={by} onClick={() => onSort(nextSort(sort, by))} className={cx('inline-flex items-center gap-1 hover:text-ink', on && 'text-ink')}>
        {children}<Icon size={14} className={cx(!on && 'opacity-50')} />
      </button>
    </th>
  );
}

export function SearchBox({ value, onChange, placeholder }: { value: string; onChange: (v: string) => void; placeholder: string }) {
  return (
    <div className="flex h-10 min-w-52 flex-1 items-center gap-2 rounded-[10px] border border-line bg-panel px-3 focus-within:border-pri sm:max-w-xs">
      <Search size={16} className="text-mute" />
      <input data-list-search value={value} onChange={(e) => onChange(e.target.value)} placeholder={placeholder} aria-label={placeholder} className="w-full bg-transparent outline-none placeholder:text-mute" />
    </div>
  );
}

/**
 * Search, sorting and paging for a list that is whole in the page.
 * `text` gives the words a row is found by; `sort` gives, per column, the value its rows are ordered by.
 */
export function useList<R>(all: R[], { text, sort: keys = {} }: { text?: (row: R) => string; sort?: Record<string, (row: R) => string | number | null> }) {
  const [query, setQuery] = useState('');
  const [sort, setSort] = useState<Sort>({ by: null, dir: 'asc' });
  const found = useMemo(() => {
    const q = query.trim().toLowerCase();
    const rows = q && text ? all.filter((r) => text(r).toLowerCase().includes(q)) : [...all];
    const key = sort.by ? keys[sort.by] : undefined;
    if (key) {
      const sign = sort.dir === 'asc' ? 1 : -1;
      rows.sort((a, b) => {
        const x = key(a), y = key(b);
        // Rows without a value stay at the end whichever way the list is sorted.
        if (x === null || y === null) return x === y ? 0 : x === null ? 1 : -1;
        return sign * (typeof x === 'number' && typeof y === 'number' ? x - y : String(x).localeCompare(String(y)));
      });
    }
    return rows;
  }, [all, query, sort]);
  const paged = usePaged(found);
  const th = (by: string, label: ReactNode, right?: boolean) => <SortTh key={by} by={by} sort={sort} onSort={setSort} right={right}>{label}</SortTh>;
  return { paged, found, query, setQuery, sort, th };
}
