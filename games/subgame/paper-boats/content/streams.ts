// Paper Boats, the eight streams. Each is a row of pieces of 40 metres; build() in streams.ts puts the things of every piece in place.
// The platform keeps them (docs/内容迁移说明.md); they are not in the game's files.
//
//   first letter    =  straight      <  bends to the left      >  bends to the right     (twice: a sharp bend)
//   what is there   -  nothing       r  stones                 l  lily pads              d  a duck
//                   w  white water   o  a sunny spot           f  a small fall           n  narrow, one stone
// `skill`, 0 to 1, makes the rivals better.
import type { Row } from '../streams';

const streams: Row[] = [
  { row: '=- =o >r =- <w =o >- =r <l =o >> =w =- <r =o =-', skill: 0 },
  { row: '=- <r >l =w =o <<- =r >w =d =o <- >r =w =o =l =-', skill: 0.1 },
  { row: '=- =f >r <l =o =f >>w =r <o =f =l >r =w =o =f =-', skill: 0.2 },
  { row: '=- >d <d =w =n >o =r <<l =w =o =n >r <d =w =o =r =-', skill: 0.3 },
  { row: '=- <w >w =o =r =f <<r >>l =w =o =n =f <d >r =w =o =-', skill: 0.4 },
  { row: '=- >>r <<r =w =o =l =f >n <w =d =o =r >>l =f =w <o =r =-', skill: 0.5 },
  { row: '=- =n <r >r =w =f =o <<d =l >>w =r =o =f =n <w >l =o =r =-', skill: 0.65 },
  { row: '=- <<w >>w =f =r =o =n <d >>r <<l =f =w =o =r =d >w =f =n =o =r =-', skill: 0.85 },
];

export default streams;
// Points are metres in ten seconds: a good player has about 110. Nobody arrives in less than 50 seconds.
export const limits = { score: 200, seconds: 25, rank: 'sum' };
// A stream is raced for a minute or so, and there are only eight: they travel one by one.
export const batch = 1;
