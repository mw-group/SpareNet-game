// The big map as a sketch: places, the ways between them, what can be seen from where. Metres; x east, y up, z north.
// Not part of the game. check-plan.mjs proves it, draw-plan.mjs draws it into docs/. The real ground is content/areas.
//
// The world is one balance. The pillar stands at 0,0. The beam lies east and west on it; the high pan hangs in the
// west, the low pan in the east. `stage` 0..3 says how far the beam has come back to level.

export const ARM = 300, PIVOT = 250, CHAIN = 220;
/** How far one end stands above, and the other below, the level beam. */
export const LEAN = [165, 150, 70, 0];
export const highPan = (stage) => PIVOT - CHAIN + LEAN[stage];
export const lowPan = (stage) => PIVOT - CHAIN - LEAN[stage];

/** box: x0, x1, y0, y1, z0, z1. `hangs`: its heights are measured from that pan. */
export const PLACES = {
  gate:    { zh: '验重口', box: [-62, 42, -12, 32, -228, -46], lamps: 2, must: true },
  field:   { zh: '坠物原', box: [-390, -75, -6, 16, -140, 100], lamps: 2 },
  pillar:  { zh: '秤柱中段', box: [-35, 35, 0, 120, -35, 35], lamps: 1, must: true },
  deep:    { zh: '秤柱下段', box: [-35, 35, -205, 0, -35, 35], lamps: 1, must: true },
  top:     { zh: '秤柱上段', box: [-35, 35, 120, 250, -35, 35], lamps: 1, must: true },
  street:  { zh: '早秤街', box: [-54, 50, 44, 104, -50, 54], lamps: 2, must: true },
  foundry: { zh: '冷铸坊', box: [78, 208, -52, 24, 12, 80], lamps: 1, must: true },
  low:     { zh: '低盘', box: [215, 385, 0, 45, -85, 85], hangs: 'low', lamps: 2, must: true },
  chain:   { zh: '吊链', box: [285, 315, 45, 215, -15, 15], hangs: 'low', lamps: 1 },
  high:    { zh: '高盘', box: [-385, -215, 0, 55, -85, 85], hangs: 'high', lamps: 2, must: true },
  mud:     { zh: '泥床', box: [-170, 120, -235, -205, -290, 60], lamps: 1 },
  beam:    { zh: '大梁', box: [-300, 300, 250, 256, -5, 5], lamps: 1, must: true },
};
export const START = 'gate', END = 'beam';

/** What moves the balance, in this order: beating the great one of that place. */
export const GREAT = [
  { at: 'gate', to: 1, zh: '吞砝码的' },
  { at: 'low', to: 2, zh: '替众人背的' },
  { at: 'high', to: 3, zh: '收绳的' },
];

/**
 * A way from a to b. `opens`: 'free' from the start, 'a' or 'b' = only from that end the first time.
 * `one`: only from a to b. `stages`: at which it meets. `down` (a to b) and `up` (b to a): the weight it asks for
 * ('heavy' has to be earned, 'light' never stops anybody: weight can be laid down everywhere).
 */
