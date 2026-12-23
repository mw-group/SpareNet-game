// Written by check-deals.mjs: for which of the first 60 deals a way to win is known. One bit each, four deals a letter.

export const DEALS = 60;
const GOOD: Record<number, string> = {
  1: 'PPPPPPPPPPPPPPP',
  2: 'PPOPPOLPPPOOPPP',
  4: 'POHHIKOMPKHGGMH',
};

/** 'yes' when a way to win deal `n` with so many suits is known. */
export function known(n: number, suits: number): 'yes' | 'unknown' {
  return n > 0 && n <= DEALS && ((GOOD[suits].charCodeAt((n - 1) >> 2) - 65) >> ((n - 1) & 3)) & 1 ? 'yes' : 'unknown';
}
