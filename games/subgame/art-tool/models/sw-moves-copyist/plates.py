"""After Blender, run python3 -B plates.py to sample the GLB itself, draw
the unlit contact sheets and reproduce all figures in notes.md."""
from audit import *
from functools import lru_cache
import os
ink=(28,28,28);smoke=(85,82,80);red=(185,49,32);chalk=(248,247,244)
def grey(g):return (g,g,g)
@lru_cache(None)
def font(size):
    return ImageFont.load_default(size=size)
def plate(file):
    W=1600;top=1578;rh=268;H=top+rh*13+64
    page=Image.new('RGB',(W,H),chalk);pen=ImageDraw.Draw(page)
    def block(x,y,w,h,c):pen.rectangle((x,y,x+w-1,y+h-1),fill=c)
    def label(x,y,s,sz,c=ink,align='l',spacing=0):
        f=font(sz)
        if not spacing:
            pen.text((x,y),s,c,font=f,anchor=align+'m')
            return
        dx=[float(f.getlength(ch))+spacing for ch in s]
        if align=='m':x-=(sum(dx)-spacing)/2
        if align=='r':x-=sum(dx)-spacing
        for ch,amt in zip(s,dx):
            pen.text((round(x),y),ch,c,font=f,anchor='lm');x+=amt
    def head(y,h,left,right):
        block(0,y,W,h,ink)
        label(32,y+h//2,left,19,chalk,spacing=3)
        label(1568,y+h//2,right,15,grey(223),'r',2)
    block(0,0,W,111,ink)
    block(31,30,51,51,red)
    for i in range(3):block(42,42+10*i,[22,29,19][i],4,chalk)
    label(108,54,'THE COPYIST',53,chalk,spacing=4)
    label(1567,41,'MOTION STUDIES     /     13 ACTIONS',21,chalk,'r',2)
    label(1567,76,'SW     /     LAMPBLACK     /     30 FPS',15,grey(201),'r',2)
    block(0,111,W,458,grey(228))
    rest=file.screen('stands',0)
    for j,(a,title) in enumerate([(0,'FRONT'),(90,'SIDE'),(180,'BACK'),(-40,'THREE QUARTERS')]):
        x=16+j*321
        page.paste(camera(rest,(321,400),a,4,228,3,k=209,pad=18),(x,123))
        label(x+161,539,title,15,smoke,'m',2)
    block(1318,139,1,395,grey(166))
    label(1458,166,'UNLIT',16,smoke,'m',3)
    for a,y,d in [(-13,204,3),(23,422,6)]:
        h=180 if d==3 else 91
        page.paste(camera(rest,(190,h),a,6,228,3,k=278/d,dist=d,cen=v(0,.18,.874),pad=5),(1363,y))
        label(1458,y+h+7,str(d)+' M',15,smoke,'m',1)
    head(569,48,'HELD WARNINGS','SILHOUETTES     /     6 M')
    block(0,617,1600,474,grey(238))
    for j,(n,t) in enumerate(warnings):
        x=j*400
        p=file.screen(n,t)
        im=camera(p,(400,414),0,14,238,3,True,119,6,v(0,.065,1.45))
        page.paste(im,(x,620))
        # Keep the median axis at the root, even in the wide attacks.
        label(x+200,1032,n,23,ink,'m',1)
        label(x+200,1064,['REFERENCE','0.45 TO 0.80 S','0.38 TO 0.60 S','0.32 TO 0.50 S'][j],14,red if j else smoke,'m',2)
    head(1091,48,'INK ON PAPER','CONTACT POSES     /     UNLIT')
    block(0,1139,1600,374,grey(214))
    for i,(n,t,a,e) in enumerate([('line',1.14,82,20),('dries',2.20,-65,25),('die',1.39,99,12)]):
        x=[0,534,1067][i]
        p=file.screen(n,t)
        img=camera(p,(533,319),a,e,214,3,pad=38)
        page.paste(img,(x,1141))
        label(x+266,1477,n+'     /     %.2f s'%t,17,ink,'m',1)
    head(1513,65,'ACTION STRIPS' ,'12 EVEN SAMPLES     /     SECONDS')
    cues=['Half-turned leaf','Right brush   /   0.80 m step','Right brush   /   0.50 m step','Left brush   /   0.50 m step',
        'Three breaths','Stack and smooth','From writes','Press the leaves flat','To both knees','From open','From killed','The last line','Loop   /   2.50 m/s']
    views=[(36,7),(53,7),(-11,14),(15,17),(-66,24),(-21,24),(39,12),(26,11),(23,8),(36,8),(34,9),(37,21),(73,4)]
    for i,(n,d) in enumerate(dur.items()):
        y=top+i*rh;a,e=views[i]
        bg=[232,222][i%2]
        block(0,y,1600,rh,grey(bg))
        block(0,y,1600,41,grey(248))
        label(27,y+20,'%02d'%(i+1),17,red,'l',1)
        label(78,y+19,n,24,ink,'l',1)
        label(273,y+21,'%.2f s'%d,17,smoke,'l',1)
        label(406,y+21,cues[i],17,smoke,'l',1)
        if n in hits:
            label(1568,y+21,'HIT    %.2f TO %.2f S'%hits[n],16,red,'r',2)
        elif n=='killed':
            label(1568,y+21,'THRUST    0.60 TO 1.05 S',16,red,'r',2)
        else:label(1568,y+21,'%.1f F'%(d*30) if round(d*30,2)%1 else '%.0f F'%(d*30),14,smoke,'r',2)
        views0=[]
        for j,t in enumerate(np.linspace(0,d,12)):
            p=file.screen(n,t);mid,span=bounds(p,a,e)
            views0.append((p,mid,span,t))
        limit=[93,83,87,87,87,90,96,91,86,85,88,93,104][i]
        for j,(p,mid,span,t) in enumerate(views0):
            x=20+130*j;cx=x+65
            k=min(123/span[0],176/span[1],limit)
            # Anchor to one projected baseline. For the largest gestures the
            # lens pulls back just far enough to keep the ink on the page.
            mid=mid+(98-8-span[1]*k/2)/k*(yaw(a)@pitch(e)@Z)
            img=draw(p,(130,196),a,e,bg,k,3,mid)
            page.paste(img,(x,y+42))
            hit=n in hits and hits[n][0]<=t<=hits[n][1]
            label(cx,y+249,'%.2f'%t,14,red if hit else smoke,'m',1)
            if j:block(x,y+230,1,11,grey(bg-53))
        if n in hits:
            q,r=hits[n];x=85+1430*q/d
            block(round(x),y+41,round((r-q)*1430/d),4,red)
        print('Strip',n,flush=True)
    head(H-64,64,'SW  /  COPYIST','UNLIT     /     1024 PX     /     2 800 TRIANGLES')
    page.save('out/sheet.png')
    page.resize((800,H//2),Image.Resampling.LANCZOS).save('tmp/small.png')

def notes(f):
    cuts(f)
    loop='hurries';d=dur[loop];h=.00001
    p,q,r=[vertices(mesh,f.palette(loop,t)) for t in [d-h,0,h]]
    diff=np.max(np.linalg.norm((p+r-2*q)/h,axis=1))*1000
    assert np.max(abs(f.palette(loop,0)-f.palette(loop,d)))<1.e-7
    rows=[];blows=[];small=1.;total=0
    for n,t in dur.items():
        count,slip,z,ang,errors,stat=validate(f,n)
        assert not errors and slip<20 and z>=-15,(n,errors,slip,z)
        small=min(small,min(ang['leg sign']),min(ang['arm sign']));total+=count
        def extent(j):return '%.1f–%.1f'%(min(ang[j]),max(ang[j]))
        rows.append('| %s | %.2f | %d | %.2f | %.2f | %s | %s |'%(n,t,count,slip,z,extent('leg'),extent('arm')))
        if n in hits:
            a,b=hits[n];tm,speed=stat['peak1'];assert a<tm<b
            k='left' if n=='stroke2' else 'right'
            blows.append('| %s | %s | %.2f–%.2f | %.4f | %.2f |'%(n,k,a,b,tm,speed))
    scale=max(float(x.max()) for tr in f.tracks.values() for (j,k),x in tr.items() if k=='scale')
    lines=['# The Copyist · motion set','',
    '13 actions at 30 fps with extra subframes. All 27 joints have LINEAR rotation keys. The root stays fixed. The original 515,912 bytes of model and image data, node hierarchy, inverse binds and rest transforms match the source. Only the animation block has been replaced.','',
    '2,800 triangles (2,768 body and 32 sheet). One embedded 1,024 × 1,024 JPEG. Six connected shells before UV splits, comprising the continuous figure, two leaves, two rolls and the loose sheet.','',
    '## Playback checks','',
    f'Checked all exported keys and a 120 Hz grid, {total:,} samples in total. Slip is the largest displacement of any sole vertex from the start of its planted interval after adding game travel. Floor is the lowest visible vertex. Joint angles are interior angles in degrees, with 180° straight.','',
    '| Action | s | Samples | Slip mm | Floor mm | Knee ° | Elbow ° |','|---|---:|---:|---:|---:|---:|---:|',*rows,'',
    f'No reversed bends. The lowest dot product of the projected bend and its IK pole was {small:.3f}. No nonadjacent triangle crossings were found between the tested limbs (sleeves, cuffs, shafts, brushes and lower legs) and the torso, neck, rolls or bound stack. This test excludes robe folds and loose leaves.','',
    f'The hurries loop closes exactly in pose at 0.84 s. Maximum incoming/outgoing vertex velocity difference was {diff:.2f} mm/s at a 10 μs interval. The four contacts cover 2.10 m of game travel. The seated entry matches writes. The stroke handoff at 0.85 s and both cuts through open, killed and rise match to within 0.00001 in the skin matrices.','',
    '## Contact','',
    'Measured at 600 Hz on the right ink point or the centre of the left split tuft, with game displacement added.','',
    '| Action | Brush | Hit s | Peak s | Peak m/s |','|---|---|---:|---:|---:|',*blows,'',
    'The line tip reaches 3.00 m high and 2.70 m forward relative to the root. Both sweeps run from 95° on the drawing side to 70° across at 2.30 m radius. Keep the scale tracks enabled. The upper arms use animated stretch and the sheet joint collapses out of view outside dries, full and looks-up. The heap and sword belong to the game.','',
    '## Art notes','',
    f'The broad sweeps need up to {scale:.2f}× arm scale. The enlarged sleeve is most apparent in a frozen side view. The last sheet transfer in dries is quick, and the loose page can disappear edge-on against pale walls. The bristles overlap the sheet briefly as the single page changes roles in full.','',
    'Rebuild with `node blender.mjs make.py`, then `python3 -B plates.py`. Run `python3 -B playback.py proof` for the front, side and over-the-shoulder strips in `tmp/`.']
    with open('out/notes.md','w') as stream:stream.write('\n'.join(lines)+'\n')
if __name__=='__main__':
    f=Player()
    if 'checks' not in sys.argv:plate(f)
    if 'draw' not in sys.argv:notes(f)
