"""Compose the proof sheet from Blender's unlit RGBA passes. Run python3 sheet.py after make.py."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from proof import overlay
from guide import sculpt
from distant import low
W=2000
paper='#e6e0d5'; coal='#22211f'; grey='#77736e'; dust='#b8b1a5'
canvas=Image.new('RGB',(W,11100),coal)
draw=ImageDraw.Draw(canvas)
def font(name,size):
    path='/System/Library/Fonts/Supplemental/'+name+'.ttc'
    return ImageFont.truetype(path,size) if Path(path).exists() else ImageFont.load_default(size)
def title(x,y,words,size=25,col=paper,anchor='lm',serif=False):
    draw.text((x,y),words,fill=col,font=font('Baskerville' if serif else 'GillSans',size),anchor=anchor)
def cap(x,y,text,color=paper,size=20,anchor='mm'):
    title(x,y,' '.join(text.upper()),size,color,anchor)
def inset(name,x,y,w,h,bg,fill=False,scale=1,dx=0,dy=0):
    path=name if '/' in name else 'tmp/'+name+'.png'
    img=Image.open(path).convert('RGBA')
    panel=Image.new('RGB',(w,h),bg)
    fac=(max if fill else min)(w/img.width,h/img.height)*scale
    im=img.resize((round(img.width*fac),round(img.height*fac)),Image.Resampling.LANCZOS)
    panel.paste(im,((w-im.width)//2+dx,(h-im.height)//2+dy),im)
    canvas.paste(panel,(x,y))
def strip(y,names,captions,height,bg,fill=False):
    for i,(name,caption) in enumerate(zip(names,captions)):
        x=W*i//len(names)
        w=W*(i+1)//len(names)-x
        inset(name,x,y,w-1,height,bg[i%len(bg)],fill or name in ('cord','toes'))
        cap(x+w//2,y+height+27,caption,size=18)
    return y+height+55
title(35,49,'The Guide',60,paper,serif=True)
cap(1964,53,'Keeper of the scale lamps    /    unlit',dust,18,'rm')
y=strip(92,['refs/guide-face.jpg','low'],['chosen portrait','lamp   /   1.1 m'],1280,['#514c49','#534e4b'],True)
y=strip(y,['front','quarter','side','shut'],['you   /   front','three quarters','profile','closed'],606,['#77716b','#7b756e'],True)
def header(y,label,line):
    title(34,y+40,label,46,paper,serif=True)
    cap(1964,y+42,line,dust,18,'rm')
    return y+81
# Side by side at the same figure height with room for the flying ends.
inset('refs/guide-figure.jpg',0,y,799,1041,'#514c49',True)
inset('watch',800,y,1200,1041,'#4b4947')
cap(400,y+1068,'Chosen figure',size=18)
cap(1400,y+1068,'Lamp   /   front',size=18)
y+=1096
y=strip(y,['left','back','right','turn'],['right profile','back','left profile','three quarters'],515,['#ada8a1','#b4afa7'])
y=strip(y,['here','gift','ground'],['you','give','stand'],678,['#766e68','#7f7770'])
columns=['front','three quarters','profile','back','above   /   30°']
for key,head,label,H in [
    ('close','Parting and hairline','lamp    /    1.1 m',452),
    ('near','Shoulders and sleeves','lamp    /    1.1 m',456),
    ('wide','Drape at close range','lamp    /    1.1 m    /    wide angle',406),
    ('walk','Silhouette','lamp    /    2.5 m',435)]:
    y=header(y,head,label)
    y=strip(y,[key+str(i) for i in range(5)],columns,H,['#67615c','#6e6863'])
y=header(y,'Distance','constant field of view    /    far mesh at 30 m')
# One perspective lens, with identical framing across all three backgrounds.
for i,bg in enumerate(['#050505','#808080','#f1eee8']):
    x=W*i//3;w=W*(i+1)//3-x
    panel=Image.new('RGB',(w,595),bg)
    group=[('d2',222,'2 m'),('d10',491,'10 m'),('d30',605,'30 m')]
    for name,cx,label in group:
        src=Image.open('tmp/'+name+'.png').convert('RGBA')
        img=src.resize((round(src.width*534/src.height),534),Image.Resampling.LANCZOS)
        panel.paste(img,(cx-img.width//2,0),img)
    canvas.paste(panel,(x,y))
    for name,cx,label in group:cap(x+cx,y+551,label,paper if i<2 else coal,18)
y+=595
y=header(y,'Hands and lantern','lamp    /    give')
y=strip(y,['cradle','hold','reach'],['left hand','lamp','right hand   /   give'],489,['#4c4946','#57534e','#68635d'],True)
y=strip(y,['cord','toes','rest','far','farSide'],['double knot','feet','bind pose','far   /   lamp','far   /   you'],453,['#89847f','#97918b'])
# The thin, tinted wire lies on the source plates. Ear and fringe are hidden.
meshes=sculpt()
counts=[sum(len(m.f) for m in lod) for lod in [meshes,low(meshes)]]
mesh=meshes[0]
mesh.f=[f for f,tag in zip(mesh.f,mesh.tags) if tag=='face']
overlay(mesh)
inset('tmp/wire.png',0,y,1040,572,'#a99a8a')
title(1110,y+94,'Construction',53,paper,serif=True)
cap(1110,y+154,'measuring plates   /   front and profile',dust,16,'lm')
for j,(a,b) in enumerate([('Dialogue model',f'{counts[0]:,} triangles'),('Distance model',f'{counts[1]:,} triangles'),('Pigment atlas','1,024 × 1,024'),('Loose strands','256 × 512'),('Armature','60 bones  /  5 poses')]):
    cy=y+241+56*j
    draw.line((1110,cy-26,1930,cy-26),fill='#514e49',width=1)
    title(1110,cy,a,25,dust)
    title(1930,cy,b,25,paper,'rm')
y+=572
assert y<canvas.height
canvas=canvas.crop((0,0,W,y))
print('Sheet',W,y)
canvas.save('out/sheet.png')
canvas.resize((850,round(y*850/W)),Image.Resampling.LANCZOS).save('tmp/sheet.jpg',quality=92)

