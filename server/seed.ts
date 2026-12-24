// First rows for a new local database. Only real games are listed: nothing here invents plays or likes.
// Run with --demo to add the accounts used for trying the studio and the admin pages by hand.

import type { Db } from './db.ts';
import { INVITE_CREDIT_MICRO } from './app.ts';
import { OLD_CATEGORIES, packTags, type Tag } from './taxonomy.ts';

const STUDIO = 'metaware-studio';

const LAUNCH = [
  { id: 'meteor', title: 'Star Catcher', blurb: 'A small bear catches falling stars and sends them home, until a whole picture shines in the sky. Twelve nights and an endless one.', category: 'arcade', orientation: 'portrait', a: '#1d4a52', b: '#f0805a', minutes: 4 },
  { id: 'hyakki', title: 'Hyakki: Night Parade', blurb: 'Your talismans fly on their own. You just have to move. Dodge the parade, collect souls, pick new powers, and last five minutes until dawn, or banish the Lord of the Night. Alone, or side by side with a friend, on one screen or online.', category: 'shooter', orientation: 'portrait', a: '#141a33', b: '#f07a3c', minutes: 5, players: 2, online: true },
  { id: 'midnight-yatai', title: 'Midnight Yatai', blurb: 'Match ingredients to cook for the guests of a tiny late-night food stall. 20 nights of orders, skewers, embers and one very big pot.', category: 'puzzle', orientation: 'portrait', a: '#d8432f', b: '#241a3f', minutes: 5, screen: [720, 1360] },
  { id: 'kitsunebi', title: 'Foxfire Festival', blurb: 'A small fox carries a lantern through a night festival. Follow the fireflies, stomp the ghosts and reach the shrine before the light goes out.', category: 'action', orientation: 'landscape', a: '#1f1c52', b: '#ffb84d', minutes: 5 },
  { id: 'magpie-bridge', title: 'Magpie Bridge', blurb: 'Star stones sink into the Milky Way. Join the two banks with one colour and the stones fly off as a bridge of magpies.', category: 'puzzle', orientation: 'portrait', a: '#e8557f', b: '#181945', minutes: 5, screen: [720, 1360] },
  { id: 'tidelight', title: 'Tidelight', blurb: 'Run the old causeway ahead of the tide, gather light and wake the lighthouses.', category: 'runner', orientation: 'portrait', a: '#2b2a6b', b: '#ffc79a', minutes: 5 },
  { id: 'paper-duel', title: 'Paper Duel', blurb: 'Fold small animals and face what paper fears: turn-based card battles. Alone, or a duel against a friend, side by side or online.', category: 'board', orientation: 'portrait', a: '#d9483b', b: '#5c3d22', minutes: 10, players: 2, online: true, screen: [720, 1360] },
  { id: 'rust-garden', title: 'Rust Garden', blurb: 'The hedge-cutters have gone wild. Take the glasshouse back with a seed cannon: two stages, three seed weapons, two giant machines.', category: 'shooter', orientation: 'landscape', a: '#2c5a4c', b: '#ff8a3d', minutes: 10 },
  { id: 'dew-dye', title: 'Dew & Dye', blurb: 'Free the ladybugs asleep in the dew. Every shot dyes the drops it touches.', category: 'puzzle', orientation: 'portrait', a: '#57bd68', b: '#f0605f', minutes: 5, screen: [720, 1360] },
  { id: 'here-comes-the-rain', title: 'Here Comes the Rain', blurb: 'Guard the roofs, keep the town dry.', category: 'strategy', orientation: 'landscape', a: '#3a5480', b: '#e8604c', minutes: 10 },
  { id: 'clockwork-chick', title: 'Clockwork Chick', blurb: 'A wind-up tin chick hurries home across the toy workshop before cleaning time. Stomp, glide and pound through crates in seven short levels, with a giant sweeper on your heels.', category: 'action', orientation: 'landscape', a: '#2a6778', b: '#ffd23f', minutes: 10 },
  { id: 'toybox-golf', title: 'Toybox Golf', blurb: 'The ball carries what it rolls through. Alone, or with two to four friends, on one device or online.', category: 'sports', orientation: 'portrait', a: '#2f86e0', b: '#ffc42e', minutes: 10, players: 4, online: true, screen: [720, 1360] },
  { id: 'snowball-run', title: 'Snowball Run', blurb: 'Grow big or stay small?', category: 'runner', orientation: 'portrait', a: '#3f8fe6', b: '#e4593f', minutes: 5 },
  { id: 'tide-cards', title: 'Tide Solitaire', blurb: 'Black cards bring the tide, red cards send it back.', category: 'board', orientation: 'portrait', a: '#1f8fc4', b: '#f6e2b5', minutes: 5, screen: [720, 1360] },
  { id: 'six-sided-town', title: 'Six-Sided Town', blurb: 'Over the edge, down is a new way.', category: 'puzzle', orientation: 'portrait', a: '#5a4a9c', b: '#8fd45f', minutes: 5 },
  { id: 'train-yard', title: 'Toy Train Yard', blurb: 'Every waggon makes the train longer.', category: 'puzzle', orientation: 'portrait', a: '#e5484d', b: '#cfe8c9', minutes: 5, screen: [720, 1360] },
  { id: 'paper-boats', title: 'Paper Boats', blurb: 'Fast water, thirsty paper. Race alone, two on one screen, or two to four online.', category: 'racing', orientation: 'portrait', a: '#2b6f86', b: '#ef5b45', minutes: 5, players: 4, online: true },
  { id: 'hedgehog-basket', title: "Hedgehog's Basket", blurb: 'Two numbers tell what lies under the leaves.', category: 'puzzle', orientation: 'portrait', a: '#5d7d4a', b: '#ffd27a', minutes: 5, screen: [720, 1360] },
  { id: 'mochi-toss', title: 'Mochi Toss', blurb: 'Throw sticky mochi to glue a wobbly road together, then let the little rice ball roll home to its lunch box.', category: 'puzzle', orientation: 'landscape', a: '#f6a25e', b: '#fffaf0', minutes: 5 },
  { id: 'karakuri-clash', title: 'Karakuri Clash', blurb: 'Four jointed puppets fight for the top of the board.', category: 'action', orientation: 'landscape', a: '#a31f22', b: '#ffcf5a', minutes: 5, players: 2, online: true },
  { id: 'tallow-hollow', title: 'Tallow Hollow', blurb: 'One night in a candle makers\' town where the wax walks. Find the keys, follow the voice on the radio and light the great candle. Alone, or online with a friend at your side.', category: 'shooter', orientation: 'landscape', a: '#1c2150', b: '#ffb347', minutes: 25, players: 2, online: true, rating: '15' },
  { id: 'saltwind', title: 'Saltwind Flyers', blurb: 'Fly small aeroplanes between ten islands: twelve jobs for the club, or a free sky.', category: 'adventure', orientation: 'landscape', a: '#24506e', b: '#f0b13c', minutes: 15 },
  { id: 'windbend', title: 'Windbend', blurb: 'Race motorbikes over six roads, from a sunny cape to a snowy pass. Alone, two on one screen, or online with friends.', category: 'racing', orientation: 'landscape', a: '#1f6470', b: '#f2662e', minutes: 6, players: 4, online: true },
  { id: 'rumble-alley', title: 'Rumble Alley', blurb: 'Ten-pin bowling with four animal friends in four alleys. Alone, two to four on one device, or online.', category: 'sports', orientation: 'portrait', a: '#3b2a5c', b: '#f2a03d', minutes: 6, players: 4, online: true },
  { id: 'upstairs-billiards', title: 'Upstairs Billiards', blurb: 'Eight-ball and nine-ball in a quiet room above the street. Play three regulars, a friend beside you, or a friend online; 30 trick shots.', category: 'sports', orientation: 'landscape', a: '#1d4a3a', b: '#c9833f', minutes: 8, players: 2, online: true },
  { id: 'bathhouse-rally', title: 'Bathhouse Rally', blurb: 'Table tennis at an old hot-spring inn. One swipe is one stroke. Play the people of the house, a friend across the phone, or a friend online.', category: 'sports', orientation: 'portrait', a: '#1f4a6b', b: '#e8663c', minutes: 5, players: 2, online: true },
  { id: 'market-kickabout', title: 'Market Kickabout', blurb: 'Three a side in the covered market after closing time. The crates keep the ball in play. Alone, two on one device, or two to four online.', category: 'sports', orientation: 'landscape', a: '#7a2e24', b: '#e0a23c', minutes: 4, players: 4, online: true },
  { id: 'ebb-court', title: 'Ebb Court', blurb: 'Two-a-side volleyball on a sandbank the tide leaves dry. The sea climbs with the score. Alone, two on one screen, or two to four online.', category: 'sports', orientation: 'landscape', a: '#1f8aa0', b: '#f2a65a', minutes: 5, players: 4, online: true },
  { id: 'blotter-rally', title: 'Blotter Rally', blurb: 'Tiny karts race across a writing desk as big as a town. Six tracks, eight drivers. Alone, two on one screen, or two to four online.', category: 'racing', orientation: 'landscape', a: '#2f7f7a', b: '#e8584a', minutes: 5, players: 4, online: true },
  { id: 'ricewarden', title: 'Ricewarden', blurb: 'Open the gates and let the water run downhill: wash the insects off your rice terraces before the harvest. Fifteen hills. Alone, two on one screen, or two online.', category: 'strategy', orientation: 'landscape', a: '#4f7a3a', b: '#c8452e', minutes: 6, players: 2, online: true },
  { id: 'more-or-less', title: 'More or Less a Cat', blurb: 'One draws, the others type what they see: online with a room code, with one device passed around, or alone against drawings the computer makes.', category: 'party', orientation: 'portrait', a: '#8fcbb8', b: '#e0564a', minutes: 8, players: 8, online: true },
  { id: 'swell-supper', title: 'Swell Supper', blurb: 'Cook together on a rocking ferry, where everything you put down may slide away. Fifteen galleys. With a helper, two to four on one device, or online.', category: 'party', orientation: 'landscape', a: '#d9774a', b: '#1f6f73', minutes: 4, players: 4, online: true },
  { id: 'answer-isle', title: 'Answer Isle', blurb: 'Mend a small island ten minutes a day, until somebody answers the evening ferry again. Garden, fish, and get to know eight neighbours.', category: 'simulation', orientation: 'portrait', a: '#4fb0c0', b: '#e2573f', minutes: 10 },
  { id: 'red-pencil', title: 'The Red Pencil', blurb: 'Snowed in at a mountain inn, a proofreader strikes out the one line that cannot be true. Three gentle mysteries about seven guests, a silent bell and a missing page.', category: 'adventure', orientation: 'portrait', a: '#16305e', b: '#c23a30', minutes: 20 },
  { id: 'sumlight', title: 'Sumlight', blurb: 'Climb a dark tower where every lock, bridge and spell is a formula, at the school year you choose, from first grade to the end of high school.', category: 'educational', orientation: 'portrait', a: '#2c1f4a', b: '#f0a63c', minutes: 12 },
  { id: 'lost-tower', title: 'The Lost-Property Tower', blurb: 'Thirty floors of lost things and no luck at all: every fight costs exactly what it says. Read the monsters, spend your keys well, beat the Demon King and bring the princess home.', category: 'rpg', orientation: 'portrait', a: '#2a2140', b: '#e0a94a', minutes: 30 },
  { id: 'unfallen-snow', title: 'The Unfallen Snow', blurb: 'Walk north with a girl who ties promises into cord, and find out why her mother never came home and why the snow has stopped falling.', category: 'rpg', orientation: 'landscape', a: '#3c5068', b: '#b3202a', minutes: 30 },
  { id: 'bramblepost', title: 'Bramblepost', blurb: 'Ten years ago the mail stopped and the brambles grew over it. Walk, climb and glide through five open lands, carry the late letters home and cut the road free.', category: 'arpg', orientation: 'landscape', a: '#2f6aa8', b: '#c8322c', minutes: 45 },
  { id: 'lantern-drums', title: 'Lantern Drums', blurb: 'Strike the festival drum in time with the music and light up a dark lane, lantern by lantern. Eight songs. Alone, or two on one device.', category: 'rhythm', orientation: 'landscape', a: '#16264f', b: '#f0803c', minutes: 3, players: 2 },
  { id: 'bluebreak', title: 'Bluebreak', blurb: 'Eight storms, one small plane: slip through the bullets, stop the great weather machines and bring back the blue sky. Alone, or two on one device.', category: 'shooter', orientation: 'portrait', a: '#2c5f9e', b: '#f08a2c', minutes: 25, players: 2 },
  { id: 'minesweeper', title: 'Minesweeper', blurb: 'The pure classic: open every safe cell by logic, with boards that never need a guess.', category: 'casual', orientation: 'landscape', a: '#2f6f66', b: '#c8a25a', minutes: 5 },
  { id: 'glass-acre', title: 'Glass Acre', blurb: 'Pour earth, sand and water into a glass box, plant it, light it, and see which of 29 animals move in.', category: 'sandbox', orientation: 'landscape', a: '#5f8a4a', b: '#c79a4a', minutes: 15 },
  { id: 'small-weather', title: 'Small Weather', blurb: 'A very small cloud drifts in at your window. Look after it for thirty days, and see which of twelve weathers it becomes.', category: 'raising', orientation: 'portrait', a: '#7fa6c9', b: '#e8b27a', minutes: 20 },
  { id: 'klondike', title: 'Klondike', blurb: 'The classic game of patience: turn one card or three, undo without end, and play deals that can be won.', category: 'casual', orientation: 'landscape', a: '#1f6b3a', b: '#d9a441', minutes: 8 },
  { id: 'spider', title: 'Spider', blurb: 'Classic spider solitaire with one, two or four suits, endless undo and hints that look for a way to win.', category: 'casual', orientation: 'landscape', a: '#1c2f5c', b: '#7a2f63', minutes: 12 },
  { id: 'night-porter', title: 'Seven Keys Till Dawn', blurb: 'Spend one winter night as the porter of an empty mountain hotel: walk the rounds by lamplight, put right what is not as it was, and bring seven lost things home before dawn.', category: 'horror', orientation: 'landscape', a: '#1f3326', b: '#d98a3a', minutes: 30, rating: '12' },
  { id: 'cloud-tailor', title: 'The Tailor Above the Clouds', blurb: 'Dress twelve guests for the places they long to go, choosing cut, cloth, pattern and hem, and keep their pictures in your album.', category: 'dressup', orientation: 'portrait', a: '#4f7fb0', b: '#d9574a', minutes: 15 },
];

