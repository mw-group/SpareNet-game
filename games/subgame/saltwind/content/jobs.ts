// The twelve jobs of the flying club, kept by the platform and not in the game's files. missions.ts has the rules,
// check-missions.mjs flies them all.
import type { Wind } from '../flight';
import type { MissionDef } from '../missions';
import type { Words } from '../words';

const wind = (from: number, speed: number, rough: number): Wind => ({ from, speed, rough });
const w = (ja: string, en: string, zh: string): Words => ({ ja, en, zh });

const jobs: MissionDef[] = [
  { id: 'first',
    note: w('離陸して、四つの輪をくぐる。着陸はまだいい。', 'Take off and fly through four rings. Landing comes later.', '起飞，穿过四个圆环。先不用降落。'),
    plane: 'clover', weather: { sky: 'noon', wind: wind(90, 1, 0) }, start: { field: 'anchor' }, par: 100,
    steps: [{ kind: 'rise', above: 30, tip: 'takeoff' }, { kind: 'rings', r: 50, at: [[1000, 90, 0], [1650, 130, 180], [2050, 160, 700], [1900, 160, 1350]], tip: 'rings' }] },
  { id: 'light',
    note: w('灯台をまわって、いかり島へもどって着陸。', 'Round the lighthouse and land at home again.', '绕过灯塔，再回锚岛降落。'),
    plane: 'clover', weather: { sky: 'morning', wind: wind(60, 2, 0.1) }, start: { field: 'anchor' }, par: 200,
    steps: [{ kind: 'rise', above: 30, tip: 'takeoff2' }, { kind: 'rings', r: 45, at: [[950, 90, 60], [1430, 95, -260], [1080, 95, -640], [640, 95, -380]], tip: 'round' }, { kind: 'land', field: 'anchor', tip: 'home' }] },
  { id: 'soft',
    note: w('滑走路は目の前。ゆっくり、まっすぐ、やさしく。', 'The runway lies ahead. Slow, straight and gentle.', '跑道就在前面。慢一点、直一点、轻一点。'),
    plane: 'clover', weather: { sky: 'noon', wind: wind(90, 2, 0) }, start: { at: [-2100, 150, 0], heading: 90, speed: 34 }, par: 85,
    steps: [{ kind: 'land', field: 'anchor', tip: 'approach' }] },
  { id: 'mail',
    note: w('郵便袋をのせて、すなはま島へ。', 'Take the mail bag to Long Sands.', '带上邮包，飞到长滩岛。'),
    plane: 'clover', weather: { sky: 'morning', wind: wind(40, 3, 0.15) }, start: { field: 'anchor' }, par: 165,
    steps: [{ kind: 'rise', above: 30, tip: 'mail' }, { kind: 'land', field: 'sands', tip: 'sands' }] },
  { id: 'meadow',
    note: w('牧場に荷物を落とし、高原におりる。', 'Let a parcel fall at the farm, then land on the plateau.', '把包裹投到牧场，再降落在高原上。'),
    plane: 'clover', weather: { sky: 'noon', wind: wind(300, 3, 0.2) }, start: { at: [-1500, 380, 1300], heading: 335, speed: 42 }, par: 185,
    steps: [{ kind: 'drop', x: -2380, z: 3300, r: 70, tip: 'drop' }, { kind: 'land', field: 'meadow', tip: 'plateau' }] },
  { id: 'needles',
    note: w('高い岩のあいだの輪を、はやい機で。', 'Rings between tall rocks, with the quick one.', '开快飞机，穿过高高岩石之间的圆环。'),
    plane: 'pepper', weather: { sky: 'evening', wind: wind(200, 2, 0.1) }, start: { at: [1560, 130, -1500], heading: 195, speed: 58 }, par: 110,
    steps: [{ kind: 'rings', r: 34, at: [[1330, 90, -2650], [1200, 80, -3170], [1220, 80, -3610], [1420, 100, -4150], [1900, 110, -4250], [2060, 95, -3820], [1900, 80, -3500], [1740, 85, -3120], [1640, 110, -2650]], tip: 'needles' }] },
  { id: 'combs',
    note: w('二つの尾根のあいだの、短い草の滑走路へ。', 'A short grass strip between two ridges.', '降落在两道山脊之间的短草地跑道。'),
    plane: 'clover', weather: { sky: 'noon', wind: wind(20, 3, 0.25) }, start: { at: [420, 190, 1700], heading: 20, speed: 40 }, par: 105,
    steps: [{ kind: 'land', field: 'combs', tip: 'valley' }] },
  { id: 'cargo',
    note: w('双発機で、海辺から高い牧場まで。', 'With the freighter from the shore up to the plateau.', '开双发货机，从海边一直飞上高原。'),
    plane: 'walnut', weather: { sky: 'evening', wind: wind(350, 4, 0.2) }, start: { field: 'cinder' }, par: 220,
    steps: [{ kind: 'rise', above: 30, tip: 'cargo' }, { kind: 'land', field: 'meadow', tip: 'high' }] },
  { id: 'quiet',
    note: w('エンジンが止まった。滑空して帰ろう。', 'The engine has stopped. Glide home.', '发动机停了，滑翔回家。'),
    plane: 'clover', weather: { sky: 'noon', wind: wind(120, 3, 0.1) }, start: { at: [-2400, 470, -1300], heading: 60, speed: 42 }, par: 190,
    steps: [{ kind: 'quit' }, { kind: 'land', field: 'anchor', tip: 'quiet' }] },
  { id: 'rain',
    note: w('横からの風の中で着陸する。', 'Land in the rain while the wind blows from the side.', '下着雨，在侧风里降落。'),
    plane: 'clover', weather: { sky: 'rain', wind: wind(10, 7, 0.6) }, start: { at: [-2600, 220, -500], heading: 80, speed: 42 }, par: 100,
    steps: [{ kind: 'land', field: 'anchor', tip: 'cross' }] },
  { id: 'night',
    note: w('滑走路の灯りだけをたよりに。', 'Only the lights of the runway show the way.', '只靠跑道的灯光降落。'),
    plane: 'walnut', weather: { sky: 'night', wind: wind(70, 3, 0.15) }, start: { at: [2300, 300, 2600], heading: 60, speed: 55 }, par: 120,
    steps: [{ kind: 'land', field: 'lantern', tip: 'lights' }] },
  { id: 'storm',
    note: w('けむり山へ薬を届け、嵐の前に帰る。', 'Take medicine to Cinder Peak and be back before the storm.', '把药送到烟山，赶在暴风雨前回来。'),
    plane: 'pepper', weather: { sky: 'dusk', wind: wind(230, 5, 0.3) }, start: { field: 'anchor', end: 1 }, par: 330,
    steps: [{ kind: 'rise', above: 30, tip: 'medicine' }, { kind: 'land', field: 'cinder', tip: 'cinder' }, { kind: 'weather', to: { sky: 'storm', wind: wind(260, 8, 0.8) }, seconds: 12 }, { kind: 'rise', above: 30, tip: 'back' }, { kind: 'land', field: 'anchor', tip: 'before' }] },
];
export default jobs;

