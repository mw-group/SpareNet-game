from check import *
from PIL import ImageDraw,ImageFilter,ImageFont
from gallery import *
results={n:audit(n) for n in names}
s=2
ink='#172f41';paper='#fff8e7';mint='#47daca';ochre='#ffb71e';teal='#048e86'
# Printed catalogue ground. Only the contact shadows below the silhouettes are presentation elements.
w,h=WIDTH*s,HEIGHT*s
bg=Image.new('RGB',(w,h))
pen=ImageDraw.Draw(bg)
def rect(a,b,c,d,fill):pen.rectangle((s*a,s*b,s*c,s*d),fill)
def rule(y):
    rect(0,y,470,y+5,ochre);rect(470,y,511,y+5,'#ff6145');rect(511,y,1600,y+5,teal)
for top,bot,ca,cb in [(0,698,'fffdf4','ede9de'),(698,1352,'243f4b','142435'),(1352,1972,'f6f1e6','c9dce0'),(1972,2500,'243f4b','142435')]:
    a=np.array(list(bytes.fromhex(ca)));b=np.array(list(bytes.fromhex(cb)))
    for y in range(top*s,bot*s):
        f=((y-top*s)/((bot-top)*s))**1.4
        pen.line([(0,y),(w,y)],tuple(map(int,a+(b-a)*f)))
    if top:rule(top)
def title(x,y,txt,pt,spacing,fill,thick=0,italic=False,center=False):
    font=ImageFont.load_default(pt*s)
    dx=sum(font.getlength(c)+spacing*s for c in txt)
    pic=Image.new('RGBA',(round(dx+pt*s),round(pt*s*1.6)))
    p=ImageDraw.Draw(pic);start=.26*pt*s
    for c in txt:
        p.text((start,pt*s*.19),c,font=font,fill=fill,stroke_width=int(thick*s),stroke_fill=fill)
        start+=font.getlength(c)+spacing*s
    if italic:pic=pic.transform(pic.size,Image.Transform.AFFINE,(1,.232,-pt*s*.22,0,1,0),Image.Resampling.BICUBIC)
    pic=pic.crop(pic.getbbox());px=int(x*s-pic.width*.5) if center else int(x*s)
    bg.paste(pic,(px,round(y*s-pic.height*.5)),pic)
def disk(x,y,r,c):pen.ellipse(((x-r)*s,(y-r)*s,(x+r)*s,(y+r)*s),c)
for j in range(3):
    y=55+9*j;x=38+8*j
    rect(x,y,93,y+5,teal);disk(x,y+2.5,2.5,teal)
disk(97,67,35,ink);disk(97,67,28,ochre)
pen.polygon([(s*x,s*y) for x,y in [(100,46),(113,46),(102,63),(114,63),(88,91),(95,71),(83,71)]],ink)
title(145,67,'BLOTTER',56,3,ink,3,True)
rect(462,66,735,67,'#b5b2a5')
title(780,67,'DESK CIRCUIT',19,2.3,teal,.5)
title(1031,67,'16 PROPS    /    1024 x 1024 RGB    /    UNLIT',18,2.2,ink)
raw=Image.open('tmp/sheet.png').convert('RGBA')
sh=Image.new('L',bg.size);d=ImageDraw.Draw(sh)
for n,pair in views.items():
    for (x,y,mw,mh),_ in pair:
        bb=raw.crop((int((x-mw*.5-1)*s),int((y-mh*.5-1)*s),int((x+mw*.5+1)*s),int((y+mh*.5+1)*s))).getbbox()
        if not bb:raise ValueError(n)
        r=(bb[2]-bb[0])*.41
        z=int((y-mh*.5-1)*s)+bb[3]+6
        bases=[(x*s,z,r)]
        if n in ('arch','gate','axle'):
            bases=[]
            for sign in (-1,1):
                piece=raw.crop((round((x-mw/2 if sign<0 else x)*s),round((y-mh/2-1)*s),round((x if sign<0 else x+mw/2)*s),round((y+mh/2+1)*s)))
                base=piece.getbbox()[3]
                bot=piece.crop((0,base-18,round(piece.width),base)).getbbox()
                u=(bot[0]+bot[2])/2+(x-mw/2 if sign<0 else x)*s
                bases.append((u,(y-mh/2-1)*s+base,r*.414 if n=='arch' else r*.324 if n=='gate' else r*.517))
        for u,v,radius in bases:
            for scale,a in [(1,28),(.76,54),(.47,86)]:
                d.ellipse((u-radius*scale,v-12*scale,u+radius*scale,v+12*scale),a)
