"""Writes listen/all.html's list: every sound of the game that is now a real recording, beside the one it replaced. After swap.py.

    python3 page.py        writes listen/all.json and links listen/game (the game's files) and listen/before (made/.before)"""
import json, os, re, foes, swap
L = os.path.join(swap.HERE, 'listen'); B = swap.book()['families']; V = foes and swap.palette.table(swap.palette.EAR)[0]
KINDS = [('他自己', r'swing|hit|block|parry|riposte|roll|hurt|gear|land$|spent|guard-break|stagger|drink|empty|lock|death|foe-down|opened|on-|notice|grow|found|wake|rest$|weight|heavier|lighter|too-'), ('脚步', r'(step-|lead-step|land-|roll-link)'), ('五类武器和特别的武器', r'great-|axe-|pole-|maul-|plumb-swing|small-hammer|spike|post-|pan-takes|mold|ladle-pours|ladle-fills|umbrella|hooks|quilt|doorbell|tube|shattered|beat$'), ('界面', r'ui-'), ('不断响的：空气、灯火、人家', r'air-|home-[a-f]$|lamp-near|clocks|lead-runs|grind$|two-chain|rope-down|mat-goes|cable|needle|tower|street-behind|lift$'), ('灯和她', r'lamp|guide|flask|way-'), ('结局', r'end-'), ('门、秤、绳子、街上、远处', r'')]
row = lambda n: dict(n=n, old=['before/' + f[4:] for _, f in B[n]['old']] or None, new=['game/' + f[4:] for _, f in B[n]['new']])
o = []; left = [n for n in B]
for k, names in V.items():
    l = [n for n in left if n in names or swap.fam(n) in names]; left = [n for n in left if n not in l]
    if l and k in foes.F: o.append(dict(name=foes.F[k][0], foe=1, rows=[row(n) for n in l]))
    else: left += l
top = []
for name, pat in KINDS: l = [n for n in left if re.match(pat, n)]; left = [n for n in left if n not in l]; l and top.append(dict(name=name, rows=[row(n) for n in l]))
TUNES = {'title': '标题曲', 'lamp': '灯边', 'boss1': '吞砝码的，第一段', 'boss2': '吞砝码的，第二段', 'boss3': '吞砝码的，第三段', 'house1': '一家子，走着', 'house2': '一家子，围着桌子转', 'ruler1': '扶正的，歪着', 'ruler2': '扶正的，站直了', 'bear1': '替众人背的，第一段', 'bear2': '替众人背的，第二段', 'bear3': '替众人背的，第三段', 'bear-end': '替众人背的，放下', 'gather1': '收绳的，第一段', 'gather2': '收绳的，第二段', 'gather-end': '收绳的，都松了', 'whole': '泥床，完整的一遍', 'shade1': '秤上的影子，第一段', 'shade2': '秤上的影子，第二段'}
music = [dict(n=t, old=[f'before/{n}.mp3'], new=[f'game/{n}.mp3']) for n, t in TUNES.items() if n in swap.book().get('music', {})]
if music: top.insert(0, dict(name='音乐', rows=music))
json.dump(top + o, open(os.path.join(L, 'all.json'), 'w'), ensure_ascii=False)
for n, to in ('game', os.path.relpath(swap.SFX, L)), ('before', '../made/.before'):
    p = os.path.join(L, n); os.path.islink(p) or os.symlink(to, p)
print(len(top + o), 'groups,', sum(len(g['rows']) for g in top + o), 'rows')