const NAMES: Record<string, Words> = {
  first: w('はじめての空', 'First sky', '第一次上天'),
  light: w('灯台ひとまわり', 'Round the light', '绕灯塔一圈'),
  soft: w('やさしく着陸', 'Soft landing', '轻轻落地'),
  mail: w('島への手紙', 'Island mail', '送信到海岛'),
  meadow: w('空からの贈りもの', 'From above', '从天而降'),
  needles: w('針の岩', 'The needles', '针岩'),
  combs: w('くしの谷', 'The combs', '梳子谷'),
  cargo: w('重い荷物', 'Heavy load', '重货'),
  quiet: w('しずかな空', 'Quiet air', '安静的天空'),
  rain: w('雨と横風', 'Crosswind', '雨和侧风'),
  night: w('夜の灯り', 'Night lights', '夜里的灯光'),
  storm: w('嵐がくる前に', 'Before the storm', '赶在暴风雨前'),
};
/** What the list of jobs shows of those that are not open yet. */
export const index = jobs.map((j) => ({ id: j.id, name: NAMES[j.id], plane: j.plane, sky: j.weather.sky, par: j.par }));

/** Two unfinished jobs are open at a time. */
export const ahead = 2;
export const batch = 3;
// More points than the best flight can bring: at once, with the softest landing and the parcel in the middle. No aeroplane
// is there in a third of the time for the star. The platform adds up the best of every job for the ranking.
export const limits = jobs.map((j) => ({ score: 1950 + j.par * 15, seconds: Math.floor(j.par * 0.33), rank: 'sum' }));
