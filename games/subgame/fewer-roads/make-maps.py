# Writes maps.ts from the table in prompts-100/maps-0420.md:  python3 make-maps.py
import re, os
here = os.path.dirname(os.path.abspath(__file__))
N = {c: i for i, c in enumerate('甲乙丙丁戊己庚辛壬')}
out = []
for line in open(os.path.join(here, '../prompts-100/maps-0420.md'), encoding='utf8'):
    c = [x.strip() for x in line.strip().strip('|').split('|')]
    if len(c) != 11 or not c[0].isdigit(): continue
    ids, roads = {}, []
    for r in c[2].split():
        a, b, base, slow = re.match(r'(.)(.)([\d.]+)(?:\+([\d.]+))?$', r).groups()
        ids[a + b] = ids[b + a] = len(roads)
        roads.append('[%d, %d, %s, %s]' % (N[a], N[b], base, slow or 0))
    trips = ['[%d, %d, %s]' % (N[a], N[b], n) for a, b, n in re.findall(r'(.)→(.)(\d+)', c[3])]
    names, alone = re.findall(r'[甲乙丙丁戊己庚辛壬]{2}', c[6]), '或' in c[6]
    if c[1] == '1': shut = [[ids[n]] for n in names]
    elif alone: shut = [[ids[names[0]], ids[n]] for n in names[1:]]
    else: shut = [[ids[n] for n in names]]
    out.append('  { signs: %s, now: %s, best: %s, shut: %s,\n    roads: [%s], trips: [%s] },' % (c[1], c[4], c[5], str(shut), ', '.join(roads), ', '.join(trips)))
assert len(out) == 24
open(os.path.join(here, 'maps.ts'), 'w', encoding='utf8').write('''// Written by make-maps.py from prompts-100/maps-0420.md: change the table, not this file.
import type { Town } from './rules';

/** Roads: [house, house, empty minutes, minutes more per car]. Trips: [from, to, cars]. `shut`: every best way to put the signs. */
export const MAPS: Town[] = [
''' + '\n'.join(out) + '\n];\n')
