#!/usr/bin/env python3
"""Write games/subgame/play-100.html: the 100 small games with cover, pitch, a link to play and two marks."""
import glob, html, json, os, re, subprocess
BATCH = os.environ.get('BATCH', '100')
here = os.path.dirname(os.path.abspath(__file__)); base = os.path.dirname(here)
state = subprocess.run(['python3', os.path.join(here, 'batch-100.py')], capture_output=True, text=True).stdout
pitch, group, cat = {}, {}, ''
for line in open(os.path.join(base, 'prompts-100', 'README.md')):
    if line.startswith('## '): cat = line[3:].strip()
    m = re.match(r'\| (\d{4}) \| \[(.+?)\]', line)
    if m: pitch[m[1]] = line.split('|')[3].strip(); group[m[1]] = re.sub(r'[（(].*', '', cat).strip()
cards, missing = {}, []
for n, gid, name, way in re.findall(r'^\s+(\d{4}) (\S+) (.+?) \[(\w+)\]', state, re.M):
    cover = next((os.path.relpath(p, base) for p in [os.path.join(base, gid, 'cover.' + e) for e in ('webp', 'jpg', 'png')] if os.path.exists(p)), '')
    if not cover: missing.append(gid)
    hue = int(n) * 47 % 360
    picture = f'<img loading="lazy" src="{cover}" alt="">' if cover else f'<b style="background:hsl({hue} 38% 34%)">{html.escape(name)}</b>'
    cards.setdefault(group.get(n, ''), []).append(f'''<article data-id="{gid}" data-name="{html.escape(name)}"><a href="http://127.0.0.1:37820/play/{gid}/" target="_blank">{picture}</a>
<h3>{html.escape(name)}</h3><small>{n} · {'竖屏' if way == 'portrait' else '横屏'}</small><p>{html.escape(pitch.get(n, ''))}</p>
<div><button data-m="yes">喜欢</button><button data-m="no">不要</button></div></article>''')
body = ''.join(f'<h2>{html.escape(k)} <i>{len(v)}</i></h2><section>{"".join(v)}</section>' for k, v in cards.items())
page = '''<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>100 款小游戏试玩</title><style>
body{margin:0 auto;max-width:1240px;padding:0 20px 60px;font:15px/1.6 "PingFang SC",sans-serif;background:#f6f5f2;color:#222}
header{position:sticky;top:0;z-index:2;background:#f6f5f2;padding:14px 0;border-bottom:1px solid #ddd;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
h1{font-size:20px;margin:0;flex:1}h2{font-size:17px;margin:28px 0 10px}h2 i{color:#888;font-style:normal;font-weight:400}
section{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px}
article{background:#fff;border:1px solid #e2e0da;border-radius:10px;overflow:hidden;display:flex;flex-direction:column}
article img{width:100%;aspect-ratio:4/3;object-fit:cover;display:block;background:#ddd}h3{font-size:16px;margin:10px 12px 0}small{margin:0 12px;color:#777}
p{margin:6px 12px 10px;font-size:13px;flex:1}article div{display:flex;gap:8px;padding:0 12px 12px}
button{flex:1;font:inherit;padding:6px 12px;border:1px solid #bbb;border-radius:7px;background:#fff;cursor:pointer}header button{flex:none}
.yes button[data-m=yes]{background:#1c7c54;color:#fff;border-color:#1c7c54}.no button[data-m=no]{background:#b3402e;color:#fff;border-color:#b3402e}article a{text-decoration:none}article b{display:flex;aspect-ratio:4/3;align-items:center;justify-content:center;text-align:center;color:#fff;font-size:24px;padding:0 16px}.no a{opacity:.35}
</style><header><h1>100 款小游戏试玩</h1><span id="n"></span><button id="copy">复制结果</button></header>''' + body + '''<script>
const K='play-100',marks=JSON.parse(localStorage.getItem(K)||'{}'),all=[...document.querySelectorAll('article')]
const show=()=>{for(const a of all)a.className=marks[a.dataset.id]||'';const c=v=>all.filter(a=>marks[a.dataset.id]===v)
document.getElementById('n').textContent=`喜欢 ${c('yes').length}，不要 ${c('no').length}，没选 ${all.length-c('yes').length-c('no').length}`;return c}
document.addEventListener('click',e=>{const m=e.target.dataset?.m;if(!m)return;const id=e.target.closest('article').dataset.id
if(marks[id]===m)delete marks[id];else marks[id]=m;localStorage.setItem(K,JSON.stringify(marks));show()})
document.getElementById('copy').onclick=async e=>{const c=show(),t=v=>c(v).map(a=>a.dataset.name).join('、')||'无'
const text=`喜欢：${t('yes')}\\n不要：${t('no')}`;const b=document.createElement('textarea');b.value=text;document.body.append(b);b.select();document.execCommand('copy');b.remove();e.target.textContent='已复制，贴给我就行'}
show()</script></html>'''
open(os.path.join(base, f'play-{BATCH}.html'), 'w').write(page if BATCH == '100' else page.replace("K='play-100'", f"K='play-{BATCH}'").replace('100 款小游戏试玩', '第二批 100 款游戏试玩'))
print(sum(map(len, cards.values())), 'games;', 'no cover:', missing or 'none', '; no pitch:', [n for v in cards.values() for n in re.findall(r'<small>(\d+)[^<]*</small><p></p>', ''.join(v))])
