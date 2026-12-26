"""Letter the unlit Workbench frames and write the measured export report."""
import sys,os,json
from functools import lru_cache
from plates import *
from score import np,rz,rx
S=2
W=1600
ink='#202220';paper='#e6e3db';dim='#afaca4';ochre='#e1ad73'; white='#f5f2eb'
book=Image.new('RGB',(S*W,S*4600),paper)
draw=ImageDraw.Draw(book)
serif='Baskerville.ttc';sans='HelveticaNeue.ttc';mono='Menlo.ttc'
@lru_cache(None)
def font(f,z):
    try:return ImageFont.truetype(f,z*S)
    except OSError:return ImageFont.load_default(size=z*S)
def text(x,y,s,sz=14,col=ink,face=sans,anchor='lm',tracking=0):
    f=font(face,sz)
    if tracking==0:
        draw.text((x*S,y*S),s,font=f,fill=col,anchor=anchor)
        return
    w=sum(f.getlength(c) for c in s)+(len(s)-1)*S*tracking
    x=x*S-w*{'lm':0,'mm':.5,'rm':1}[anchor]
    for c in s:
        draw.text((x,y*S),c,font=f,fill=col,anchor='lm')
        x+=f.getlength(c)+S*tracking
def band(x,y,w,h,col):
    draw.rectangle([int(x*S),int(y*S),int((x+w)*S)-1,int((y+h)*S)-1],fill=col)
def printtile(n,x,y,w,h,window=None,solid=False,fill=False):
    im=tile(n)
    if window:im=im.crop(window)
    k=(max if fill else min)(w/im.width,h/im.height)
    ww,hh=int(round(k*im.width*S)),int(round(k*im.height*S))
    im=im.resize((ww,hh),Image.Resampling.LANCZOS)
    if fill:
        a,b=(ww-round(w*S))//2,(hh-round(h*S))//2
        im=im.crop((a,b,a+round(w*S),b+round(h*S)))
    loc=(round((x+w/2)*S-im.width*.5),round((y+h/2)*S-im.height*.5))
    rgb=im.convert('RGB') if not solid else Image.new('RGB',im.size,'#050606')
    book.paste(rgb,loc,im.getchannel('A'))
def hero(x,y):
    # Hero outline at the game's mark. Same crop, camera and focal length as dist2.
    half=[(0,180),(6,179),(8,176),(8,170),(6,162),(5,158),(17,154),(24,148),
          (28,134),(27,128),(31,118),(32,108),(35,99),(34,94),(32,90),(30,91),
          (29,99),(27,98),(24,111),(19,128),(17,133),(15,123),(15,114),
          (17,104),(18,95),(18,83),(16,72),(15,59),(14,52),(15,43),(15,32),(13,20),
          (13,8),(17,3),(17,0),(8,0),(7,5),(7,15),(5,31),(5,47),(4,57),(2,78),(0,84)]
    lens=rz(9)@rx(-46)
    c=np.array([0,0,.13])@lens
    def project(u,v):
        p=np.array([u*.01,-2.5,v*.01])@lens
        q=106*6*(p/(6+p[1])-c/(6+c[1]))
        return (round((x+q[0])*S),round((y-q[2])*S))
    path=[project(u,v) for u,v in half+[(-u,v) for u,v in half[::-1]]]
    draw.line(path,fill='#545650',width=3,joint='curve')
