// The thirty trick shots: how the balls lie, what has to happen, and the strokes that do it. The platform keeps them
// (docs/内容迁移说明.md); they are not in the game's files. Places are metres from the middle of the table.

import type { Puzzle } from '../puzzles';
import type { Stroke } from '../physics';

const puzzles: Omit<Puzzle, 'way'>[] = [
  // One ball, one pocket
  { name: ['Hello', 'はじめまして', '初次见面'], tell: ['Pot the ball.', '球を入れよう。', '把球打进袋。'], cue: [0.5189, -0.1161], balls: [[1, 0.929, 0.294]], pot: [1], shots: 1 },
  { name: ['A little beside', 'すこし横から', '稍微偏一点'], tell: ['Hit it a little beside the middle.', '真ん中より少し横に当てる。', '要碰在球的侧面一点。'], cue: [-0.42, 0.02], balls: [[2, 0.48, 0.24]], pot: [2], shots: 1 },
  { name: ['The side door', '横の入口', '侧门'], tell: ['Into the pocket in the middle.', '真ん中のポケットへ。', '打进中间的袋。'], cue: [-0.34, -0.34], balls: [[3, 0.06, 0.2]], pot: [3], shots: 1 },
  { name: ['Down the rail', 'レール沿い', '沿着库边'], tell: ['The ball lies at the cushion. Send it along.', 'クッション際の球を沿わせて入れる。', '球贴着库边，让它沿边滚进去。'], cue: [-0.1, 0.2], balls: [[4, 0.62, 0.604]], pot: [4], shots: 1 },
  { name: ['Across the room', '端から端', '从这头到那头'], tell: ['Far away. Take your time.', '遠い一球。ゆっくり狙おう。', '离得很远，慢慢瞄。'], cue: [-1.02, -0.46], balls: [[5, 0.78, 0.3]], pot: [5], shots: 1 },
  { name: ['Thin slice', 'うすく', '薄薄一片'], tell: ['Only just touch it.', 'ほんの少しだけ触れる。', '只轻轻擦到一点。'], cue: [0.86, -0.36], balls: [[6, 0.98, 0.33]], pot: [6], shots: 1 },
  // Where the white ball goes
  { name: ['Stand still', '止める', '停住'], tell: ['Pot it, and the white ball stops in the ring.', '入れて、手球は輪の中で止める。', '进球后白球停在圈里。'], cue: [0.5048, -0.1302], balls: [[1, 0.8724, 0.2374]], pot: [1], shots: 1, zone: [0.83, 0.195, 0.1] },
  { name: ['After you', '追いかける', '跟上去'], tell: ['Hit the white ball high: it follows.', '手球の上を突くと、後を追う。', '打白球上面，它会跟着往前。'], cue: [0.4482, 0.1868], balls: [[2, 0.6957, -0.0607]], pot: [2], shots: 1, zone: [0.929, -0.294, 0.13] },
  { name: ['Come back', '戻っておいで', '回来'], tell: ['Hit it low: it comes back.', '下を突くと戻ってくる。', '打白球下面，它会退回来。'], cue: [0.4835, -0.1515], balls: [[3, 0.7876, 0.1526]], pot: [3], shots: 1, zone: [0.434, -0.201, 0.15] },
  { name: ['Back to the middle', '真ん中へ', '回到中间'], tell: ['Pot it and stop near the middle of the table.', '入れて、台の中央あたりに止める。', '进球后白球停到球台中央。'], cue: [0.34, 0.06], balls: [[4, 0.88, 0.36]], pot: [4], shots: 1, zone: [0, 0, 0.2] },
  { name: ['The long way home', '遠回り', '绕远路回家'], tell: ['The white ball has to go to the other end.', '手球を反対側まで送る。', '白球要跑到另一头。'], cue: [0.5, 0.16], balls: [[5, 0.92, 0.42]], pot: [5], shots: 1, zone: [-0.8, 0, 0.26] },
  { name: ['On tiptoe', 'そっと', '踮起脚尖'], tell: ['Very softly: the white ball hardly moves on.', 'とてもやさしく。手球はほとんど進まない。', '要很轻，白球几乎不往前走。'], cue: [-0.16, 0.24], balls: [[6, -0.03, 0.44]], pot: [6], shots: 1, zone: [0.0, 0.42, 0.13] },
  // One ball sends another
  { name: ['Pass it on', '伝言', '传话'], tell: ['Hit 1 first, so that it pots 2.', '1番に当てて、2番を入れる。', '先碰1号，让它把2号撞进袋。'], cue: [0.4835, -0.1515], balls: [[1, 0.8583, 0.2233], [2, 1.0422, 0.4072]], pot: [2], first: 1, shots: 1 },
  { name: ['Round the corner', '角を曲がって', '拐个弯'], tell: ['1 has to send 2 into the pocket.', '1番で2番を入れる。', '用1号把2号送进袋。'], cue: [-0.1, -0.3], balls: [[1, 0.42, 0.02], [2, 0.8, 0.28]], pot: [2], first: 1, shots: 1 },
  { name: ['Off the shoulder', '肩にあてて', '擦肩而过'], tell: ['The white ball touches 1 and goes on to pot 2.', '手球が1番に触れて、2番を入れる。', '白球先擦过1号，再把2号打进。'], cue: [0.2, -0.2], balls: [[1, 0.72, 0.1], [2, 1.17, 0.545]], pot: [2], first: 1, shots: 1 },
  { name: ['Two at once', '二つ同時', '一箭双雕'], tell: ['Both have to fall in one shot.', '一打で二つとも入れる。', '一杆把两颗都打进。'], cue: [0.4, 0], balls: [[1, 1.185, 0.555], [2, 1.185, -0.555]], pot: [1, 2], shots: 1 },
  { name: ['A train of three', '三両列車', '三节小火车'], tell: ['Hit 1. 3 at the front has to fall.', '1番に当てて、先頭の3番を入れる。', '打1号，让最前面的3号进袋。'], cue: [-0.3775, 0.2575], balls: [[1, -0.7876, -0.1526], [2, -0.8724, -0.2374], [3, -0.9714, -0.3364]], pot: [3], first: 1, shots: 1 },
  { name: ['Parting', '別れ道', '分头走'], tell: ['They lie together. Both have to fall, each its own way.', 'くっついた二つを、それぞれのポケットへ。', '两颗挨着，要各进各的袋。'], cue: [-0.5, 0], balls: [[1, 0.0, 0.0292], [2, 0.0, -0.0292]], pot: [1, 2], shots: 1 },
  // Over the cushion
  { name: ['There and back', '行って帰る', '有去有回'], tell: ['Over the cushion into the pocket behind you.', 'クッションで返して入れる。', '让球碰一次库边再弹回来进袋。'], cue: [0.32, -0.3], balls: [[1, 0.2, 0.12]], pot: [1], bank: true, shots: 1 },
  { name: ['The long bank', '長いバンク', '长翻袋'], tell: ['Over the cushion into a corner.', 'クッションからコーナーへ。', '碰一次库边，再进底袋。'], cue: [-0.6, -0.1], balls: [[2, -0.2, 0.2]], pot: [2], bank: true, shots: 1 },
  { name: ['The way is shut', '通せんぼ', '此路不通'], tell: ['First the cushion, then 3.', '先にクッション、それから3番。', '白球先碰库边，再去碰3号。'], cue: [0.0, 0.1], balls: [[3, 1.18, 0.55], [8, 0.62, 0.34]], pot: [3], kick: 1, shots: 1 },
  { name: ['Behind the wall', '壁の向こう', '墙后面'], tell: ['Four stand in the way. Go over the cushion.', '四つの壁。クッションから回ろう。', '四颗球挡着，从库边绕过去。'], cue: [-0.75, 0], balls: [[4, 0.0, -0.6], [8, -0.33, -0.14], [9, -0.33, -0.2], [10, -0.33, -0.26], [11, -0.33, -0.32]], pot: [4], kick: 1, shots: 1 },
  { name: ['Zigzag', 'ジグザグ', '之字形'], tell: ['Two cushions first, then the ball.', 'クッション二つのあとで球に当てる。', '白球先碰两次库边，再碰球。'], cue: [-0.4, -0.2], balls: [[5, -1.19, 0.555]], pot: [5], kick: 2, shots: 1 },
  { name: ['Letter by detour', '回り道の手紙', '绕道送信'], tell: ['1 goes over the cushion and pots 2.', '1番をクッションから2番へ、そして入れる。', '1号碰库边后，把2号撞进袋。'], cue: [-0.2, -0.05], balls: [[1, 0.24, 0.16], [2, 1.19, -0.56]], pot: [2], first: 1, shots: 1 },
  // Plan ahead
  { name: ['Two steps', '二手先', '想好两步'], tell: ['Two balls, two shots.', '二打で二つ。', '两杆打进两颗。'], cue: [-0.2, -0.1], balls: [[1, 0.6, 0.3], [2, 0.7, -0.3]], pot: [1, 2], shots: 2 },
  { name: ['In order', '順番に', '按顺序来'], tell: ['1, then 2, then 3.', '1番、2番、3番の順に。', '按1、2、3的顺序打进。'], cue: [-0.6, 0.0], balls: [[1, -0.1, 0.34], [2, 0.7, 0.2], [3, 0.4, -0.38]], pot: [1, 2, 3], order: true, shots: 3 },
  { name: ['Economy', '節約', '精打细算'], tell: ['Three balls, but only two shots.', '三つの球を二打で。', '三颗球，只有两杆。'], cue: [0.0, 0.0], balls: [[1, 1.17, 0.54], [2, 1.16, -0.55], [3, 0.1, 0.5]], pot: [1, 2, 3], shots: 2 },
  { name: ['Crowded', '満員', '挤满了'], tell: ['The coloured ones only. Leave 8 on the table.', '8番は残して、ほかを全部。', '只打彩球，八号球留在台上。'], cue: [-0.7, 0.2], balls: [[1, 0.5, 0.1], [2, 0.72, -0.22], [3, 0.3, -0.34], [8, 0.62, 0.0]], pot: [1, 2, 3], shots: 3 },
  { name: ['Four corners', '四つの角', '四个角'], tell: ['Four balls, three shots.', '四つを三打で。', '四颗球，三杆。'], cue: [0, -0.2], balls: [[1, 1.18, 0.55], [2, 1.18, -0.55], [3, -1.0, 0.44], [4, -0.92, -0.4]], pot: [1, 2, 3, 4], shots: 3 },
  { name: ['Last orders', 'ラストオーダー', '打烊之前'], tell: ['1 to 5 in order, in five shots.', '1番から5番まで順番に、五打で。', '五杆，从1号按顺序打到5号。'], cue: [-0.9, 0.1], balls: [[1, -0.35, -0.3], [2, 0.45, 0.36], [3, 0.9, -0.1], [4, 0.1, -0.42], [5, -0.7, 0.36]], pot: [1, 2, 3, 4, 5], order: true, shots: 5 },
];

