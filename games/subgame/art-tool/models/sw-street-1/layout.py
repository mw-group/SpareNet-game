"""Assemble camera renders and audit manifest. Does not generate or retouch model imagery."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json
names=json.loads(Path('tmp/labels.json').read_text())
a,b,c,d=[Image.open(f'tmp/{key}.png').convert('RGBA').resize((1600,h),Image.Resampling.LANCZOS) for key,h in zip(['street','passage','near','far'],[640,840,1452,1100])]
page=Image.new('RGB',(1600,sum(i.height for i in (a,b,c,d))+14),(228,224,213))
draw=ImageDraw.Draw(page)
base=[0,0]
y=0
for j,p in enumerate([a,b,c,d]):
    if j:
        draw.rectangle((0,y,1600,y+3),fill=(71,65,58));y+=4
    if j>1:base[j-2]=y
    if j==3:draw.rectangle((0,y,1600,page.height),fill=(218,212,201))
    page.paste(p,(0,y),p)
    y+=p.height
for k,l,y,r,f in names:
    x=(l+r)*.5;y+=base[f]
    font=ImageFont.truetype('Menlo.ttc',(15 if f else 18) if r-l>240 else (15 if not f else 12))
    txt='sw-'+k
    extent=draw.textlength(txt,font=font)*.5+14
    if x-extent>l+19:
        for i,j in [(l+19,x-extent),(x+extent,r-19)]:draw.line((i,y,j,y),fill=(156,148,136))
    draw.text((x,y),txt,font=font,anchor='mm',fill=(48,42,38))
page.save('out/sheet.png',compress_level=4)
stats=json.loads(Path('tmp/stats.json').read_text())
rows=['# Morning Scale Street','','All 26 files embed the same 1024 × 1024 JPEG, with a 12 px gutter between trims. Each file has one mesh named `hard` and one opaque material named `set`. The sheet uses the GLBs reimported into Blender. The plain man is 1.80 m tall.','','| Part | Triangles | Shells | Far triangles | Far shells |','|:--|--:|--:|--:|--:|']
for k,*_,f in names:
    if f:continue
    u=stats['sw-'+k];v=stats['sw-'+k+'-far']
    rows.append(f"| sw-{k} | {u['t']} | {u['s']} | {v['t']} | {v['s']} |")
rows+=['','Shells count connected geometry after welding positions across UV and normal seams. The two door shells are the entrance and the iron relief. Wall backs, beam joins and rope ends are intentionally open.','','## Distance limits','','The far steps are the weakest match. The closed 16-triangle form paints over the gaps between the treads, giving about 69% front silhouette overlap. I also measured less than 85% at grazing angles on the eave and looking down the rope openings. The far scale uses plaster-toned paint inside its outline. The far underside uses three open-topped beams.']
Path('out/notes.md').write_text('\n'.join(rows)+'\n')
