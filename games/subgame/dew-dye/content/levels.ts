// Dew & Dye, the 30 levels. Written by make-levels.mjs; check-levels.mjs proves each one solvable.
// The platform keeps them (docs/内容迁移说明.md); they are not in the game's files.

import type { Level } from '../rules';

const levels: Level[] = [
  { rows: ['ybrybyrby', 'rrybbyrr', 'ryylrlyyr'], queue: 'yrbrybrryybbbyb', shots: 9, stars: [3,5] },
  { rows: ['yybyyybyy', 'brrbbrrb', '..rlrlr', '...bb'], queue: 'yrbyrbbbyryryby', shots: 9, stars: [3,5] },
  { rows: ['brrryrrrb', 'lbryyrby', 'ylb...bly', 'br....rb'], queue: 'yyrbrbbyybrrbyrb', shots: 10, stars: [3,5] },
  { rows: ['yyryryryy', 'rrbrrbrr', 'bryylyyrb', 'bbyrrybb', 'yyrblbryy'], queue: 'yrbbyrbyybrrbrry', shots: 10, stars: [3,5] },
  { rows: ['rbbrrrbbr', 'blyyyylb', 'y.l.b.l.y', 'y.r..r.y', 'y.b...b.y'], queue: 'ybrrbyyrbrbyybby', shots: 10, stars: [3,5] },
  { rows: ['rooorooor', 'yyyllyyy', '.bbolobb', '..yrry', '....y'], queue: 'brbyyrrrybybyryb', shots: 10, stars: [3,5] },
  { rows: ['ggryryrgg', 'gygyygyg', 'rrrl.lrrr', 'gl....lg', 'r.......r'], queue: 'yyrbbrybrbyrrryby', shots: 11, stars: [3,5] },
  { rows: ['pybbrbbyp', 'pyyppyyp', 'rybp.pbyr', 'lpy..ypl', 'pylb.blyp', 'pbp..pbp'], queue: 'bybrryybyrrbbryby', shots: 11, stars: [3,5] },
  { rows: ['yrooroory', 'yllbblly', 'yrrrbrrry', 'bg....gb', 'yyr...ryy', 'gg....gg'], queue: 'bbyyrrbrrybybybrry', shots: 12, stars: [3,5] },
  { rows: ['bygryrgyb', '.lollol', '.gg...gg', 'gbg..gbg', '.byylyyb', '..ybby'], queue: 'rryybbybbrryrryybb', shots: 12, stars: [3,5] },
  { rows: ['wrrrwrrrw', 'yybyybyy', 'blrylyrlb', 'rrrwwrrr', 'yyybrbyyy'], queue: 'yyrbrbybbrryyyrrb', shots: 11, stars: [3,5] },
  { rows: ['yooyyyooy', 'lbrwwrbl', '..rwrwr', '.oryyro', '.wol.low', 'ro....or'], queue: 'ybybrrybrbryyyrbbr', shots: 12, stars: [3,5] },
  { rows: ['rpbbpbbpr', 'rbgllgbr', 'lwgglggwl', 'w.p..p.w', 'w.p...p.w', 'b.p..p.b'], queue: 'bryybrrybbyrbrbyyry', shots: 13, stars: [3,5] },
  { rows: ['gggwbwggg', 'loboobol', '.bbowobb', '.ogllgo', '..ywgwy', '...oo', '....l'], queue: 'rybbrybbyyrryybrbr', shots: 12, stars: [3,5] },
  { rows: ['ywyywyywy', 'owlpplwo', 'o.r.o.r.o', 'l.r..r.l', 'o.o...o.o', 'o.l..l.o', 'g.b...b.g'], queue: 'ybbyrrybrbrybyyrrbbr', shots: 14, stars: [3,5] },
  { rows: ['bbrryrrbb', 'rrlsslrr', 'yybbybbyy', 'brrssrrb', 'yryylyyry'], queue: 'rbrybyyrbrybbyyrbry', shots: 13, stars: [3,5] },
  { rows: ['robrrrbor', 'losoosol', 'sobb.bbob', 'orb..bro', 'rrsy.ysrr', 'lyy..yyl'], queue: 'ybbrryybyrrbyyrrbbb', shots: 13, stars: [3,5] },
  { rows: ['brrpbprrb', 'lgbppbgl', 'lsrrlrrsl', 'pp....pp', 'bps...spb', 'sg....gs'], queue: 'brrbyybyrrybbryrbyy', shots: 13, stars: [3,5] },
  { rows: ['oppypyppo', 'ylpyyply', '..bslsb', '.yybbyy', '.rsl.lsr', 'srp..prs', 'rob...bor'], queue: 'rybbrybyrrybbbyyrrby', shots: 14, stars: [3,5] },
  { rows: ['yoooyoooy', '.yoggoy', '.lr...rl', 'ryo..oyr', '.ysl.lsy', '.lgssgl', '..sppps'], queue: 'byrbrybbyryrybrbryy', shots: 13, stars: [3,5] },
  { rows: ['yyywywyyy', 'bbwyywbb', 'yyyblbyyy', 'blyssylb', 'ysbgwgbsy', 'ybyrryby', 'yglyrylgy'], queue: 'yyrrbbrrybbyyyrbrbrybb', shots: 16, stars: [3,5] },
  { rows: ['oooywyooo', 'lsywwysl', 'or..l..ro', 'oy.bb.yo', 'ws..s..sw', 'boolloob', 'pooplpoop'], queue: 'ybyrbrryybrbybbyrr', shots: 12, stars: [3,4] },
  { rows: ['gbbwwwbbg', 'rsrllrsr', 'rrgrsrgrr', '.grggrg', '..solos', '..wyyw', '...yly', '...ll'], queue: 'yyrbrbbyyrbrbyrrby', shots: 12, stars: [3,4] },
  { rows: ['byybwbyyb', 'sylyylys', 'w.s.l.s.w', 'l.g..g.l', 'r.g...g.r', 'y.g..g.y', 'l.g...g.l', 's.w..w.s'], queue: 'byyrbrybybrrbrryybyb', shots: 14, stars: [3,4] },
  { rows: ['rrroworrr', 'slpoopls', 'ppwylywpp', 'gsyllysg', 'yyp...pyy', 'lp....pl', 'sp.....ps', 'w......w'], queue: 'rybyrbbybryrbbyyrrbyb', shots: 15, stars: [3,4] },
  { rows: ['bbyrbrybb', 'spwllwps', 'pssblbssp', 'l.y..y.l', 'w.g...g.w', 'l.g..g.l', 's.o...o.o', 'p.o..o.p'], queue: 'yryrbbybrbrybyrrybrr', shots: 14, stars: [3,4] },
  { rows: ['wobbwbbow', 'byolloyb', 'ybobsboby', 'ros..sor', 'wblr.rlbw', 'ppr..rpp', 'ssll.llss', 'rby..ybr'], queue: 'bbyyrrbrbyryybbyrrby', shots: 14, stars: [3,4] },
  { rows: ['booygyoob', 'lwsggswl', '.rwb.bwr', 'sgb..bgs', '.sb...bs', '.obllbo', '.polblop', '..lssl'], queue: 'ybyrbrbyyrbrrryybbbry', shots: 15, stars: [3,4] },
  { rows: ['gbrbobrbg', 'lporropl', 'ppolslopp', 'go.ww.og', 'ps..w..sp', 'sp.oo.ps', 'pg..r..gp', 'rllbbllr', 'bsrwswrsb'], queue: 'ryybrbbbyyrrbrryybyyrbbr', shots: 18, stars: [3,4] },
  { rows: ['wbbrwrbbw', 'solwwlos', 'bsypypysb', 'byrllryb', 'yrylrlyry', 'rrpyyprr', 'prglllgrp', 'pybssbyp', 'yspprppsy'], queue: 'byybrrbybryrbyrbyrbyby', shots: 16, stars: [3,4] },
];
export default levels;

// The most points a level can give: every drop falls in a big heap, every ladybug wakes, no shot is used up.
const most = levels.map((l) => {
  const all = l.rows.join('').replace(/\./g, ''), bugs = all.split('l').length - 1;
  return (all.length - bugs) * 30 + bugs * 130 + l.shots * 100;
});
const sum = most.reduce((a, b) => a + b, 0);
// About half the time the shortest way takes; it leaves 6 or 7 shots over. The ranking adds up the best of every level.
export const limits = levels.map((l, i) => ({ score: most[i], seconds: Math.floor(2 + 0.35 * (l.shots - 7)), rank: sum }));
