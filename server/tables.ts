// Every table and index of the game service carries the prefix game_, so that the service can share a database
// with others. The first databases were made without it; this is the list that brings one of them up to date.
// No Node imports: the local opener (local.ts) and the release of the online database both use it.

/** Tables as they were first named. Each is now `game_<name>`. */
export const OLD_TABLES = ['users', 'avatars', 'sessions', 'invites', 'vouchers', 'topups', 'games', 'versions', 'prompts', 'assets', 'likes', 'favorites', 'plays',
  'scores', 'comments', 'friends', 'friend_codes', 'credit_ledger', 'earnings_ledger', 'reviews', 'jobs', 'job_events', 'rate', 'audit', 'settings'];

/** Indexes as they were first named. Each is made again by schema.sql as `game_<name>`. */
export const OLD_INDEXES = ['topups_user', 'games_status', 'games_owner', 'prompts_game', 'prompts_mark', 'plays_game', 'plays_user', 'scores_rank', 'comments_game',
  'comments_status', 'friends_to', 'credit_user', 'earnings_user', 'job_events_job'];

/** Three tables had names that the prefix now gives to others; they got names of their own. Renamed first. */
export const MOVED_FIRST: [string, string][] = [['game_assets', 'game_asset_links'], ['game_sessions', 'game_play_sessions'], ['game_events', 'game_play_events']];
const MOVED_INDEXES = ['game_sessions_game', 'game_events_game'];

/**
 * The statements that rename what a database still holds under the first names. Run them before schema.sql,
 * with the names of the tables that exist (`select name from sqlite_master where type = 'table'`). Safe to run
 * again: a database that is up to date gets no statement. The data stays where it is.
 */
export function renames(existing: string[]): string[] {
  const have = new Set(existing);
  // The table of accounts tells the two states apart: it is `users` before and `game_users` after.
  if (!have.has('users') || have.has('game_users')) return [];
  return [
    ...MOVED_FIRST.filter(([from]) => have.has(from)).map(([from, to]) => `alter table ${from} rename to ${to}`),
    ...OLD_TABLES.filter((t) => have.has(t)).map((t) => `alter table ${t} rename to game_${t}`),
    ...[...OLD_INDEXES, ...MOVED_INDEXES].map((i) => `drop index if exists ${i}`),
  ];
}
