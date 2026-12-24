// The 24 walls of the street, three to a chapter: width, height, growth a turn, turns given, fewest turns found,
// pots, windows, stones, corner of the kudzu, and one of the fastest ways ('.' lets it grow, a number cuts that
// tip, counted from the left turning one). check.mjs plays every way to its end.
import { readWall, type Wall } from './rules';

export const WALLS: Wall[] = [
  '7 7 1 11 8 A4D3 - - - .0.11...',
  '7 7 1 9 6 A3E2 - - - 0.1...',
  '7 7 1 8 5 C2D3 - - - .0.11',
  '7 8 1 9 6 A2E2 D7F2F5 - - 0.10..',
  '7 8 1 8 5 B2B3 A6C4G3 - - .001.',
  '7 8 1 9 6 D2E5 C6G4G6 - - ....0.',
  '7 8 2 10 7 B7F5G2 A2D4G3 B3C4D2 - .01.1..',
  '7 8 2 11 8 E3F6G3 A3A4F4 A2A6C3 - 001133..',
  '7 8 2 11 8 A7C4D6 C6G6G7 B6B7C5 - 0.011.3.',
  '9 9 2 15 12 B5D4G5I8 C3D6E3G2 A3A5B4C5 - .01112......',
  '9 9 2 12 9 A5F8H6I6 A7D8E7I4 B2E2G4H2 - 0..1.0231',
  '9 9 2 10 7 A8C3F2I6 C2E3F4H3 D3E2F5G8 - .0...02',
  '9 9 2 10 7 E2E4F7H5 A3E7I3 A5H2I2 L ...0123',
  '9 9 2 11 8 B4B5C4H2 A2A7E5 B3C8F8 L 00131124',
  '9 9 2 13 10 A4B6C7I7 H3I5I6 D7E3F5 R .0.02211..',
  '9 10 2 14 11 B6F6G5H3H6 A4A5B9B4H4 D4D8E9I9 L ..01034.5..',
  '9 10 2 14 11 B9C4D3E4I6 B8C3E8I7I8 C2D5F4F5 R ..011014511',
  '9 10 2 13 10 B6B7E2I2I5 B3E9E7G2G7 G3G5H3H7 L 0103121678',
  '11 10 3 15 12 D4D5E6E7H6K9 A3E2G8I2I4 B6F4I3J2K4 L 00.1031234.4',
  '11 10 3 14 10 A9E5I3J9K3K8 B4C6D7E8F4 C5D3D4G9I2 L 0.01225675',
  '11 10 3 12 9 A9C7D9D8F2J8 A4B4C6G6J2 B2E7G3K3K5 R 00213424.',
  '11 11 3 13 10 B7D5F5G9K4K8 C7I4I5J3 B6G4G6I8 R .01.123346',
  '11 11 3 14 10 A6EAE4G9I9JA A8D8E9G2J7 A2B8C8D5E5 L 00123044.4',
  '11 11 3 15 12 A7B5C5F9F2G4 A6B9E7G6 C2C7G7H2 L 0.1.11451111',
].map(readWall);
