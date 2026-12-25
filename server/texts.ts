// The two texts a game page shows to players: the manual and the description. Written by the generation
// service and changed by the creator on the workbench; both go through `cleanTexts` before they are kept.

type Lang = 'en' | 'ja' | 'zh';
/** The manual of a game in one language, as the game page shows it (the same shape as a manual.json, see tools/manual.mjs). */
export interface ManualText { goal: string; steps: string[]; controls: { input: string; does: string }[]; tips: string[] }
/** What the game page tells players: how to play, and what kind of game it is. Each in the languages it was written in. */
export interface GameTexts { manual: Partial<Record<Lang, ManualText>>; about: Partial<Record<Lang, string>> }

const LANGS = ['en', 'ja', 'zh'] as const;
const line = (v: unknown, most: number) => (typeof v === 'string' ? v.replace(/\s+/g, ' ').trim().slice(0, most) : '');
/**
 * A manual and a description as they may be kept and shown: only the known fields, every text cut to a sane
 * length, a language left out when it lacks what a manual needs. Used for what a model wrote and for what a
 * creator sends from the workbench alike.
 */
export function cleanTexts(v: unknown): GameTexts {
  const raw = (v && typeof v === 'object' ? v : {}) as { manual?: Record<string, unknown>; about?: Record<string, unknown> };
  const out: GameTexts = { manual: {}, about: {} };
  for (const lang of LANGS) {
    const m = (raw.manual?.[lang] ?? {}) as { goal?: unknown; steps?: unknown; controls?: unknown; tips?: unknown };
    const lines = (list: unknown, most: number) => (Array.isArray(list) ? list.map((x) => line(x, 300)).filter(Boolean).slice(0, most) : []);
    const manual: ManualText = {
      goal: line(m.goal, 300), steps: lines(m.steps, 8), tips: lines(m.tips, 6),
      controls: (Array.isArray(m.controls) ? m.controls : []).map((c) => ({ input: line((c as { input?: unknown })?.input, 120), does: line((c as { does?: unknown })?.does, 200) })).filter((c) => c.input && c.does).slice(0, 12),
    };
    if (manual.goal && manual.steps.length) out.manual[lang] = manual;
    const about = typeof raw.about?.[lang] === 'string' ? (raw.about[lang] as string).replace(/\r/g, '').replace(/[ \t]+/g, ' ').replace(/\n{3,}/g, '\n\n').trim().slice(0, 2000) : '';
    if (about) out.about[lang] = about;
  }
  return out;
}
