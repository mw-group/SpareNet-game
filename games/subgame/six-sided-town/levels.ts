// The twenty-four towns. Drawn by make-levels.mjs, proved by check-levels.mjs. See rules.ts for the letters.
import type { Level } from './rules';

/** `answer` is one of the shortest ways to do it, each figure one of the six directions in NORMALS. */
export const LEVELS: (Level & { answer: string })[] = [
  { size: [3, 3, 3], map: '@...a...A ......... ......... ......... ......... .........', answer: '23432' },
  { size: [3, 3, 3], map: '.t....... .A....... ......... ...@..... .at...... .........', answer: '45140301101' },
  { size: [3, 3, 3], map: '.@....... ......... .t....... .a..t.... t........ ...At....', answer: '33554523251121045' },
  { size: [3, 1, 3], map: '....A.... .t. .tt ... ... ......@a.', answer: '33301112544145340' },
  { size: [3, 3, 3], map: '......... ...@..... .....t... .tAa..... ......... .tA..tat.', answer: '52123353442200204143455' },
  { size: [2, 3, 2], map: 'A.t. ...... ...tb. B.t..a ...... ..@.', answer: '33002114040323211454035153' },
  { size: [2, 2, 2], map: '.... a... o.@. ..wA w.w. t...', answer: '515235434112520103' },
  { size: [3, 2, 3], map: 'w.....w.. .w.... t..A.. .t.... .@.aw. ..o..w.w.', answer: '534322520302104341145351412521402' },
  { size: [2, 3, 2], map: '.w.@ ...... wawAoo w...t. ...... .w.t', answer: '21015452230030115525414332215104022032' },
  { size: [3, 3, 3], map: '...i..... t.t...@.. ........i .....i... ...i....A a........', answer: '4544000221233344' },
  { size: [3, 3, 3], map: 'i........ ...i.ta.. ..t....iA .....b..i B..i....@ ......t..', answer: '322211551445400022121525144' },
  { size: [4, 1, 4], map: 'aA.i.t..@.....i. t.t. .t.. ...i i... ....i......ii...', answer: '44452222103332544143301' },
  { size: [2, 2, 2], map: '..aA ..pt g.g. ...t ..o@ t...', answer: '10145100225153432520' },
  { size: [3, 2, 3], map: '.a..@t... ...... t..t.A .gg..t .....o .g.p.t...', answer: '434101455340353512121444543332252' },
  { size: [2, 3, 2], map: '..p. Bg.t.. @.t..A ...tbg ..t... .ta.', answer: '5422303454003041034551510020230434101500212' },
  { size: [2, 4, 2], map: 'i.@o wt....t. wt....w. ...i.t.. .Aiw.... i..a', answer: '32344014555524332512015254400301510033555254' },
  { size: [3, 3, 3], map: 't..@..ai. .A..t...a t......i. .i.t....i .....t.i. At....t.i', answer: '120123303402144450033554115125334341015' },
  { size: [3, 2, 3], map: 'tt..Ag..g w..... .a@.w. ..t... w.p..w .t.g..ot.', answer: '110145223303525442112201033234445522321151020140' },
  { size: [4, 1, 4], map: 'B.....wa..t...w. .... wtb. @ot. ..t. ........A.......', answer: '023452222301254341330222352153411434111' },
  { size: [2, 5, 2], map: 'gt.. i...b.t... .tt.ta.i.. .i....g..B ..A...@... ...p', answer: '0120215233045555453022000103355253551214435304300403' },
  { size: [3, 3, 3], map: '.t......b t........ a.t..t.t. C..@.t.tB ..A.....t ....t...c', answer: '2511200033114441540351531522120144403551533' },
  { size: [3, 2, 3], map: '.w.t..bi. Aw.at. ....t. i.o.t. ...w.. i..w..Bi@', answer: '203455214341110220332304355211201033234043551223213001125' },
  { size: [2, 4, 2], map: '..Bw tg..w..p bg..tt.. .@...... ...a.t.o .ttA', answer: '4510003014103352544110255235320110020140335545302502151000' },
  { size: [3, 3, 3], map: '.tt.ow.g. ...t..w.. .bt...... .p.A..Bwi g.t..ti.. at..@..i.', answer: '122035154332345432511440002312123304355402044111520033354525211433' },
];

/** Most steps for three and for two stars. */
export const marks = (level: number): [number, number] => { const n = LEVELS[level].answer.length; return [n + Math.max(2, Math.round(n * 0.15)), n + Math.max(5, Math.round(n * 0.6))]; };
export function starsFor(level: number, steps: number): number { const [three, two] = marks(level); return steps <= three ? 3 : steps <= two ? 2 : 1; }
