// The sixteen roads: `gap` whistles between two things, `leave` crossings allowed at the gate, and what happens: first digit
// the dog (0 Mantou, 1 Tiaotiao, 2 Old General, 3 Shuangxi, 4 Dafu), second digit the place it wants, 0 to 4 from the left.
export const WALKS: { gap: number; leave: number; events: string }[] = [
  { gap: 2.00, leave: 5, events: '13 20 10 24 44 22 14 43' },
  { gap: 1.95, leave: 5, events: '14 42 00 44 03 40 12 31 01' },
  { gap: 1.90, leave: 5, events: '10 00 20 33 22 42 30 04 24 31' },
  { gap: 1.85, leave: 5, events: '02 20 00 43 01 14 34 11 40 11' },
  { gap: 1.80, leave: 4, events: '43 22 40 04 11 43 31 44 30 24 43' },
  { gap: 1.75, leave: 4, events: '11 02 30 20 11 24 41 34 13 41 11 02' },
  { gap: 1.70, leave: 4, events: '00 44 04 21 41 31 42 04 44 11 04 33 24' },
  { gap: 1.65, leave: 4, events: '12 32 02 43 21 14 23 42 02 24 04 23 04 21' },
  { gap: 1.60, leave: 3, events: '24 30 01 30 20 03 43 31 44 12 22 03 32 03' },
  { gap: 1.55, leave: 3, events: '01 43 01 31 11 44 31 14 40 33 23 43 24 12 34' },
  { gap: 1.50, leave: 3, events: '14 03 23 43 30 22 31 14 44 23 30 11 23 10 24 02' },
  { gap: 1.45, leave: 3, events: '44 22 41 02 24 11 33 04 13 33 03 10 43 24 32 02 31' },
  { gap: 1.40, leave: 2, events: '42 20 44 24 34 24 00 30 43 34 21 31 44 11 00 24 42 10' },
  { gap: 1.35, leave: 2, events: '04 23 11 03 33 40 02 11 20 13 33 43 00 32 23 02 43 33' },
  { gap: 1.30, leave: 2, events: '20 40 20 40 23 14 31 14 00 23 02 24 04 32 41 34 22 43 24' },
  { gap: 1.25, leave: 2, events: '00 31 44 22 14 02 34 02 11 03 22 32 04 10 43 22 44 22 30 00' },
];