def header():
    band(0,0,1600,86,ink)
    text(27,44,'The Underfloor',54,white,serif)
    text(1571,36,'MOTION STUDY     /     08 ACTIONS',17,ochre,sans,'rm',2)
    text(1571,62,'30 FPS    ·    34 BONES    ·    UNLIT',13,white,mono,'rm')
    band(0,86,1600,493,'#ceccc5')
    for n,x,w,caption in [('front',15,305,'FRONT'),('side',323,99,'SIDE'),('back',422,305,'BACK'),('angle',723,237,'THREE QUARTERS')]:
        printtile(n,x,94,w,445)
        text(x+w/2,557,caption,13,ink,sans,'mm',2)
    band(970,86,345,493,'#6e716e')
    printtile('portrait',970,86,345,247,fill=True)
    band(970,333,345,246,'#929490')
    printtile('peer',970,334,345,245,fill=True)
    band(1315,86,285,493,'#dedbd2')
    text(1457,114,'OVER THE SHOULDER',13,ink,sans,'mm',1.5)
    printtile('dist2',1353,130,237,178)
    hero(1471.5,219)
    text(1577,431,'6.0 m',19,ink,mono,'rm')
    text(1577,458,'camera',14,ink,sans,'rm')
    text(1577,540,'1.8 m hero',13,ink,mono,'rm')
    text(1577,559,'2.5 m in front',13,ink,mono,'rm')
    band(0,579,1600,278,'#93958f')
    printtile('full',6,579,449,278,(0,83,436,352))
    band(455,579,696,278,'#bcbdb7')
    printtile('long',455,579,696,278,(43,11,615,289))
    band(1151,579,449,278,'#7e827d')
    printtile('packet',1151,579,449,278,(0,35,452,321),fill=True)
    band(0,857,1600,39,ink)
    text(23,876,'CLUTCH',15,white,sans,'lm',2)
    text(1576,876,'WARNING    0.60–0.70 s        /        HIT    0.75–0.90 s',15,ochre,mono,'rm')
    for i,cap in enumerate(['Rest','Lift','Warning','Reach','Grip','Search']):
        x=i*266+2
        band(x,896,266,282,'#e8ccaa' if i==2 else paper)
        printtile('tell'+str(i),x,898,266,116,(0,0,266,140),solid=True)
        printtile('dist'+str(i),x+12,1005,242,144,(0,12,266,186),solid=True)
        text(x+133,1159,cap.upper()+'   '+['0.00','0.30','0.60','0.77','0.85','1.17'][i],13,ink,mono,'mm')
    return 1178
cues=[
    'Four tips in the worn seam',
    'Lift   /   snap   /   search   /   last board down at 2.65 s',
    'Two pulls at 0.25 and 0.60 s',
    'Hands withdrawn',
    'Flat by 0.55 s',
    'Thrust at 0.60 s   /   release at 1.05 s',
    'Back through the floor',
    'Fingertips caught at 2.60 s']
def contact():
    y=header()
    for j,(name,end) in enumerate(lengths.items()):
        flat=name in ['open','killed','rise']
        band(0,y,W,49,ink)
        text(23,y+25,'%02d'%(j+1),16,ochre,mono)
        text(68,y+23,name,32,white,serif)
        text(425,y+25,cues[j],17,'#c8c8c0',sans)
        text(1575,y+25,'%.2f s'%(end/30),19,white,mono,'rm')
        y+=49
        # Every strip shares its time samples, including both ends.
        for r,view in enumerate(['front','side','game']):
            top,bot=([(4,163),(35,137),(0,310)] if flat else
                     [(40,160),(42,159),(0,176)] if name=='notice' else
                     [(23,149),(23,149),(0,176)])[r]
            h=round((bot-top)*.605)+4
            bg=['#bfbbb2','#b0ada6','#8b8d86'][r];bg2=['#b9b6ae','#aaa8a1','#858781'][r]
            for i in range(12):
                x=int(round(i*1600/12));w=int(round((i+1)*1600/12))-x
                band(x,y,w,h,bg if i%2==0 else bg2)
                printtile(name+'_'+view+str(i),x,y,w,h,(0,top,212,bot))
            y+=h
    band(0,y,1600,53,ink)
    text(23,y+27,'FRONT    /    SIDE    /    OVER THE SHOULDER',14,white,sans,'lm',1.7)
    text(1577,y+27,'12 EVEN SAMPLES PER VIEW',14,ochre,mono,'rm',1)
    book.crop((0,0,3200,(y+53)*S)).resize((1600,y+53),Image.Resampling.LANCZOS).save('out/sheet.png')