/** `seam`: the narrow place where one area is let go and the next is fetched. A door, a ladder, a lift or a slide; docs/MAP.md, part six. */
export const WAYS = [
  { key: 'citygate',  zh: '城门：吞砝码的倒下才开', a: 'gate', b: 'pillar', stages: [1, 2, 3], opens: 'free', seam: ['door', '城门后的过道，出口开在尽头的侧墙上'] },
  { key: 'pitdoor',   zh: '弃物坑的矮门，只能从坠物原推开', a: 'field', b: 'gate', opens: 'a', aha: true, seam: ['door', '矮门后的矮道，拐一个弯才到外面'] },
  { key: 'westgate',  zh: '秤柱西门，出去就是荒地', a: 'pillar', b: 'field', opens: 'free', seam: ['door', '穿过柱壁的门洞，中间拐一个弯'] },
  { key: 'stairs',    zh: '绕柱而上的长阶', a: 'pillar', b: 'street', opens: 'free', seam: ['door', '柱顶北墙的门，门后一座门楼，在楼里拐两个弯'] },
  { key: 'stairs2',   zh: '长阶的尽头', a: 'street', b: 'top', opens: 'free', seam: ['ladder', '长阶尽头的天窗，爬一架梯子上去'] },
  { key: 'chute',     zh: '送重槽，一滑到底', a: 'street', b: 'foundry', opens: 'free', one: true, seam: ['slide', '封顶的滑槽，里面是黑的'] },
  { key: 'millift',   zh: '铸坊升降台，回到秤柱中段', a: 'foundry', b: 'pillar', opens: 'a', aha: true, seam: ['lift', '升降台走在井里'] },
  { key: 'cellar',    zh: '铸坊底下的运铅道', a: 'foundry', b: 'deep', opens: 'free', seam: ['door', '运铅道，矮，拐两个弯'] },
  { key: 'gangway',   zh: '秤柱东门对上低盘', a: 'deep', b: 'low', stages: [1], opens: 'free', seam: ['door', '低盘的泊门：进门先是一段拐弯的门廊'] },
  { key: 'quay',      zh: '铸坊的断码头对上低盘', a: 'foundry', b: 'low', stages: [2], opens: 'free', aha: true, seam: ['door', '低盘的泊门，同上'] },
  { key: 'lowroad',   zh: '低盘停在早秤街的门口', a: 'street', b: 'low', stages: [3], opens: 'free', aha: true, seam: ['door', '低盘的泊门，同上'] },
  { key: 'links',     zh: '铁链里的住家，一环一环往上', a: 'low', b: 'chain', opens: 'free', seam: ['ladder', '第一环里的竖梯，穿过一层楼板'] },
  { key: 'cable',     zh: '检修吊索，从铁链滑进早秤街', a: 'chain', b: 'street', stages: [1, 2, 3], opens: 'a', one: true, aha: true, seam: ['slide', '滑进早秤街前先穿过一座吊索房'] },
  { key: 'basket',    zh: '拴城的绳筐，轻的人才升得上去', a: 'field', b: 'high', stages: [2], opens: 'free', down: 'light', seam: ['lift', '绳筐带盖，升到半路四面是雾'] },
  { key: 'catwalk',   zh: '高盘的侧桥，只能从高盘放下', a: 'high', b: 'street', stages: [2], opens: 'a', aha: true, seam: ['door', '高盘这头的桥房，桥放下才开门'] },
  { key: 'highroad',  zh: '高盘落到坠物原上，压着它自己扔下来的东西', a: 'field', b: 'high', stages: [3], opens: 'free', aha: true, seam: ['door', '高盘的泊门：进门先是一段拐弯的门廊'] },
  { key: 'scale',     zh: '称重厅的大秤台：够重才沉下去，放下重量又升回来', a: 'gate', b: 'mud', opens: 'free', down: 'heavy', up: 'light', aha: true, seam: ['lift', '大秤台沉进地板以后，四面是井壁'] },
  { key: 'root',      zh: '柱根的门，只能从泥床推开', a: 'mud', b: 'deep', opens: 'a', aha: true, seam: ['door', '柱根的门，门后的石道拐一个弯'] },
  { key: 'shaft',     zh: '泥床的竖井，爬出来是弃物坑', a: 'mud', b: 'gate', opens: 'free', one: true, aha: true, seam: ['ladder', '竖井本身，爬到一半两头都看不见'] },
  { key: 'beamgate',  zh: '柱顶的梁门，梁平了才走得上去', a: 'top', b: 'beam', stages: [3], opens: 'free', seam: ['door', '梁门里的转轴房'] },
  { key: 'chaintop',  zh: '铁链顶上直接翻上梁头', a: 'chain', b: 'beam', stages: [3], opens: 'free', seam: ['ladder', '最后一环里的竖梯，爬出来就是梁头'] },
];

/** What somebody standing at `from` sees at `to`. With `pan` the height of `to` is measured from that pan (`own`: of `from`). */
export const SIGHTS = [
  { from: [-17, 1.7, -108], to: [-300, -4, 0], pan: 'high', stage: 0, say: '刚爬出弃物坑，走到坑沿拐角：一座城的底，悬在西边天上' },
  { from: [35, 9.7, -205], to: [300, 20, 0], pan: 'low', stage: 0, say: '吊货悬崖：脚下很深的地方有一片灯' },
  { from: [33, 17.7, -146], to: [135, -20, 40], stage: 0, say: '吊货悬崖：对面崖壁上有座坊，断码头伸向空处' },
  { from: [30, 9.7, -205], to: [250, 112, 0], stage: 0, say: '吊货悬崖：大梁从头顶一直斜到东边' },
  { from: [30, 25.7, -100], to: [44, 66, -50], stage: 0, say: '城门前：柱子上绕着一条街，一层层都是窗' },
  { from: [49.4, 63.7, -42], to: [300, 0, 0], pan: 'low', stage: 1, say: '早秤街转角：低盘的全貌，第一次看清它在下沉的那头' },
  { from: [-53.6, 93.7, 16], to: [-150, 4, -60], stage: 1, say: '早秤街西窗：荒地上全是掉下来的家具，没有一座坟' },
  { from: [207.4, -38.3, 36], to: [240, 45, 8], pan: 'low', stage: 1, say: '断码头：低盘就在脚下，差这么一截' },
  { from: [-250, 5, -80], to: [0, 20, -200], pan: 'high', own: true, stage: 2, say: '高盘边上往下看：第一天走过的验重口，全在一眼里' },
];

/** Things that stand in the way of a look. */
export const SOLIDS = [
  [-35, 35, -205, 250, -35, 35],          // the pillar
  [-400, 30, -200, -14, -400, 400],       // the western plain and the ground under the gate; east of it the land breaks off
  [80, 190, -200, -62, 45, 125],          // the rock the foundry clings to
];
