# (BATCH=200 for the second hundred.) State of the hundred small games: folder, commits, build, picture list. Run from anywhere: python3 games/subgame/art-tool/batch-100.py
import json, os, subprocess, time
BATCH = os.environ.get('BATCH', '100')
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '../../..')
done = {}
for t, no, gid, zh, side in json.load(open(os.path.join(here, f'batch-{BATCH}.json'))):
    folder = os.path.join(root, 'games/subgame', gid); built = os.path.join(root, 'dist', gid, 'index.html')
    if not os.path.isdir(folder): continue
    n = subprocess.run(['git', '-C', root, 'log', '--format=%h %ad', '--date=format:%H:%M', '--', f'games/subgame/{gid}'], capture_output=True, text=True).stdout.split('\n')
    when = time.strftime('%H:%M', time.localtime(os.path.getmtime(built))) if os.path.exists(built) else '-'
    done.setdefault(t, []).append(f'  {no} {gid} {zh} [{side}] commits {len([x for x in n if x])} last {n[0] or "-"} built {when}')
built = 0
for t in sorted(done): print(t); print('\n'.join(done[t])); built += sum(not x.endswith('-') for x in done[t])
print('started', sum(map(len, done.values())), 'built', built, 'of 100')
