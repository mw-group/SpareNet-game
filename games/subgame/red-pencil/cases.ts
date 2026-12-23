// The cases in the order in which they are read. A new case is one more file and one more name here.
import { bell } from './bell';
import { fuse } from './fuse';
import { page } from './page';
import type { Case } from './types';

export const CASES: Case[] = [bell, fuse, page];
