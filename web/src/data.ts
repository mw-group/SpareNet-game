// The shapes of what the API returns, and the names of categories and states in three languages.
// No sample data lives in the site any more: everything shown comes from /api/.

import { CATEGORIES as ALL_CATEGORIES, type Category, type Tag } from '../../server/taxonomy';
import type { Key, T } from './i18n';

export type { Category, Tag };
export type Rating = 'all' | '12' | '15' | '18';
export const RATINGS: Rating[] = ['all', '12', '15', '18'];
/** 'all' reads "All ages", the others "15+". */
export const ratingName = (r: Rating, t: T) => (r === 'all' ? t('data.allAges') : r + '+');
export type GameStatus = 'draft' | 'review' | 'listed' | 'rejected' | 'unlisted';

/** The title and the one-line text of a game by language; the English ones are what the other languages fall back to. */
export interface GameTexts { title: Record<'en' | 'ja' | 'zh', string>; blurb: Record<'en' | 'ja' | 'zh', string> }

export interface Game {
  /** Only in a player's history: when they last played it, how often, and their best score if they have one. */
  lastPlayed?: string;
  timesPlayed?: number;
  best?: number | null;
  id: string;
  title: string;
  blurb: string;
  /** Only in the admin list: the title and the one-line text in every language, as they are edited there. */
  texts?: GameTexts;
  /** On a game's own page: its description and its manual by language, when the game keeps them with the site. */
  about?: Partial<Record<'en' | 'ja' | 'zh', string>> | null;
  manual?: ManualFile | null;
  category: Category;
  // Absent in answers of a server that was started before tags existed.
  tags?: Tag[];
  creator: string;
  plays: number;
  likes: number;
  minutes: number;
  /** How many people can play at the same time. */
  players: number;
  /** The players can sit at different devices and meet in a room. */
  online: boolean;
  /** The size the game was designed for, width and height; its frame on the site has exactly this shape. */
  screen: [number, number];
  /** From which age the game is meant. */
  rating: Rating;
  /** On a game's own page: why this visitor may not play a rated game yet. */
  gate?: 'sign_in' | 'age_missing' | 'too_young' | null;
  status: GameStatus;
  featured: boolean;
  /** ISO times. */
  created: string;
  updated: string;
  orientation: 'portrait' | 'landscape';
  /** Two colours for the generated cover. */
  cover: [string, string];
  /** True when a build of this game exists and can be played. */
  playable: boolean;
  /** Why the last review sent it back, when it did. */
  reviewNote: string | null;
  // Present on the game page for a signed-in player.
  liked?: boolean;
  favorite?: boolean;
  // Present in the studio list.
  earnedMicro?: number;
  // Present in the admin lists.
  email?: string;
  auto?: { verdict: 'approve' | 'reject' | 'flag'; note: string | null } | null;
}

export const CATEGORIES: readonly Category[] = ALL_CATEGORIES;

const CATEGORY_KEYS: Record<Category, Key> = {
  arcade: 'data.arcade', action: 'data.action', shooter: 'data.shooter', puzzle: 'data.puzzle', runner: 'data.runner', racing: 'data.racing', sports: 'data.sports',
  strategy: 'data.strategy', rpg: 'data.rpg', arpg: 'data.arpg', adventure: 'data.adventure', simulation: 'data.simulation', board: 'data.board', rhythm: 'data.rhythm',
  dressup: 'data.dressup', raising: 'data.raising', horror: 'data.horror', sandbox: 'data.sandbox', party: 'data.party', educational: 'data.educational', casual: 'data.casual',
};
/** The genre's name. A genre this site does not know (an older database) reads as it is stored. */
export const categoryName = (c: Category, t: T): string => (CATEGORY_KEYS[c] ? t(CATEGORY_KEYS[c]) : String(c));

export function statusName(s: GameStatus, t: T): string {
  switch (s) {
    case 'draft': return t('data.draft');
    case 'review': return t('data.inReview');
    case 'listed': return t('data.live');
    case 'rejected': return t('data.rejected');
    case 'unlisted': return t('data.unlisted');
  }
}

export const STATUS_TONE: Record<GameStatus, 'neutral' | 'pri' | 'ok' | 'warn' | 'err'> = {
  draft: 'neutral', review: 'warn', listed: 'ok', rejected: 'err', unlisted: 'neutral',
};

/** Money is kept in whole micro-dollars everywhere; this is the only place it becomes text. */
export function usd(micro: number): string {
  return '$' + (micro / 1e6).toFixed(2);
}

/** "2026-12-23T01:02:03.000Z" → "2026-12-23" in the visitor's own time zone. */
export function day(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

/** The manual of a game in one language: the goal, how a round goes, what each input does, and a few tips. */
export interface ManualText { goal: string; steps: string[]; controls?: { input: string; does: string }[]; tips?: string[] }
export type ManualFile = Partial<Record<'en' | 'ja' | 'zh', ManualText>>;
/** A text that exists in some of the three languages, in the reader's language where it has it, otherwise in English, otherwise in any. */
export function inLang<V>(texts: Partial<Record<'en' | 'ja' | 'zh', V>> | null | undefined, lang: string): V | undefined {
  return texts ? texts[lang as 'en'] ?? texts.en ?? Object.values(texts)[0] : undefined;
}