/** Strokes that do it, found with the real balls; `open` is how far the aim may stray, in degrees. */
// Written by check-puzzles.mjs --find, from here to the end of the list.
export const ways: { open: number; way: Stroke[] }[] = [
  {"open":1.32,"way":[{"aim":453851,"power":637,"side":0,"high":0}]},
  {"open":0.52,"way":[{"aim":127112,"power":793,"side":0,"high":85}]},
  {"open":0.8,"way":[{"aim":500945,"power":629,"side":55,"high":0}]},
  {"open":1.12,"way":[{"aim":320531,"power":277,"side":-55,"high":0}]},
  {"open":0.4,"way":[{"aim":226864,"power":889,"side":0,"high":85}]},
  {"open":0.96,"way":[{"aim":827048,"power":217,"side":-55,"high":0}]},
  {"open":1.36,"way":[{"aim":456468,"power":329,"side":0,"high":-85}]},
  {"open":1.24,"way":[{"aim":3145793,"power":247,"side":0,"high":0}]},
  {"open":1.12,"way":[{"aim":452045,"power":364,"side":0,"high":-85}]},
  {"open":0.16,"way":[{"aim":287741,"power":670,"side":0,"high":85}]},
  {"open":0.56,"way":[{"aim":321815,"power":446,"side":0,"high":-85}]},
  {"open":2.36,"way":[{"aim":516376,"power":144,"side":0,"high":-45}]},
  {"open":0.92,"way":[{"aim":452969,"power":610,"side":0,"high":0}]},
  {"open":0.24,"way":[{"aim":313970,"power":889,"side":0,"high":0}]},
  {"open":0.68,"way":[{"aim":280266,"power":330,"side":0,"high":-85}]},
  {"open":0.68,"way":[{"aim":3235891,"power":565,"side":0,"high":0}]},
  {"open":1.76,"way":[{"aim":2242812,"power":319,"side":0,"high":85}]},
  {"open":0.8,"way":[{"aim":3540705,"power":860,"side":55,"high":0}]},
  {"open":0.64,"way":[{"aim":1079202,"power":891,"side":55,"high":0}]},
  {"open":0.6,"way":[{"aim":405032,"power":818,"side":-55,"high":0}]},
  {"open":1.36,"way":[{"aim":3000580,"power":212,"side":0,"high":85}]},
  {"open":1.4,"way":[{"aim":588319,"power":442,"side":0,"high":-85}]},
  {"open":1.48,"way":[{"aim":2448467,"power":540,"side":0,"high":-85}]},
  {"open":1.24,"way":[{"aim":233827,"power":487,"side":55,"high":0}]},
  {"open":0.52,"way":[{"aim":266268,"power":561,"side":0,"high":-45},{"aim":2964880,"power":253,"side":55,"high":0}]},
  {"open":0.64,"way":[{"aim":307564,"power":185,"side":0,"high":0},{"aim":3449514,"power":549,"side":0,"high":45},{"aim":1434150,"power":492,"side":55,"high":0}]},
  {"open":1.24,"way":[{"aim":734475,"power":574,"side":0,"high":-85},{"aim":83184,"power":246,"side":0,"high":0}]},
  {"open":0.44,"way":[{"aim":3445318,"power":640,"side":0,"high":45},{"aim":3490495,"power":443,"side":0,"high":-45},{"aim":718286,"power":320,"side":0,"high":0}]},
  {"open":0.6,"way":[{"aim":1475874,"power":461,"side":0,"high":-85},{"aim":59318,"power":302,"side":0,"high":85},{"aim":1416310,"power":577,"side":0,"high":45}]},
  {"open":0.64,"way":[{"aim":3249061,"power":459,"side":0,"high":-45},{"aim":268410,"power":261,"side":0,"high":85},{"aim":2752515,"power":478,"side":55,"high":0},{"aim":2761659,"power":450,"side":-55,"high":0},{"aim":1360851,"power":181,"side":0,"high":85}]},
];

export default puzzles.map((p, i): Puzzle => ({ ...p, way: ways[i].way }));

/** Three more than those done are open, in whatever order they are done. */
export const open = 'line';
export const ahead = 3;

/** The score is the stars. A second for every stroke is less than the balls need to come to rest. */
export const limits = puzzles.map((p) => ({ score: 3, seconds: p.shots }));
