// Is a guess right, nearly right, or wrong? Kind to typing slips, articles, plurals, and to the two ways of writing Japanese.

import { entry } from './deck';
import type { Tongue } from './words';

export type Verdict = 'right' | 'close' | 'wrong';
/** Letters only: small, narrow, hiragana, without spaces, marks and long-vowel strokes. */
export function plain(text: string): string {
  return text.normalize('NFKC').toLowerCase().replace(/[\u30a1-\u30f6]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0x60)).replace(/[^\p{L}\p{N}]/gu, '').replace(/ー/g, '');
}
/** Slips between two words: wrong, missing, additional and swapped letters. */
export function slips(a: string, b: string): number {
  const d = Array.from({ length: a.length + 1 }, (_, i) => Array.from({ length: b.length + 1 }, (_, k) => (i ? (k ? 0 : i) : k)));
  for (let i = 1; i <= a.length; i++) for (let k = 1; k <= b.length; k++) {
    const same = a[i - 1] === b[k - 1] ? 0 : 1;
    d[i][k] = Math.min(d[i - 1][k] + 1, d[i][k - 1] + 1, d[i - 1][k - 1] + same);
    if (i > 1 && k > 1 && a[i - 1] === b[k - 2] && a[i - 2] === b[k - 1]) d[i][k] = Math.min(d[i][k], d[i - 2][k - 2] + 1);
  }
  return d[a.length][b.length];
}
const bare = (t: string): string => t.normalize('NFKC').toLowerCase().trim().replace(/^(it'?s |is it |a |an |the |to )+/, '');
const single = (t: string): string => (t.length > 4 && t.endsWith('es') && /(s|x|sh|ch)es$/.test(t) ? t.slice(0, -2) : t.length > 3 && t.endsWith('s') && !t.endsWith('ss') ? t.slice(0, -1) : t);

/** The word may be said in any of the three languages: a room may be a mixed one. Whether it was near is told for the language of the room. */
export function judge(text: string, word: number, tongue: Tongue): Verdict {
  const e = entry(word), g = plain(text), en = plain(bare(text));
  if (!g) return 'wrong';
  if ([...e.ja, ...e.zh].some((w) => plain(w) === g) || e.en.some((w) => { const p = plain(w); return p === en || p === g || single(p) === single(en); })) return 'right';
  // "It's a big dog" names the dog.
  const parts = bare(text).split(/[^\p{L}\p{N}]+/u).filter(Boolean), whole = ` ${parts.map(single).join(' ')} `;
  const inside = parts.length > 1 && parts.length < 7 && e.en.some((w) => whole.includes(` ${w.toLowerCase().split(/[^a-z0-9]+/).map(single).join(' ')} `));
  if (inside) return 'right';
  for (const w of e[tongue]) {
    const p = tongue === 'en' ? plain(w) : plain(w), q = tongue === 'en' ? en : g, n = slips(p, q);
    if (tongue === 'en') { if (p.length > 3 && n <= (p.length > 6 ? 2 : 1)) return 'close'; if (p.length > 4 && q.length > 3 && (p.includes(q) || q.includes(p))) return 'close'; }
    else if (tongue === 'ja') { if (p.length > 2 && n === 1) return 'close'; if (p.length > 1 && q.length > 1 && (p.includes(q) || q.includes(p))) return 'close'; }
    else if (p.length > 1 && q.length <= p.length + 2 && ([...p].filter((c) => q.includes(c)).length >= Math.ceil(p.length / 2))) return 'close';
  }
  return 'wrong';
}

/** The blanks: every letter a line, spaces stay; `open` of them are told, always the same ones for a seed. */
export function blanks(word: number, tongue: Tongue, open: number, seed: number): string {
  const w = [...entry(word)[tongue][0]], places = w.map((c, i) => (/[\p{L}\p{N}ー]/u.test(c) ? i : -1)).filter((i) => i >= 0);
  const show = new Set<number>(); let q = seed;
  const most = places.length < 3 ? 0 : Math.max(1, Math.floor(places.length / 3));
  for (let k = 0; k < Math.min(open, most); k++) { q = (Math.imul(q, 1103515245) + 12345) >>> 0; show.add(places.splice((q >>> 8) % places.length, 1)[0]); }
  return w.map((c, i) => (c === ' ' ? '  ' : !places.includes(i) || show.has(i) ? c : '_')).join(' ');
}