bg.paste('#120c21',(0,0,w,h),sh.filter(ImageFilter.GaussianBlur(9)))
bg.paste(raw,(0,0),raw)
for n,(x,y) in labels.items():
    dark=698<y<1352 or y>1972
    title(x,y-1,n.upper(),20,3,paper if dark else ink,.5,center=True)
    title(x,y+23,str(results[n][0])+' TRI',12,1.8,mint if dark else '#11746e',center=True)
rect(42,2469,1558,2470,'#395463')
bg.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS).save('out/sheet.png')
hashcode=hashlib.sha256(Path('tmp/atlas.jpg').read_bytes()).hexdigest()
def vec(v):return '('+', '.join(f'{t:.3f}' for t in v)+')'
lines=['# Blotter desk circuit','',f'{sum(t[0] for t in results.values()):,} triangles across 16 files. Each embeds the same 1024 × 1024 RGB JPEG at quality 98 with 4:4:4 chroma. The atlas uses 10 px gutters and reuses UVs for repeated surfaces.','',f'JPEG SHA-256 `{hashcode}`','','## Export comparison','',
'Checked the GLB buffers after export. The table gives glTF XYZ bounds in metres, rounded to 0.001 m. Δ is the largest change in any minimum or maximum, computed before rounding. For each row, node and mesh names, material assignments and transforms match the corresponding reference. The origin is (0, 0, 0) with identity transforms throughout. Shell counts weld positions across UV seams. All welded surfaces passed closed-edge and winding checks. Each model passed the triangle budget, intersection and 4 cm spacing tests. The spacing test uses a normal dot product above 0.90 and checks overlap projected along the mean normal.','',
'| File | Triangles / cap | Shells | Mesh and material | Minimum XYZ | Maximum XYZ | Max Δ (m) | Origin |',
'|---|---:|---:|---|---|---|---:|---|']
for n,(tri,count,boxes,diff,labs) in results.items():
    objs='<br>'.join(f'`{o}` · `{c[0]}`' for o,c in labs)
    lo='<br>'.join(vec(p[0]) for p in boxes)
    hi='<br>'.join(vec(p[1]) for p in boxes)
    lines.append(f'| {n}.glb | {tri} / {limits[n]} | {count} | {objs} | {lo} | {hi} | {diff:.6f} | match |')
lines+=['','The arch uses six bound books and a pencil. The gate has two pencil assemblies, one ruler and eight folded pennants. Each arrow has a paper sign and a pushpin. The parcel has a wrapped box and a continuous bow with both loops joined through the knot. The lens keeps its glass in the separate glowing mesh. The three pans use identical geometry. The marked sides of the arrow signs face glTF −Z as in the references. Viewed from that side, arrow-l points right on the sheet and arrow-r points left.','',
'## Art review','',
'At grazing angles the crane’s wing folds and the windup key’s loops still look angular. The tiny gold marks on the books disappear well before 80 m. The checkerboard and chevrons remain legible in the distance proof.','',
'## Rebuild','',
'From the project directory run `node blender.mjs make.py`. Blender builds and triangulates the surfaces and renders the sheet with emission. The script uses the installed Python 3 with NumPy and Pillow to paint and pack the JPEG, run the comparisons and label the sheet. Run `node blender.mjs make.py ref` for the old assets and `node blender.mjs make.py proof` for the multi-angle inspection.']
Path('out/notes.md').write_text('\n'.join(lines)+'\n')
