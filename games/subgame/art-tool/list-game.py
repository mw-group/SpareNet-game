"""Puts a finished game on the list of the site: one row in server/seed.ts and the numbers in server/test.ts.

    python3 list-game.py '{"id": "...", "title": "...", "blurb": "...", "category": "...", "orientation": "...", "a": "#..", "b": "#..", "minutes": 5}'

Afterwards: node --test server/test.ts, look at the game, commit. Refuses a game without its cover in git and in the build.
"""
import json
import os
import re
import subprocess
import sys

g = json.loads(sys.argv[1])
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
cover = f"games/subgame/{g['id']}/cover.png"
if not subprocess.run(['git', 'ls-files', cover], capture_output=True, text=True).stdout.strip() or not os.path.exists(f"dist/{g['id']}/cover.png"):
    sys.exit('no cover in git or in the build: ' + g['id'])
p = 'server/seed.ts'
s = open(p).read()
if f"id: '{g['id']}'" in s:
    sys.exit('already listed')
lines = s.split('\n')
last = max(i for i, l in enumerate(lines) if re.match(r"  \{ id: '", l))
text = lambda v: "'" + v.replace("'", "\\'") + "'" if isinstance(v, str) else json.dumps(v)  # noqa: E731
lines.insert(last + 1, '  { ' + ', '.join(f'{k}: {text(v)}' for k, v in g.items()) + ' },')
open(p, 'w').write('\n'.join(lines))
p = 'server/test.ts'
s = open(p).read()
m = re.search(r"g\.id\)\.sort\(\), \[(.*?)\]", s)
ids = sorted(re.findall(r"'([^']+)'", m[1]) + [g['id']])
n = len(ids)
s = s[:m.start(1)] + ', '.join(f"'{i}'" for i in ids) + s[m.end(1):]
s = re.sub(r'body\.games\.length, (\d+)\)', lambda k: f'body.games.length, {int(k[1]) + 1})' if int(k[1]) in (n - 1, n) else k[0], s)
s = s.replace(f'[0, {n - 1}]', f'[0, {n}]')
open(p, 'w').write(s)
print(n, 'games')
