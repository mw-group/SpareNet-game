// The score sheet: games to eleven points with two points between, the serve changes every two points.
export class Score {
  points: [number, number] = [0, 0];
  games: [number, number] = [0, 0];
  /** Finished games, for the sheet at the end. */
  sheet: [number, number][] = [];
  /** `best`: 1 or 3 games. `first`: who serves first in the first game. */
  constructor(readonly best: number, readonly first = 0, readonly to = 11) {}
  get server(): number {
    const [a, b] = this.points, all = a + b, turn = a >= this.to - 1 && b >= this.to - 1 ? all : Math.floor(all / 2);
    return (this.first + this.sheet.length + turn) % 2;
  }
  /** The side that wins the match, or -1. */
  get winner(): number { const need = (this.best + 1) / 2; return this.games[0] >= need ? 0 : this.games[1] >= need ? 1 : -1; }
  /** Would the next point of `side` end the game, or even the match? */
  chance(side: number): 'none' | 'game' | 'match' {
    const mine = this.points[side], his = this.points[1 - side];
    if (this.winner >= 0 || mine + 1 < this.to || mine + 1 - his < 2) return 'none';
    return this.games[side] + 1 >= (this.best + 1) / 2 ? 'match' : 'game';
  }
  point(side: number): 'point' | 'game' | 'match' {
    this.points[side]++;
    const mine = this.points[side], his = this.points[1 - side];
    if (mine < this.to || mine - his < 2) return 'point';
    this.sheet.push([...this.points]);
    this.games[side]++;
    if (this.winner >= 0) return 'match';
    this.points = [0, 0];
    return 'game';
  }
}
