// The hills. x runs from -9.5 (left) to 9.5, y from 0 (valley) to 12 (top); water goes from high y to low y.
// check-map.mjs looks whether everything stands far enough apart for a finger.
import type { Bug, Device, Ditch, Group, MapDef, Place, Wave } from "./rules";

const KINDS: Record<string, Place["kind"]> = { S: "spring", A: "fork", P: "pond", F: "field", M: "mouth" };
const pair = (t: string) => t.split(",").map(Number) as [number, number];
/** "S 0.4,11.6,1.2; A 0,8": the first letter of a name says what it is: S spring, A fork, P pond, F field, M mouth; a third number is the strength of a spring or the size of a pond. */
const spots = (text: string): Place[] => text.split(";").map((t) => { const [id, at] = t.trim().split(" "), [x, y, size] = at.split(",").map(Number); return { id, kind: KINDS[id[0]], x, y, size }; });
/** "A>F1 open -2,8" runs from A to F1 by way of -2,8 and has an open board; "shut" a closed one; neither word: no board. */
const ditches = (text: string): Ditch[] => text.split(";").map((t) => { const [way, ...rest] = t.trim().split(" "), [from, to] = way.split(">"), gate = rest[0] === "open" || rest[0] === "shut" ? rest.shift() : undefined; return { from, to, via: rest.map(pair), gate: gate as Ditch["gate"] }; });
const pads = (text: string) => text.split(" ").map(pair);
const BUGS: Record<string, Bug> = { h: "hopper", l: "locust", s: "snail", b: "beetle", m: "moth", o: "mole", S: "bigsnail", L: "biglocust", O: "bigmole" };
/** One wave: "h12/.6" are twelve hoppers, one every 0.6 seconds; "l4/2@8" locusts from the 8th second on; "M1:" before it says where they climb, "rain1.8" how much the springs give. Waves are parted by ";". */
const waves = (text: string): Wave[] => text.split(";").map((w) => {
  const out: Wave = { groups: [] };
  for (const t of w.trim().split(" ")) {
    if (t.startsWith("rain")) { out.sky = +t.slice(4); continue; }
    const [, mouth, bug, n, gap, at] = /^(?:(\w+):)?([a-zA-Z])(\d+)(?:\/([\d.]+))?(?:@(\d+))?$/.exec(t)!;
    out.groups.push({ bug: BUGS[bug], n: +n, gap: +(gap ?? 1), at: +(at ?? 0), mouth } as Group);
  }
  return out;
});
const TOOLS: Device[] = ["wheel", "knocker", "ducks", "lamp", "pump"];

