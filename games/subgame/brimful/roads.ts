// Twenty-five roads over the roofs, written in short words that world.ts lays out from left to right:
// 8 flat; u2 / d2 up, down; g6 gap; e stream (e8:3 every 8 s, shifted by 3); s shelter; t3 tub that needs three cells of water; a fight;
// n8 flat without rain; h8 hot steam; b curtain; q neon wall; z8 lightning; k8:3 a gap with a platform that sinks from three cells on;
// l4:3 a ledge four cells back, three up; c a hanging wall with a ledge on top (kick off it); W1 / W-1 / W0 wind; H the clock's hammer;
// i… the lost thing and how to get it: itouch:dx:dy:least:most, ibreak:n, ipress:n, icurtain.

export interface Level { zone: number; road: string; foes: [number, number][]; rain: boolean; boss?: number }
const L = (zone: number, rain: boolean, road: string, ...foes: [number, number][]): Level => ({ zone: zone, rain: rain, road: road, foes: foes }), B = (zone: number, rain: boolean, road: string, boss: number): Level => ({ zone: zone, rain: rain, road: road, foes: [], boss: boss });
export const LEVELS: Level[] = [
  // 1 the tailors' roofs
  L(0, false, '6 g6 itouch:1:0:0:0 5 e t3 5 g6 4 e a14 s 3 u1 a15 e u2 4 d3 g3 s e a15 3', [0, 4], [1, 4]),
  L(0, true, '5 u1 5 u2 4 ibreak:3 d1 a15 g6 3 s u2 5 g3 a15 u1 4 u2 3 g7 s a16 3', [0, 5], [1, 4]),
  L(0, false, '5 e 4 u2 6 l3:2.7 itouch:-3:2.7:0:0 g6 3 a15 2 e s d2 6 u2 a15 g3 2 e 4 d2 s a15 3', [0, 5], [1, 5]),
  L(0, false, '6 e t3 4 u1 a16 s g3 4 d2 u1 a16 2 u2 4 e ibreak:6 g6 2 s a16 3', [0, 6], [1, 5]),
  B(0, false, '6 s 2', 0),
  // 2 the washing yard
  L(1, false, '4 e 3 g3 5 u1 a15 g6 l4:-2 itouch:-4:-2:0:0 4 s 3 e a15 u2 4 g3 3 u2 3 d2 s e a15 3', [1, 2], [2, 2], [3, 2]),
  L(1, false, '4 e5:0 d2 4 ipress:4 e10:5 a16 u2 3 s d2 e10:0 5 g3 a16 4 e10:5 u2 5 g6 s 2 e a16 3', [1, 3], [2, 2], [3, 2]),
  L(1, false, '4 e u2 3 u2 a15 c 4 e s u2 3 u2 a15 d3 4 e u2 3 g6 s u1 a15 3', [1, 3], [2, 3], [3, 2]),
  L(1, false, '3 e b 5 a15 s 4 b u1 5 icurtain g3 4 a15 2 b 4 u2 s 3 a15 b 3', [1, 3], [2, 3], [3, 3]),
  B(1, false, '6 e s 2', 1),
  // 3 the clock tower
  L(2, false, '4 e8:0 5 k9:3 4 a16 e8:4 s u2 k8:3 itouch:-4:-2:3 3 e8:2 a16 u1 5 t5 3 e8:0 s a16 3', [4, 3], [3, 2], [5, 2]),
  L(2, true, '4 d2 5 u1 a16 ipress:6 s k9:3 3 g3 a16 e u2 4 t5 d1 g6 s 2 e a16 3', [4, 3], [3, 3], [5, 2]),
  L(2, false, '4 e6:0 4 e6:2 4 e6:4 a16 g7 l4:2 itouch:-4:2:0:0 3 s e6:0 u2 4 a16 e6:3 4 k9:3 3 s e a16 3', [4, 3], [3, 3], [5, 3]),
  L(2, false, '5 e6:0 H 4 u2 a16 e6:2 s 4 t5 g3 3 u2 e6:0 H a16 c d2 5 g6 3 e s a16 3', [4, 4], [3, 3], [5, 3]),
  B(2, false, '6 s 2', 2),
  // 4 boiler street
  L(3, false, '4 e h8 3 a16 s e h10 itouch:-2:0:3 4 u2 a16 g6 3 e t5 h6 s e a16 3', [6, 3], [5, 3], [7, 2]),
  L(3, false, '4 e h10 u2 3 a16 g3 l2:3 itouch:-2:3:0:0 4 s h8 u1 5 e a16 d2 h6 g6 4 s 2 e a16 3', [6, 3], [5, 3], [7, 3]),
  L(3, false, '5 e a17 d2 5 u2 e s ibreak:5 h8 e a17 g6 e t5 3 s a17 3', [6, 4], [5, 3], [7, 3]),
  L(3, false, '4 e q 4 u2 e a17 q 3 s g2 e 4 q itouch:-1:0:0 a17 h8 u1 4 e q s 2 a17 3', [6, 4], [5, 4], [7, 3]),
  B(3, false, '6 e s 2', 3),
  // 5 the ladder into the clouds
  L(4, true, '4 W1 4 g11 3 W0 s a17 s 3 W-1 14 itouch:-1:0:3 W0 5 u2 a17 s W1 3 g10 5 W0 e s a17 3', [8, 3], [9, 2], [10, 2], [11, 2]),
  L(4, true, '4 z10 2 s a17 s u1 z12 itouch:-6:0:0:6 3 g6 4 a17 s z10 d2 4 g3 e s a17 3', [8, 3], [9, 3], [10, 2], [11, 2]),
  L(4, false, '4 e g7 e10:0 t4 2 s e a17 s g8 l5:-1 itouch:-5:-1:0:0 4 e t5 a17 u2 3 g7 s 2 e a17 3', [8, 3], [9, 3], [10, 3], [11, 2]),
  L(4, false, '4 e u2 4 s u2 a17 s e u2 3 g6 4 e a17 u2 3 z8 u2 e itouch:1:0:0:0 4 g6 s 2 e a17 3', [8, 3], [9, 3], [10, 3], [11, 3]),
  B(4, true, '6 s 2', 4)
];
