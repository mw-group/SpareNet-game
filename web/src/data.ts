// The shapes of what the API returns, and the names of categories and states in three languages.
// No sample data lives in the site any more: everything shown comes from /api/.

import type { T } from './i18n';

export type Category = 'action' | 'puzzle' | 'arcade' | 'platformer' | 'shooter' | 'casual' | 'strategy' | 'story';
export type Rating = 'all' | '12' | '15' | '18';
export const RATINGS: Rating[] = ['all', '12', '15', '18'];
/** 'all' reads "All ages", the others "15+". */
export const ratingName = (r: Rating, t: T) => (r === 'all' ? t('All ages', '全年齢', '全年龄') : r + '+');
export type GameStatus = 'draft' | 'review' | 'listed' | 'rejected' | 'unlisted';

export interface Game {
  /** Only in a player's history: when they last played it, how often, and their best score if they have one. */
  lastPlayed?: string;
  timesPlayed?: number;
  best?: number | null;
  id: string;
  title: string;
  blurb: string;
  category: Category;
  creator: string;
  plays: number;
  likes: number;
  minutes: number;
  /** How many people can play at the same time. */
  players: number;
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

export const CATEGORIES: Category[] = ['action', 'puzzle', 'arcade', 'platformer', 'shooter', 'casual', 'strategy', 'story'];

export function categoryName(c: Category, t: T): string {
  switch (c) {
    case 'action': return t('Action', 'アクション', '动作');
    case 'puzzle': return t('Puzzle', 'パズル', '益智');
    case 'arcade': return t('Arcade', 'アーケード', '街机');
    case 'platformer': return t('Platformer', 'プラットフォーマー', '平台跳跃');
    case 'shooter': return t('Shooter', 'シューティング', '射击');
    case 'casual': return t('Casual', 'カジュアル', '休闲');
    case 'strategy': return t('Strategy', 'ストラテジー', '策略');
    case 'story': return t('Story', 'ストーリー', '剧情');
  }
}

export function statusName(s: GameStatus, t: T): string {
  switch (s) {
    case 'draft': return t('Draft', '下書き', '草稿');
    case 'review': return t('In review', '審査中', '审核中');
    case 'listed': return t('Live', '公開中', '已上架');
    case 'rejected': return t('Rejected', '差し戻し', '未通过');
    case 'unlisted': return t('Unlisted', '非公開', '已下架');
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
