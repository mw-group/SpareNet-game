// The four opponents of the board, from the first to one's own shadow: how well the computer plays. The puppets come in the order
// of the player's choice, so only the skill is written here. The first is also the one for training and for the show on the title.
import type { Skill } from '../ai';

const good: Skill = { late: 15, guard: 0.68, height: 0.9, punish: 0.7, chain: 0.75, antiAir: 0.6, drive: 0.72, think: 20, breaks: 0.45, super: 0.7 };
const best: Skill = { late: 12, guard: 0.82, height: 0.96, punish: 0.9, chain: 0.92, antiAir: 0.8, drive: 0.84, think: 15, breaks: 0.6, super: 0.9 };

const ladder: { skill: Skill }[] = [{ skill: good }, { skill: good }, { skill: best }, { skill: best }];
export default ladder;

/** The quickest win of a tireless computer over somebody who does nothing took 26 seconds: half of that is asked for. One win is worth at most (1000 + 1000 health + 500) times 2.5; the ranking counts one climb, whose points run on. */
const WIN = 6250;
export const limits = ladder.map((_, i) => ({ score: WIN, seconds: 12, rank: WIN * (i + 1) }));
export const batch = 1;
