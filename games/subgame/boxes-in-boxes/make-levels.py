# Reads the table of the 30 shops out of the design (prompts-100/0406-*.md) and writes levels.ts.
import glob, re
here = __file__.rsplit('/', 1)[0]
text = open(glob.glob(here + '/../prompts-100/0406-*.md')[0], encoding='utf8').read()
C = dict(红='r', 蓝='b', 黄='y', 绿='g')
box = lambda t: ''.join(C[a] + b for a, b in re.findall('([红蓝黄绿])([1-5])', t))
rows = []
for r in re.findall(r'^\| (\d+) \| ([345]) \| ([^|]+) \| ([^|]+) \| (\d+) \| \d+% \| (\d+) \| \d+ \|$', text, re.M):
    asks = []
    for a in r[3].split('；'):
        want, _, then = a.strip().partition('（')
        asks.append("{ want: '%s', then: [%s] }" % (box(want), ', '.join("'%s'" % box(x) for x in then.rstrip('）').split())))
    rows.append("  { slots: %s, shelf: [%s], steps: %s, seals: %s, asks: [%s] }," % (r[1], ', '.join("'%s'" % box(x) for x in r[2].split()), r[4], r[5], ', '.join(asks)))
assert len(rows) == 30
open(here + '/levels.ts', 'w', encoding='utf8').write("// Written by make-levels.py from the design; check-levels.mjs proves every line.\nimport type { Level } from './rules';\n\nexport const LEVELS: Level[] = [\n" + '\n'.join(rows) + '\n];\n')