export async function seed(db: Db, opts: { demo?: boolean } = {}): Promise<void> {
  const now = new Date().toISOString();
  const user = (id: string, email: string, name: string, role: string) =>
    db.run(`insert or ignore into game_users(id, email, name, role, created_at) values (?, ?, ?, ?, ?)`, id, email, name, role, now);

  await user(STUDIO, 'studio@metaware.local', 'Metaware Studio', 'creator');
  for (const g of LAUNCH) {
    await db.run(`insert or ignore into game_games(id, owner_id, title, blurb, category, orientation, cover_a, cover_b, status, featured, playable, minutes, created_at, updated_at)
      values (?, ?, ?, ?, ?, ?, ?, ?, 'listed', ?, 1, ?, ?, ?)`, g.id, STUDIO, g.title, g.blurb, g.category, g.orientation, g.a, g.b, LAUNCH.indexOf(g) + 1, g.minutes, now, now);
  }

  // What this list says about a studio game also holds for rows that are already there: its texts and colours,
  // players, playing over the network, age rating, designed size. The site has no place to edit the texts of a
  // studio game, so this list is their only source. Status, featured order and play counts are never touched.
  for (const row of LAUNCH) {
    const g = row as (typeof LAUNCH)[number] & { players?: number; online?: boolean; rating?: string; screen?: number[] };
    const facts: Record<string, string | number> = {
      title: g.title, blurb: g.blurb, category: g.category, orientation: g.orientation, cover_a: g.a, cover_b: g.b, minutes: g.minutes,
      players: g.players ?? 1, online: g.online ? 1 : 0, rating: g.rating ?? 'all', screen_w: g.screen?.[0] ?? 0, screen_h: g.screen?.[1] ?? 0,
    };
    for (const [column, value] of Object.entries(facts)) await db.run(`update game_games set ${column} = ? where id = ? and owner_id = ? and ${column} <> ?`, value, g.id, STUDIO, value);
  }

  // A studio game without tags gets the ones this list can vouch for: how many play, and whether over the network.
  // Tags set by hand in the admin pages are never touched.
  for (const row of LAUNCH) {
    const g = row as (typeof LAUNCH)[number] & { players?: number; online?: boolean };
    const players = g.players ?? 1;
    const tags: Tag[] = [...(players === 1 ? ['solo'] as const : []), ...(players >= 2 ? ['duo'] as const : []), ...(players >= 3 ? ['multi'] as const : []), ...(g.online ? ['online'] as const : [])];
    await db.run(`update game_games set tags = ? where id = ? and owner_id = ? and tags = ''`, packTags(tags), g.id, STUDIO);
  }
  // Genres of older databases move to the ones that took their place.
  for (const [old, next] of Object.entries(OLD_CATEGORIES)) await db.run(`update game_games set category = ? where category = ?`, next, old);

  if (!opts.demo) return;
  await user('dev-admin', 'admin@dev.local', 'admin', 'admin');
  await user('dev-nova', 'nova@dev.local', 'nova', 'creator');
  await user('dev-player', 'player@dev.local', 'player', 'player');
  if (!(await db.get(`select 1 as x from game_credit_ledger where user_id = 'dev-nova'`))) {
    await db.run(`insert into game_credit_ledger(user_id, delta_micro, reason, ref, at) values ('dev-nova', ?, 'invite', 'seed', ?)`, INVITE_CREDIT_MICRO, now);
  }
}
