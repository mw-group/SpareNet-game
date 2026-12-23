// Writes the order for each further song: art-tool/sound/briefs/lantern-drums-<song>.json, and lays the program of the first
// song and the strokes of the drum into the composer's folder, so that the same band plays on every evening.
//
//   node games/subgame/lantern-drums/sound/order.mjs [song ...]
//   nice -n 10 node games/subgame/art-tool/sound/compose.mjs lantern-drums-<song> ... --at-once 2
//   node games/subgame/lantern-drums/sound/parts.mjs      takes over every song that is there
import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), tool = join(here, '../../art-tool'), first = JSON.parse(readFileSync(join(tool, 'sound/briefs/lantern-drums.json'), 'utf8'));
const SONGS = {
  goldfish: { seconds: 72, zh: '捞金鱼', pace: '136 to 144 beats a minute, four beats a bar',
    what: 'Children crouch round a basin full of goldfish with thin paper scoops. The fish is there, gone, there again, the paper tears, everybody laughs, once more! Cheeky, light on its feet, quick as a darting fish, full of small surprises and sudden stops. A child must grin at it and want to hop. One big moment in the middle: everybody holds his breath, nearly silence, the scoop goes under - and then the whole basin splashes. It ends with a cheeky last word.',
    drum: 'The drum teases: it chases the tune, answers it like an echo, and strikes into the sudden stops.' },
  riverlight: { seconds: 84, zh: '灯笼漂过河', pace: '80 to 88 beats a minute, THREE beats a bar, swaying like a boat',
    what: 'Late in the evening people set small paper lanterns on the river and watch them drift away together. Wide, quiet, warm; a tune with long breath that catches one in the throat, one thinks of somebody one loves. Not a funeral and not a lullaby: it carries, it swells like the river after the bridge, where the hundred lights come together, and lets go again. The slowest song of the evening, and for many the dearest. It ends as the last light goes round the bend.',
    drum: 'The drum is the oar and the heart: few, deep, well placed strokes; for good players soft running figures like ripples between them.' },
  shower: { seconds: 70, zh: '夏天的阵雨', pace: '148 to 156 beats a minute, four beats a bar',
    what: 'A sudden summer cloudburst over the festival. First drops, a gust, then it pours, and everybody runs laughing and shrieking under the roofs, holding trays over their heads. Dark, driving, thrilling, a little dangerous, and one enjoys it. In the middle one stands under a roof and listens to it drip; thunder far off; then the second, stronger squall. At the end it breaks off as suddenly as it came, and there is one clear drop.',
    drum: 'The drum is rain and thunder: it drives, drums on the roofs, and rolls.' },
  foxparade: { seconds: 76, zh: '狐狸的队伍', pace: '100 to 108 beats a minute, four beats a bar',
    what: 'After dark a procession comes down from the shrine in the wood, and nobody can say whether these are people in fox masks or foxes. They walk in step, stop, turn their heads all at once, walk on. Mysterious, sly, elegant, with a smile behind the mask; one gets goose flesh and cannot stop watching. A strange tune that turns where one does not expect it. It comes from afar, passes close by in its full splendour, and is gone among the trees.',
    drum: 'The drum is the step of the procession: measured, secretive, with small sly side steps and sudden stillness.' },
  stalls: { seconds: 74, zh: '小吃摊', pace: '110 to 118 beats a minute, four beats a bar',
    what: 'The lane of the food stalls at full tilt: sizzling plates, spatulas clattering, steam, three cooks shouting against each other, everybody hungry. Fat, funny, irresistibly in the hips; the cooks work in rhythm and know it. The groove counts more here than the tune, and one cannot sit still. In the middle the cooks show off one after the other, then all together. It ends with a plate slammed on the counter: here you are!',
    drum: 'The drum is the fourth cook: it chops, flips, bangs between the others, off the beat too, but never so that one loses the ground.' },
  ringdance: { seconds: 80, zh: '大家围成圈跳', pace: '94 to 102 beats a minute, four beats a bar with a springing walk',
    what: 'The whole town dances in one great ring round the tower with the drum: grandmothers, children, the policeman, somebody who does not know the steps and is pulled along. Two steps forward, one back, clap. Homely, broad, blissful, as if it had been danced here for two hundred years; one knows the tune after hearing it once. The ring grows with every round, and in the last one everybody is in it.',
    drum: 'The drum leads the dance. It says when to step and when to clap; whoever plays must feel that the whole ring hangs on his sticks.' },
  skyfire: { seconds: 86, zh: '满天烟火', pace: '164 to 172 beats a minute, four beats a bar',
    what: 'The great finale: fireworks over the river and everything that was in this evening once more. One rises, everybody looks up, silence - it opens over the whole sky. Blazing, breathless, heroic, happy; the hardest and greatest song, after which one puts the sticks down with a pounding heart. The tune of the first song comes back in it, faster and in full glory (you find it in band.py). It has one wide, quiet moment in which a single golden shower sinks slowly, and an ending that makes the crowd roar.',
    drum: 'The drum is the hand that lights the fuse. This is the part one practises for a week: fast, proud, with great double strokes, and yet every figure can be felt and learnt.' },
};
const wanted = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(SONGS);
for (const id of wanted) {
  const s = SONGS[id], work = join(tool, 'build/codex-sound/lantern-drums-' + id);
  const note = `This order is for ONE new song of a game whose first song and effects exist already. '${id}' does NOT loop. It begins with a clear sound exactly at the first sample (time 0 is the first beat of the first bar) and ends with its last stroke ringing out to silence, all within the file. One steady tempo (${s.pace}) that never changes by a single sample, no swing that moves the main beats. It must differ clearly from the first song in tune, mood, colour and course, so that nobody takes the one for the other.

THE BAND: band.py in the current folder is the program of the first song. You may import from it or copy what you need, and you should go beyond it: this evening may have other guests in the band. The folder strokes/ holds the sounds with which the player strikes: skin1-3.wav, rim1-3.wav, both.wav. Do not change them and do not deliver any effects, only the song.

The band leaves the place of the big festival drum EMPTY: this is the part the player beats. ${s.drum} The music must sound good without it, but one must feel that it is missing, and with it everything must fall into place. The beat must be plain to hear at every moment, also in the quiet parts, because the player plays to it by ear.

ALSO DELIVER THE PART OF THE PLAYER, written by you as the composer, because only you know the piece: out/${id}.part.json = {"bpm": number, "beatsPerBar": number, "bars": number, "sections": [{"bar": 0, "name": "..."}], "notes": [{"beat": number, "hand": "L" | "R" | "B", "rank": 1 | 2 | 3}], "rolls": [{"beat": number, "beats": number, "rank": 1 | 2 | 3}]}. 'beat' counts quarters from 0 at the first sample; it may only lie on quarters, eighths, sixteenths or eighth triplets. L is the deep skin, R the bright rim, B both together for the great accents. It is a real drum part that converses with the tune: it answers phrases, repeats motifs so that one recognises them, breathes, and leaves rests. The first note comes 2.6 seconds after the start at the earliest. Rank says who plays the note.
- Notes of rank 1 alone: a complete, musical, very easy part, 0.7 to 1 stroke a second on average, on the beat, simple changes of hand, never two notes closer than 0.6 s, no B before the last third.
- Ranks 1 and 2 together: a flowing middling part, 1.6 to 2 strokes a second, never closer than 0.21 s.
- All three ranks: the full part for good players, 2.8 to 3.6 strokes a second on average, never closer than 0.1 s, and never the same hand (B counts for both hands) twice within 0.13 s.
Neither hand may have long stretches without work, and L and R should not simply take turns. Never two notes on the same beat (use B). Two or three rolls (ranks 2 and 3, at least one of each) of one to two bars; no note of ANY rank inside a roll or within half a beat before or after it. In check.py, prove all these rules, prove from the finished WAV that the first sound begins in the first millisecond and that loud onsets of the band lie on the grid of the beat to the end, and also mix the part with the strokes onto the song as out/${id}.demo.wav, so that one can hear how it is when somebody plays perfectly (this file may be louder, but must not clip).`;
  writeFileSync(join(tool, `sound/briefs/lantern-drums-${id}.json`), JSON.stringify({ title: first.title, zh: `点灯太鼓：${s.zh}`, game: first.game, player: first.player, mood: first.mood, music: [{ name: id, seconds: s.seconds, what: s.what, zh: s.zh }], note, effects: [] }, null, 1) + '\n');
  mkdirSync(join(work, 'strokes'), { recursive: true });
  copyFileSync(join(here, 'make.py'), join(work, 'band.py'));
  for (const n of ['skin1', 'skin2', 'skin3', 'rim1', 'rim2', 'rim3', 'both']) copyFileSync(join(tool, 'build/codex-sound/lantern-drums/out', n + '.wav'), join(work, 'strokes', n + '.wav'));
  console.log('order for ' + id);
}
