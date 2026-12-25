// The Lost-Property Tower: when the people say what, and what they do for the hero. Their words stand with the letters
// and the endings in content/zones.ts, each language written for itself. The story, for whoever goes on writing it:
// The tower is made of everything that was ever lost and never fetched. Its king, Gloam, is the oldest lost thing of
// all: a doll in a velvet coat that old King Aldous left on a stair when he was a boy and was ashamed to look for.
// Princess Linnet was not stolen. She heard her father call the doll's name in his sleep and went up to find it.
// Gloam shut the door behind her, because whoever is found goes away again. She sends letters folded into birds.
// From the second zone on Gloam sends letters too: hers bear the footprint of a small bird, his the print of a button.
// His advice is friendly and wrong. Whoever finds the five buttons of the coat and remembers the name can end it
// in another way than with the sword alone. The way there: the librarian (floor 16) reads what the big book says about
// the doll, the toymaker (floor 10) knows who sewed it; with all five buttons the old king on floor 1 says the name.
// Whoever helps the hero does it only after the lord of that zone is beaten, so nobody has to come back to win.

import type { Game } from './rules';
import type { Line } from './words';
import { type Page, ZONES } from './zones';

/** The words themselves come with the zone in which they are first needed. */
const say = (key: string): Page[] => ZONES.find((z) => z.talk[key])?.talk[key] ?? [];

/** What somebody says now. What follows from it happens in `after`, once. */
export function talk(who: string, g: Game): { pages: Page[]; after?: () => void } {
  const { s } = g, said = s.told[who] ?? 0, beat = !!s.told.stand;
  const once = (n: number): void => { s.told[who] = n; };
  if (who === 'king') {
    if (!said) return {
      pages: say('king-first'),
      after: () => { once(1); g.gift(); },
    };
    if (s.buttons >= 5) return s.told.name ? { pages: say('king-named') } : {
      pages: say('king-name'),
      after: () => { s.told.name = 1; },
    };
    if (beat && said < 2) return { pages: say('king-coat'), after: () => once(2) };
    return { pages: beat ? say('king-boy') : say('king-wait') };
  }
  if (who === 'cook') {
    if (beat && said < 2) return {
      pages: say('cook-coat'),
      after: () => { once(2); s.hp += 200; s.keys[0]++; },
    };
    if (said === 2) return { pages: say('cook-later') };
    return {
      pages: said ? say('cook-again') : say('cook-first'),
      after: () => once(1),
    };
  }
  if (who === 'hobb') {
    if (s.told.bear && said < 2) return {
      pages: say('hobb-thanks'),
      after: () => { once(2); s.def += 5; },
    };
    if (said === 2) return { pages: s.buttons ? say('hobb-button') : say('hobb-later') };
    return { pages: said ? say('hobb-again') : say('hobb-first'), after: () => once(1) };
  }
  if (who === 'odile') {
    if (s.told.index && said < 2) return {
      pages: say('odile-thanks'),
      after: () => { once(2); s.hp += 600; },
    };
    if (said === 2) return { pages: say('odile-later') };
    return { pages: said ? say('odile-again') : say('odile-first'), after: () => once(1) };
  }
  if (who === 'tock') {
    if (s.told.clock && said < 2) return {
      pages: say('tock-thanks'),
      after: () => { once(2); s.atk += 8; },
    };
    if (said === 2) return { pages: say('tock-later') };
    return { pages: said ? say('tock-again') : say('tock-first'), after: () => once(1) };
  }
  if (who === 'linnet') return {
    pages: s.told.name ? say('linnet-name') : say('linnet-first'),
    after: () => once(1),
  };
  return { pages: [] };
}

/** What the two traders say above their goods. */
export const TRADERS: Record<'moth' | 'lantern', Line[]> = {
  moth: [
    ['Welcome, dear. I nibble a little at everything I sell, but only at the edges. It costs more each time, because each time I grow fonder of it.', 'いらっしゃい。売り物はみんな、はしっこを少しかじってあるよ。買うたびに高くなるのはね、だんだん惜しくなるからさ。', '来啦，乖孩子。我卖的东西都啃过一点点，只啃了边儿。每买一次就贵一点，因为我越来越舍不得嘛。'],
    ['Back again? Good boots, good customer.', 'また来たね。いい靴をはいた、いいお客だ。', '又来啦？靴子好，客人也好。'],
  ],
  lantern: [
    ['Every monster you send home leaves a spark behind. Bring me sparks, and I shall shine on whatever is best in you.', '魔物が帰っていくと、灯がひとつ残る。わしに灯をくれれば、おまえさんのよいところを照らしてやろう。', '每送一个怪物回家，就会留下一点灯火。把灯火给我，我就照亮你身上最好的地方。'],
    ['I stood at a harbour once. Nobody loses a street lamp, I used to think.', '昔は港に立っておった。街灯をなくす者などおるまいと、思っておったがなあ。', '我从前站在码头上。那时还想，谁会把路灯给丢了呢。'],
  ],
};