export const MAPS: MapDef[] = [
  // 1. One stream, two fields: water in the middle ditch washes the hoppers away, but then the fields get less.
  {
    seed: 3, money: 60, devices: ["wheel"], steps: [1.6, 3.4, 5.2, 7.2, 9.4],
    places: spots("S 0.4,11.6,1.2; A 0,8.3; F1 -4.6,6.3; F2 4.6,6.1; M 0.3,0.2"),
    ditches: ditches("S>A 0.6,10; A>F1 open -2.4,8; A>F2 open 2.4,7.9; A>M shut 0.2,6.6 -1.6,5 1.4,2.8"),
    pads: pads("-2.6,3.7 2.6,3.5"),
    waves: waves("h4/1.6; h7/1.2; h6 h6/.8@12; h8/.8 l3/2@9"),
  },
  // 2. A pond above the fork: saved water comes down as a flood.
  {
    seed: 8, money: 80, devices: ["wheel", "knocker"], steps: [1.5, 3.2, 5, 6.8, 8.8],
    places: spots("S -3,11.6,1; P -1.2,9.6,14; A 0,7.2; F1 -5.6,6; F2 5.2,5.7; M -0.6,0.2"),
    ditches: ditches("S>P -2.6,10.6; P>A shut; A>F1 open -2.6,7; A>F2 open 2.6,7; A>M open 0.2,5.6 2,4.2 -1.4,2.4"),
    pads: pads("-1.3,4.7 3.6,3.6 1,1.6"),
    waves: waves("h8/.8; h10/.7 l3/2@10; l8/1.2; h20/.45 l5@14; l10/.9 h14/.5@8 b3/2@18"),
  },
  // 3. Two ways up, one stream: the insects take the drier one. First snails.
  {
    seed: 5, money: 110, devices: ["wheel", "knocker", "ducks"], steps: [1.7, 3.3, 5.1, 7, 9],
    places: spots("S 0,11.6,1.4; A1 0,9; F1 -6.6,7.2; F2 6.6,7; A2 -3,6.4; A3 3.2,6.2; F3 0,3.9; M1 -5,0.2; M2 5,0.2"),
    ditches: ditches("S>A1; A1>A2 open -1.8,8; A1>A3 open 1.8,7.9; A2>F1 open -4.4,6.7; A3>F2 open 4.6,6.5; A2>M1 open -3.4,4.4 -5.6,2.8; A3>M2 open 3.6,4.4 5.6,2.8; A2>F3 shut -1.5,5.4"),
    pads: pads("-5.4,4.6 5.4,4.6 -3.6,2 3.6,2"),
    waves: waves("M1:h8/.8; h10/.7; s2/2.5 h8/.6@8; l8/1; M1:s3/2 M2:h10/.6@4; l8/1 s3/2@8 b1/2@18"),
  },
  // 4. Moths come through the air: the lamp needs a little water, always.
  {
    seed: 11, money: 110, devices: ["wheel", "knocker", "lamp"], steps: [1.6, 3.3, 5, 6.9, 8.9],
    places: spots("S 0.5,11.6,1.3; P 0,9.6,14; A1 0,7.1; F1 -5.6,6; F2 5.6,5.9; A2 0.4,4.4; F3 4.8,2.6; M -2.4,0.2"),
    ditches: ditches("S>P; P>A1 shut; A1>F1 open -2.6,6.9; A1>F2 open 2.6,6.8; A1>A2 open; A2>F3 open 2.4,3.8; A2>M open -1.4,3.3 -3.2,1.8"),
    pads: pads("-1.4,5.3 1.9,5.3 -0.4,1.9 -4.6,2.6"),
    waves: waves("h10/.7; m3/2 h6/.8@6; l8/.9 m3/2@8; h18/.4 m4/1.5@6; m8/1.2 l6@4; h16/.4 l8/.8@8 m6@12"),
  },
  // 5. Two springs fill one pond. The old snail comes last.
  {
    seed: 14, money: 130, devices: ["wheel", "knocker", "ducks"], steps: [1.7, 3.6, 5.6, 7.6, 9.6],
    places: spots("S1 -6.4,11.4,0.9; S2 6.4,11.4,0.9; A1 -4.6,8.7; A2 4.6,8.7; P 0,6.8,16; F1 -7.2,6.4; F2 7.2,6.4; A3 0,4.2; F3 -4.8,2.8; F4 4.8,2.8; M 0,0.2"),
    ditches: ditches("S1>A1; S2>A2; A1>F1 open; A1>P open -2.6,7.8; A2>F2 open; A2>P open 2.6,7.8; P>A3 shut; A3>F3 open -2.2,3.7; A3>F4 open 2.2,3.7; A3>M open"),
    pads: pads("-1.5,1.6 1.5,1.6 -1.7,5.4 1.7,5.4"),
    waves: waves("h12/.6; s4/2 h8/.6@8; l12/.8; s6/1.5 l6@8; h24/.35 s4/1.5@10; S1 h10/.8@4 s4/2@14"),
  },
  // 6. One long winding ditch: a flood runs far here, but locusts jump.
  {
    seed: 17, money: 180, devices: ["wheel", "knocker", "ducks", "lamp"], steps: [1.8, 3.6, 5.4, 7.2, 9.4],
    places: spots("S -5,11.6,1.5; P -4.6,9.6,14; A1 -2.6,8; F1 -7,6.6; A2 4.4,7.4; F2 7.6,5.7; A3 -2.6,4.8; F3 -6.6,3.4; M 3.4,0.2"),
    ditches: ditches("S>P; P>A1 shut; A1>F1 open -4.4,7.4; A1>A2 open 1,8.3; A2>F2 open; A2>A3 open 2.8,5.8 0,5.4; A3>F3 open -4.2,4.4; A3>M open -1.4,3.2 2,2.6"),
    pads: pads("0.6,6.8 4.4,5 0.6,4 0.2,1.5 -4.4,2.7"),
    waves: waves("h12/.6; l6/1.4 h6/.6@8; l9/.9 m3/2@6; s3/2 h14/.5@6; l14/.65; l10/.8 m4/1.4@6 s3/2@10"),
  },
  // 7. Two ponds one below the other, against beetles.
  {
    seed: 21, money: 150, devices: ["wheel", "knocker", "ducks", "pump"], steps: [1.6, 3.2, 5, 6.8, 8.7],
    places: spots("S 2,11.6,1.4; P1 1.4,9.7,16; A1 0,7.6; P2 -4.4,6,12; F1 5,6.1; A2 -3.4,3.6; F2 -7.4,3; F3 1.4,3.4; M -1.6,0.2"),
    ditches: ditches("S>P1; P1>A1 shut; A1>P2 open -2.4,7; A1>F1 open 2.4,7.3; P2>A2 shut; A2>F2 open -5,3.4; A2>F3 open -1.6,3.6; A2>M open -3,2"),
    pads: pads("-1.7,5.3 -4.8,1.6 -0.9,1.8 -1.9,8.5"),
    waves: waves("h14/.6; b3/2.5 h8/.6@6; l12/.7; b5/2 s4/1.6@8; h26/.35 b3/2@12; b8/1.4 l10/.7@8"),
  },
  // 8. Water goes from field to field: the lower ones drink what the upper ones let through.
  {
    seed: 25, money: 190, devices: TOOLS, steps: [1.8, 3.8, 5.6, 7.2, 9],
    places: spots("S 0,11.6,1.9; A1 0,9.4; F1 -4.2,8; F2 4.2,8; F3 -6.6,4.8; F4 6.6,4.8; A2 0,5; M1 -4,0.2; M2 4,0.2"),
    ditches: ditches("S>A1; A1>F1 open -2,9; A1>F2 open 2,9; F1>F3 open; F2>F4 open; A1>A2 open; F3>M1 open -6,2.8; F4>M2 open 6,2.8; A2>M1 open -2,3.6 -3.2,1.8; A2>M2 open 2,3.6 3.2,1.8"),
    pads: pads("-1.5,7 1.5,7 -4.4,3.2 4.4,3.2 0,3"),
    waves: waves("h12/.6; l6/1.2 m2/2@6; s3/2 h8/.6@6; b2/2.4 l4/1.2@6; h20/.4 m3/1.6@8; l7/1 b2/2@6 s2/2@10"),
  },
  // 9. Mole crickets dig along the bed and move the boards.
  {
    seed: 28, money: 210, devices: TOOLS, steps: [1.7, 3.7, 5.5, 7.3, 9.1],
    places: spots("S -2,11.6,1.6; P -1.2,9.7,16; A1 0,7.6; A2 -4.6,5.6; A3 4.6,5.6; F1 -7.8,3.2; F2 -1.9,3.2; F3 1.9,3.2; F4 7.8,3.2; M1 -4.8,0.2; M2 4.8,0.2"),
    ditches: ditches("S>P; P>A1 shut; A1>A2 open -2.4,7; A1>A3 open 2.4,7; A2>F1 open -6.4,4.8; A2>F2 open -3,4.8; A2>M1 open; A3>F3 open 3,4.8; A3>F4 open 6.4,4.8; A3>M2 open"),
    pads: pads("-6.1,1.5 6.1,1.5 -3.4,1.4 3.4,1.4 0,5.6"),
    waves: waves("h14/.6; o2/3 h6/.7@6; l8/.9 m2/2@5; o3/2.4 s3/2@6; h22/.4 o2/2@8; o4/2 b3/2@8 l6/.9@12"),
  },
  // 10. Little rain, one very large pond, the old locust.
  {
    seed: 31, money: 200, devices: TOOLS, steps: [1.6, 3.4, 5.4, 7.4, 9],
    places: spots("S 0,11.6,1.6; P 0,9.8,24; A1 0,7.6; F1 -4.8,6.4; F2 4.8,6.4; A2 0,4.6; F3 -5,2.6; F4 5,2.6; M 0,0.2"),
    ditches: ditches("S>P; P>A1 shut; A1>F1 open -2.4,7.4; A1>F2 open 2.4,7.4; A1>A2 open; A2>F3 open -2.4,4; A2>F4 open 2.4,4; A2>M open"),
    pads: pads("-1.5,5.8 1.5,5.8 -1.6,2.6 1.6,2.6"),
    waves: waves("h12/.7; rain0.7 l6/1.2 m2/2@4; b3/2.5 h8/.6@6; rain0.7 s4/2 l4/1@6; h22/.4 m4/1.6@6; L1 l4/1.4@8 b2/2@14"),
  },
  // 11. Two streams that meet in two fields.
  {
    seed: 34, money: 200, devices: TOOLS, steps: [1.7, 3.6, 5.5, 7.4, 9.2],
    places: spots("S1 -5,11.6,1.05; S2 5,11.6,1.05; P1 -5,9.7,12; P2 5,9.7,12; A1 -4.6,7.5; A2 4.6,7.5; F1 -7.8,5.8; F2 7.8,5.8; F3 0,6.5; A3 -3.8,4.4; A4 3.8,4.4; F4 0,2.9; M1 -5,0.2; M2 5,0.2"),
    ditches: ditches("S1>P1; S2>P2; P1>A1 shut; P2>A2 shut; A1>F1 open -6.3,7; A1>F3 open -2.6,7.3; A1>A3 open; A2>F2 open 6.3,7; A2>F3 open 2.6,7.3; A2>A4 open; A3>F4 open -2,4; A4>F4 open 2,4; A3>M1 open; A4>M2 open"),
    pads: pads("-5.8,2.9 5.8,2.9 -2.6,5.7 2.6,5.7 -2.8,1.6 2.8,1.6"),
    waves: waves("M1:h16/.5; M2:l9/.8 m2/2@5; o3/2 h16/.45@6; M1:b4/1.8 M2:s4/1.6; l15/.55 m4/1.5@6; M1:o4/1.8 M2:b4/1.8 h16/.4@10"),
  },
  // 12. A channel along the hill feeds three ways down.
  {
    seed: 37, money: 220, devices: TOOLS, steps: [1.7, 3.7, 5.7, 7.6, 9.4],
    places: spots("S -7.4,11.4,1.9; P -6,9.6,16; A1 -4.4,7.9; A2 0,7.7; A3 4.6,7.5; F1 -7.6,6.2; F2 -2.3,4.7; F3 2.4,4.7; F4 7.8,5.6; M1 -5.2,0.2; M2 0,0.2; M3 5.2,0.2"),
    ditches: ditches("S>P; P>A1 open; A1>F1 open -6,7.3; A1>A2 open -2.2,8.1; A1>M1 shut -4.9,5 -5.6,2.4; A2>F2 open -1.2,6.4; A2>F3 open 1.2,6.4; A2>A3 open 2.3,7.9; A3>F4 open 6.4,6.9; A3>M3 shut 4.9,5 5.6,2.4; F2>M2 shut -0.8,2.6; F3>M2 shut 0.8,2.6"),
    pads: pads("-7,3.8 -3.9,2.6 3.9,2.6 7,3.5 -1.8,1.4 1.8,1.4"),
    waves: waves("M1:h16/.5; M3:l10/.8; M2:s4/1.8 m3/1.6@5; h27/.35; M1:b3/2 M3:o2/2; l11/.75 m3/1.6@6 s3/2@8"),
  },
  // 13. Three ponds in a row: what is let go above can be caught below.
  {
    seed: 41, money: 190, devices: TOOLS, steps: [1.8, 3.6, 5.4, 7.2, 9],
    places: spots("S 4,11.6,1.6; P1 3,9.8,14; P2 -2.4,7.8,14; P3 2.6,5.9,14; A1 -1.4,3.9; F1 7.4,7.6; F2 -7,6.2; F3 7.2,3.8; F4 -5.6,2.7; M 1.4,0.2"),
    ditches: ditches("S>P1; P1>F1 open 5.2,9; P1>P2 shut 0.6,9; P2>F2 open -4.8,7.2; P2>P3 shut 0.2,6.9; P3>F3 open 4.8,5; P3>A1 shut 0.6,4.9; A1>F4 open -3.4,3.6; A1>M open -0.6,2"),
    pads: pads("-0.2,5.7 -2.4,1.7 1.1,2.7 3.4,7.8 -1.9,5.7"),
    waves: waves("h22/.4; b5/1.6 m4/1.6@4; l18/.5; o6/1.5 s6/1.4@6; h36/.25 m8/1@6; b10/1.2 l12/.6@6; o6/1.4 b6/1.4@8 s6/1.3@4"),
  },
  // 14. Cloudburst and drought take turns.
  {
    seed: 44, money: 230, devices: TOOLS, steps: [1.7, 3.6, 5.6, 7.4, 9.2],
    places: spots("S 0,11.6,2.3; A1 0,9.7; P1 -4.4,8.2,14; P2 4.4,8.2,14; A2 -4,5.9; A3 4,5.9; F1 -7.8,5.6; F2 7.8,5.6; F3 0,4.8; A5 -4,3.6; A6 4,3.6; F4 -7.6,2.5; F5 7.6,2.5; M1 -3,0.2; M2 3,0.2"),
    ditches: ditches("S>A1; A1>P1 open -2.2,9.3; A1>P2 open 2.2,9.3; P1>A2 shut; P2>A3 shut; A2>F1 open; A3>F2 open; A2>F3 open -2,5.6; A3>F3 open 2,5.6; A2>A5 open; A3>A6 open; A5>F4 open -5.8,3.2; A6>F5 open 5.8,3.2; A5>M1 open; A6>M2 open"),
    pads: pads("-2.2,3 2.2,3 -5,1.6 5,1.6 -1.6,7.6 1.6,7.6"),
    waves: waves("h18/.5; rain0.6 l9/.9; rain1.8 b5/1.8 m3/2@4; rain0.6 s5/1.6 h12/.5@5; rain1.8 o5/1.7 l9/.7@6; rain0.6 h28/.3 m5/1.4@6; b5/1.6 o4/1.8@5 l10/.6@10"),
  },
  // 15. The old mole cricket and everything that crawls.
  {
    seed: 48, money: 220, devices: TOOLS, steps: [1.7, 3.5, 5.4, 7.3, 9],
    places: spots("S1 -3,11.6,1.1; S2 3,11.6,1.1; P 0,9.9,26; A1 0,7.8; F1 -4.8,7.6; F2 4.8,7.6; A2 -3,5.5; A3 3,5.5; F3 -7,4.5; F4 7,4.5; F5 0,3.6; M1 -4.4,0.2; M2 4.4,0.2"),
    ditches: ditches("S1>P; S2>P; P>A1 shut; A1>F1 open; A1>F2 open; A1>A2 open -1.4,6.4; A1>A3 open 1.4,6.4; A2>F3 open; A3>F4 open; A2>F5 open -1.5,4.9; A3>F5 open 1.5,4.9; A2>M1 open -3.4,3.2; A3>M2 open 3.4,3.2"),
    pads: pads("-5.4,2.4 5.4,2.4 -2.4,1.6 2.4,1.6 0,5.7 -4.8,6.2"),
    waves: waves("h26/.35; l18/.5 m5/1.4@4; b8/1.3 s7/1.3@4; o8/1.2 h24/.3@6; S1 l16/.5@4 m6/1.2@8; h44/.2 b6/1.4@8; O1 o3/2.4@5 l12/.7@8 b5/1.7@16"),
  },
];

/** The way of all the hills in a row, as the map in the game shows them. */
export const ALL = MAPS.length;
