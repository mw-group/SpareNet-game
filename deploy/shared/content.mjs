// Writes the content a game keeps on the platform (tools/content.mjs) as SQL for the table game_content.

import { contentRows } from '../../tools/content.mjs';

/** D1 takes statements of at most 100,000 bytes; a longer text is put together from pieces of this size. */
const PIECE_BYTES = 60_000;
const quote = (text) => `'${text.replaceAll("'", "''")}'`;

/** Cuts a text into pieces of at most `most` bytes, never inside a character. */
function pieces(text, most) {
  const out = [];
  let piece = '', size = 0;
  for (const c of text) {
    // A quote is written twice in SQL.
    const n = c === "'" ? 2 : Buffer.byteLength(c);
    if (size + n > most) { out.push(piece); piece = ''; size = 0; }
    piece += c; size += n;
  }
  out.push(piece);
  return out;
}

/**
 * The statements that store one game's content for one version. Running them twice gives the same rows. The last
 * one makes scores of this game count only through the gate, unless staff chose a stricter level already.
 */
export function contentSql(pack, version, most = PIECE_BYTES) {
  const out = [`delete from game_content where game_id = ${quote(pack.game)} and version = ${quote(version)};`];
  for (const [game, v, name, part, data] of contentRows(pack, version)) {
    const [first, ...rest] = pieces(data, most);
    out.push(`insert into game_content(game_id, version, name, part, data) values (${quote(game)}, ${quote(v)}, ${quote(name)}, ${part}, ${quote(first)});`);
    for (const more of rest) out.push(`update game_content set data = data || ${quote(more)} where game_id = ${quote(game)} and version = ${quote(v)} and name = ${quote(name)} and part = ${part};`);
  }
  out.push(`update game_games set gate = 'medium' where id = ${quote(pack.game)} and gate in ('none', 'weak');`);
  return out.join('\n') + '\n';
}
