// The songs of the evening and how a sheet becomes the lanterns of one player. The sheets themselves (who strikes when)
// are not in the game: the platform keeps them (content/charts.ts, written by sound/parts.mjs) and hands them out.
import type { Chart, Hand } from './judge';

/** One song in one difficulty, as the platform hands it out: beats count from the first sample of the song. */
export interface Sheet { song: string; bpm: number; beatsPerBar: number; seconds: number; notes: [beat: number, hand: Hand | 'B'][]; rolls: [beat: number, beats: number][] }
export interface Song { id: string; name: { ja: string; zh: string; en: string }; mood: { ja: string; zh: string; en: string } }

/** In the order of the evening, the easiest to get into first. content/charts.ts keeps the same order. */
export const SONGS: Song[] = [
  { id: 'firstlight', name: { ja: 'はじめの灯', zh: '第一盏灯', en: 'First Light' }, mood: { ja: '日が落ちて、最初のちょうちん', zh: '天刚黑，巷子里亮起第一盏灯', en: 'Dusk, and the first lantern goes up' } },
  { id: 'ringdance', name: { ja: '輪になって', zh: '大家围成圈', en: 'Round the Tower' }, mood: { ja: 'おばあちゃんも、おまわりさんも、いっしょに', zh: '奶奶和警察也进来了，一起跳', en: 'Grandma, the policeman, everybody dances' } },
  { id: 'riverlight', name: { ja: '川あかり', zh: '河上的灯', en: 'Lights on the River' }, mood: { ja: '小さな灯りが、流れていく', zh: '小小的灯，顺着河水漂远', en: 'Small lights drift away together' } },
  { id: 'foxparade', name: { ja: '狐のおねり', zh: '狐狸的队伍', en: 'The Fox Parade' }, mood: { ja: 'お面をかぶった人？ それとも…', zh: '是戴面具的人，还是真狐狸？', en: 'People in masks? Or foxes?' } },
  { id: 'stalls', name: { ja: '屋台でジュージュー', zh: '小吃摊滋滋响', en: 'Sizzle Street' }, mood: { ja: '鉄板の上で、みんなおなかがすいている', zh: '铁板冒着热气，大家都饿了', en: 'Hot plates, and everybody is hungry' } },
  { id: 'goldfish', name: { ja: '金魚、もう一回！', zh: '金鱼，再来一次！', en: 'One More Goldfish!' }, mood: { ja: 'あみが破れた。でも、もう一回', zh: '纸网破了，再捞一次', en: 'The net tore. Once more!' } },
  { id: 'shower', name: { ja: 'どしゃぶり', zh: '说下就下', en: 'Cloudburst' }, mood: { ja: '走れ、軒の下まで！', zh: '快跑，躲到屋檐下！', en: 'Run for the roofs!' } },
  { id: 'skyfire', name: { ja: '空いっぱいの花', zh: '开满天的花', en: 'Sky in Bloom' }, mood: { ja: '今夜いちばんの、大花火', zh: '今晚最大的一场烟火', en: 'The greatest fireworks of the night' } },
];
export const LEVELS = 3;
/** Where the sheet of song `song` in difficulty `level` lies in content/charts.ts. */
export const sheetAt = (song: number, level: number): number => song * LEVELS + level;

/** The last song that may be played, when the platform says that sheet `reached` is the last one open. */
export const lastOpen = (reached: number): number => Math.max(0, Math.min(SONGS.length - 1, Math.floor(reached / LEVELS)));

export function chartOf(sheet: Sheet): Chart {
  const beat = 60 / sheet.bpm;
  return { notes: sheet.notes.map(([b, hand]) => ({ t: b * beat, hand })), rolls: sheet.rolls.map(([b, len]) => ({ t: b * beat, end: (b + len) * beat, hits: 0 })) };
}