def notes():
    stat=json.load(open('tmp/report.json'))
    assert stat['hits']==0 and stat['warning']<1e-6
    assert Image.open('tmp/original.jpg').size==(1024,1024)
    r,l=stat['strikeR'],stat['strikeL']
    table=[]
    for name,d in lengths.items():
        k,s,lo,hi,h,bend=stat[name]
        table.append(f'| {name} | {d/30:.2f} | {k} | {s} | {lo:.1f}–{hi:.1f}° | {bend:.1f}° |')
    crossings=', '.join('%.3f'%x for x in sorted(stat['tips']))
    with open('out/notes.md','w') as file:
        file.write(f"""# The Underfloor · motion set

The four closed shells comprise one body (2,124 triangles) and three planks (68), for **2,192 triangles**. One embedded 1024 × 1024 JPEG supplies the unlit colour. The source mesh buffers, JPEG, skin, inverse binds, node hierarchy and rest transforms are unchanged. Only the eight new clips are included.

## Playback checks

I read back the GLB and skinned both meshes at 120 Hz, at 240 Hz for the narrow seam in `notice`, and at all strip times. All 34 bones have linear translation and rotation keys at 30 fps with additional fractional keys. The root stays fixed.

| Clip | Seconds | Keys per track | Samples | Elbow flexion | Peak wrist bend |
| --- | --- | --- | --- | --- | --- |
{os.linesep.join(table)}

- **Clearance.** Across {stat['total']:,} samples, {stat['hits']} nonadjacent triangle crossings in the body, through the boards or between boards. The elbows use a continuous pole direction and never straighten through lock. The knees fold back. Maximum skinning error against the controls was {stat['error']*1000:.4f} mm.
- **Floor.** The trap opening and hidden cavity allow deliberate submersion. Outside the opening, the deepest dip was {abs(min(stat[n][4] for n in ('open','killed','rise')))*1000:.2f} mm. From 0.55 s in `open` it was {abs(stat['minopen'])*1000:.2f} mm. No STEP or game travel. Settled foot drift either side of the recoil in `killed` was {stat['slip']*1000:.3f} mm. Entry and exit are slides.
- **Joins.** The starting channels match `listens` exactly. Maximum position mismatch over the 12 pose joins was {stat['join']*1000:.3f} mm. The two closed clips, `notice` and `clutch`, meet at {stat['seamspeed']*1000:.3f} mm/s. The four tips pass below zero at {crossings} s before returning to the listening pose.
- **Clutch.** All three high edges reach 0.150 m at 0.30 s. The outer pair reach 0.300 m at 36° and move {stat['warning']*1000:.3f} mm from 0.60 to 0.70 s. The middle fingertips span {l[9]-r[9]:.3f} m at frame 23. Their peak speeds are {r[2]:.2f} m/s (R) and {l[2]:.2f} m/s (L) during {l[0]/30:.4f}–{l[1]/30:.4f} s, inside HIT. They close at a mean height of {(l[5]+r[5])/2:.3f} m and hold through 0.95 s. The final board closes at 2.65 s.
- **Endings.** `clutch-hold` links 0.85 s to 1.60 s of `clutch`. The latter pose also starts `hurt` and `die`. `open` leads into `killed`, then `rise`. In `die` the outer boards remain 17 mm above rest with the last tips visible.

## Art review

I reviewed three passes from the front, side and over the hero’s shoulder. The main revisions lowered the palms in `die`, tightened the grip and brought the arms closer to the floor during extraction.

The blink is the weakest detail. The eyes are painted, so the head dips and turns from the light. Dust at 0.30 s and the hero’s sword during 0.60–1.05 s of `killed` are game-side cues. Neither has a mesh or control in the supplied rig.

Rebuild with `node blender.mjs make.py`.
""")
if __name__=='__main__':
    contact()
    notes()
