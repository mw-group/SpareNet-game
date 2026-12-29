"""Set the contact prints and check the exact file the game receives."""
import sys,math,io,json,hashlib
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from glb import File,sample,curve_heights,SPEEDS,deform
from slip import report,between_keys
from layouts import views

def shell_count(a):
    # Rejoin split UV / material vertices solely for the connectivity test.
    pos,index=np.unique(a.pos,axis=0,return_inverse=True)
    parent=list(range(len(pos)))
    def root(x):
        while x!=parent[x]:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    for i,j,k in index.reshape(-1)[a.faces]:
        parent[root(j)]=root(i)
        parent[root(k)]=root(i)
    return len(set(root(i) for i in range(len(pos))))

def audit(a):
    ref=File('refs/sp-cat.glb')
    assert len(a.bones)==42 and {"mouth.L","mouth.R","tongue"}<=set(a.bones)
    assert a.bones==ref.bones and a.parents==ref.parents
    for key in ['nodes','scenes','skins','meshes','materials','images','textures','samplers']:
        assert a.doc[key]==ref.doc[key]
    assert np.array_equal(a.inv,ref.inv)
    assert np.array_equal(a.rest,ref.rest)
    # Compare against the original delivered motion library as well as the
    # unanimated source skin. Its approved animation digest is fixed here.
    old=File('tmp/original.glb')
    anim_start=old.doc['bufferViews'][14]['byteOffset']
    assert hashlib.sha256(old.data[anim_start:]).hexdigest()=='f5eea4566893b13598d74059a42b0489f114adf55d54403f6142725260bcba5c'
    definition=json.dumps(old.doc['animations'],sort_keys=True).encode()
    assert hashlib.sha256(definition).hexdigest()=='2afab113831d4aaf0b1a1d42ad297f069e6d97d08c660b541dffc8b2c5c612a6'
    assert a.doc['animations']==old.doc['animations']
    assert a.doc['accessors']==old.doc['accessors']
    assert a.doc['nodes']==old.doc['nodes']
    for i in range(14,len(a.doc['bufferViews'])):
        assert a.view(i)==old.view(i)
    for i in range(5,13):
        assert np.array_equal(a.get(i),ref.get(i))
    assert len(a.pos)==len(ref.pos)
    mask=np.zeros(len(a.get(0)),dtype=bool)
    for i in range(5):
        check=np.any(a.get(i)!=ref.get(i),axis=1)
        mask|=check
        assert np.isfinite(a.get(i)).all()
    x,y,z=ref.get(0)[mask].T
    assert (abs(x)<.270).all() and (y>.74).all() and (y<1.06).all() and (z>.15).all()
    assert np.allclose(a.w.sum(axis=1),1,atol=2e-7,rtol=0)
    assert (a.w>=0).all() and np.allclose(np.linalg.norm(a.get(1),axis=1),1,atol=2e-5)
    for i in np.flatnonzero(np.any(a.get(0)!=ref.get(0),axis=1)):
        copies=np.flatnonzero(np.all(ref.pos==ref.pos[i],axis=1))
        assert np.all(a.pos[copies]==a.pos[i])
        assert np.all(a.idx[copies]==a.idx[i]) and np.all(a.w[copies]==a.w[i])
    print('Identical action definitions and samples. Face attributes updated on',mask.sum(),'vertices.')
    img=Image.open(io.BytesIO(a.tex))
    diff=np.any(np.asarray(img)!=np.asarray(Image.open(io.BytesIO(ref.tex))),axis=2)
    # Include the one-texel chroma upsampling fringe around the 16px blocks.
    diff[15:177,63:433]=False
    assert not diff.any()
    shells=shell_count(a)
    assert len(a.faces)==5500 and shells==1
    assert img.size==(1024,1024) and img.format=='JPEG'
    anims=a.doc['animations']
    assert list(views)==[d['name'] for d in anims]
    assert len(anims)==21
    table=[];loops=0;drift=0;lowest=1.;between=1.
    ends={};arc=0
    expected=dict(zip(views,[72,24,15,36,60,15,30,21,39,15,33,33,30,30,60,18,30,72,60,84,78]))
    expected_loops={'idle','walk','run','carry','carry-run','aim','dizzy','slide','glad','glad-2','sad','sad-2'}
    for c in anims:
        n=c['name'];loop=c['extras']['loop']
        m,local=sample(a,c)
        assert np.all(m[:,0]==np.eye(4)) and (local[...,7:]>.99999).all() and (local[...,7:]<1.00001).all()
        assert len(m)==expected[n]+1 and loop==(n in expected_loops)
        assert c['extras'].get('release')=={'throw':.30,'throw-big':.80}.get(n)
        assert c['extras'].get('speed')==SPEEDS.get(n)
        assert all(ch['target']['node']!=a.names.index('root') for ch in c['channels'])
        ends[n]=m[[0,-1]]
        feet=[a.bones.index('foot.'+s) for s in ('L','R')]
        if n in SPEEDS:
            # Verify the signed slope of each planted foot independently.
            for j in feet:
                ft=m[:,j,:3,3]
                on=np.where(ft[:,1]<.080)[0]
                assert len(on)>=5 and np.all(np.diff(on)==1)
                assert np.max(abs(np.diff(ft[on,2])*30+SPEEDS[n]))<.0001
            assert deform(a,m)[:,:,1].min(1).max()>.03
        if n in ('fall-front','fall-back'):
            assert (m[:,feet,1,3].min(1)-m[:,a.bones.index('head'),1,3]).max()>.22
            assert abs(m[-8:]-m[-1]).max()<2e-6
        if n in ('dizzy','aim','knead','glad','sad','sad-2','fall-front','fall-back','hit'):
            for b in ('mouth.L','mouth.R','tongue'):
                assert any(a.names[ch['target']['node']]==b for ch in c['channels'])
        if loop:
            assert np.array_equal(local[0],local[-1])
            loops+=1
        peak,total,floor,err=report(a,c)
        between=min(between,curve_heights(a,local,np.arange(1,12)/12).min())
        drift=max(total,drift)
        deviation=between_keys(a,c)
        if deviation>arc:arc,arcname=deviation,n
        lowest=min(lowest,floor)
        release=c['extras'].get('release')
        frames=len(m)-1
        event=f'{release:.2f} s · frame {round(release*30)}' if release else '—'
        table.append(f'| `{n}` | {frames/30:.1f} s | {"Yes" if loop else "No"} | {event} |')
    for x,y in [('aim','throw'),('fall-back','up'),('fall-front','up-front'),('throw-big','up-front')]:
        gap=abs(ends[x][1]-ends[y][0]).max()
        print(x,'to',y,gap)
        assert gap<2e-6
    assert lowest>-.000005 and drift<.001 and arc<.12
    print('In-between floor minimum',between)
    assert between>-.00001
    print('Comparison OK',shells,'shells,',loops,'loops. Slip (cm)',drift,'floor (m)',lowest)
    text=f"""# Marmalade · Snowball fight

{len(a.faces):,} triangles, {shells} connected shell after joining identical positions across UV and material seams, and one embedded {img.width} × {img.height} {img.format}. The two unlit materials share that image. There are no other loose shells.

## Playback

All actions use 30 samples per second, starting at frame 0. The root stays at the origin. All {loops} loops repeat their first sample exactly. The throw begins at the start pose of `aim`. The two get-ups begin at the matching fall poses. The big throw also ends at the start of `up-front`.

Move the character forward at **1.4 m/s** for `walk` (1.12 m per loop) and **3.4 m/s** for `run` and `carry-run` (1.70 m per loop). Each has two steps with a short airborne phase. The animation extras record the speed in metres per second.

| Action | Length | Loops | Ball leaves hand |
|---|---:|:---:|---|
{chr(10).join(table)}

Use the existing `hold.R` joint as the centre of a game-supplied snowball. In the sheet the small ball has a radius of 9.1 cm and appears from frame 21 of `knead`. The big one has a radius of 37 cm. Detach on the release frame, before the follow-through. The sheet shows the red team tint, the two sizes of preview ball and soft ground shadows. These are presentation elements. Snow impacts and the kicked lump are game effects.

## Facial expressions

The raised brows, rounded eye openings and crooked smile use the existing face loops. I adjusted their UVs, local skin weights, normals and paint. The brows pull up the centre of the muzzle a little during the frown. The eye highlights and amber rings are painted. The eyelids still close using their original 58 mm of travel.

`proof-face.png` pairs the previous and current mesh at rest and at six matching frames. Both bust views use the same camera, framing and unlit shader. The tail is omitted from these close-ups. The motion sheet shows the complete figure.

## File checks

I read `refs/sp-cat.glb` and `out/sp-moves.glb`. All {len(a.bones)} joints match by name and order, including `mouth.L`, `mouth.R` and `tongue`. Parent links, local rest transforms and inverse bind matrices match exactly. Maximum absolute rest-matrix difference is 0. Triangle indices, materials, and mesh data outside the face match. The JPEG retains the original compression blocks outside the painted area. A decoded pixel comparison found no differences outside the facial patch. Bone scales stay at 1.

I also compared the export with the previous motion library. All 21 action names, channels, interpolation modes, key times, values and clip metadata match exactly. The rebuild verifies the previous animation data against its saved digest and compares every animation buffer with the new file.

**Largest measured foot slip** was {arc:.4f} cm including interpolation, in `{arcname}`. At the 30 Hz keys the largest cumulative slip during a plant was {drift:.6f} cm. I tracked skinned sole vertices within 2 mm of the ground on consecutive samples and added the game travel given above. For each planted interval I also measured the largest horizontal excursion from the first key at 11 evenly spaced points using glTF rotation interpolation.

Across every action the lowest vertex was {lowest*1000:.5f} mm above the floor at the keys and {between*1000:.5f} mm between keys. Both feet rise above the head joint in each fall. Each landing holds its final pose from frame 26 through frame 33.

## What still bothers me

The fixed lid travel makes the eyes a little wider than tall. On the way into a blink, the painted highlights compress with the eye. The whistle still reads best in close-up.

## Rebuild

Run `node blender.mjs make.py` from this folder. The script imports the reference, bakes the approved actions on the original skin, applies the face revision and renders both sheets from the exported data. The layout step uses the installed Python 3, NumPy and Pillow. To rebuild the optional two-view `preview.mp4`, run `node blender.mjs make.py -- reel` after the main build. This step uses the installed FFmpeg.
"""
    Path('out/notes.md').write_text(text)

ink='#154854';muted='#655374';red='#BB3934';gold='#F5B757';cream='#FFF2DA'
@lru_cache(None)
def font(size,weight=0):
    if weight=='mono':return ImageFont.truetype('Menlo.ttc',size,index=1)
    if weight=='round':return ImageFont.truetype('Arial Rounded Bold.ttf',size)
    return ImageFont.truetype('Avenir Next.ttc',size,index=weight)
def label(x,y,msg,size=20,color=ink,weight=0,align='lm'):
    draw.text((x,y),msg,font=font(size,weight),anchor=align,fill=color)
def crystal(x,y,r,c):
    for a in range(0,360,60):
        t=math.radians(a)
        def at(u,v=0):return (x+r*(u*math.sin(t)+v*math.cos(t)),y+r*(u*math.cos(t)-v*math.sin(t)))
        draw.line([at(0),at(1)],fill=c,width=3)
        draw.line([at(.84,-.26),at(.56),at(.84,.26)],fill=c,width=3)
def rule(y):
    draw.line((42,y,1558,y),fill='#D7BFC6',width=1)
    for x in range(44,1552,17):
        draw.line((x,y+5,x+7,y+5),fill='#E6CFCD',width=2)
def sky(y,h,shade,seed):
    # A page of warm, finely grained paper with a lilac snow line.
    Y,X=np.mgrid[0:h,0:1600].astype('f')
    X/=1600;Y/=h
    u=Y+.024*np.sin(X*14+.3*seed)
    rng=np.random.default_rng(seed)
    tone=(np.exp(-((u-.84)/.165)**2)*.83+.13*X+.08)
    if shade==2:
        a,b=(255,240,214),(238,199,199)
    elif shade==1:a,b=(255,246,231),(226,207,225)
    else:a,b=(254,239,224),(240,207,205)
    data=np.array(a)+(np.array(b)-a)*tone[:,:,None]+rng.normal(0,1.85,tone.shape)[:,:,None]
    board.paste(Image.fromarray(np.uint8(np.clip(data,0,255))),(0,y))
    for _ in range(118 if shade==2 else 37):
        x=int(rng.uniform(0 if shade==2 else 300,1598)); yy=int(y+rng.uniform(.11,.91)*h)
        r=int(rng.integers(1,4))
        if rng.random()<.2:
            r*=3
            draw.polygon([(x,yy-r-2),(x+1,yy-1),(x+r,yy),(x+1,yy+1),(x,yy+r+2),(x-1,yy+1),(x-r,yy),(x-1,yy-1)],fill='#FFFDFC')
        else:draw.ellipse((x-r,yy-r,x+r,yy+r),fill='#FFF9F1')
def panelset(path):
    atlas=Image.open(path+'.png').convert('RGBA')
    w,h,n,panels,metrics=json.loads(Path(path+'.json').read_text())
    def panel(i,x,base,limw,limh):
        cx,cy=i%n*w,i//n*h
        tile=atlas.crop((cx,cy,cx+w,cy+h))
        tile=tile.crop(tile.getbbox())
        scale=min(limw/tile.width,limh/tile.height)
        tile=tile.resize((round(tile.width*scale),round(tile.height*scale)),Image.Resampling.LANCZOS)
        width,height=tile.size
        lift=max(0,round(metrics[i][3]*scale*.78))
        if limh<300 and height+lift>245:
            shrink=245/(height+lift)
            width,height,lift=round(width*shrink),round(height*shrink),round(lift*shrink)
            tile=tile.resize((width,height),Image.Resampling.LANCZOS)
        py=base-lift
        xx=int(x-width*.5)
        mask=np.array(tile.getchannel('A'))
        pts=np.where(mask[-max(3,height//16):,:]>130)[1]
        floorx=xx+round(pts.mean()) if len(pts) else x
        center=round(.68*floorx+.32*x)
        wide=panels[i][0] in ('slide','fall-back','fall-front','up-front','up','dodge')
        sx=(width*.29 if wide else height*.188)+lift*.15
        sy=max(5,height*.027)+lift*.06
        for d,amount in [(1,.26),(.47,.30)]:
            r,q=round(sx*2.6),round(sy*2.7)
            yy,xxx=np.mgrid[-q:q+1,-r:r+1]
            alpha=amount*np.exp(-.5*((xxx/sx)**2+(yy/sy)**2)/d**2)*np.exp(-lift/35)
            color=Image.new('RGB',alpha.shape[::-1],(105,65,113))
            board.paste(color,(center-r,base-q),Image.fromarray(np.uint8(alpha*255)))
        board.paste(tile,(xx,py-height),tile)
    return panel

def assemble(a):
    global board,draw
    head=648;rh=320
    board=Image.new('RGB',(1600,head+rh*21+75),cream)
    draw=ImageDraw.Draw(board)
    sky(0,head,2,87)
    crystal(69,59,29,red)
    label(122,55,'Snowball Fight',57,ink,8)
    label(1548,44,'MARMALADE    /    MOTION SHEET',24,ink,8,'rm')
    label(1548,77,'21 ACTIONS     •     30 FPS     •     UNLIT',17,muted,0,'rm')
    turn=panelset('tmp/turn')
    for i,t in enumerate(['FRONT','SIDE','BACK','THREE-QUARTER']):
        x=206+i*396
        turn(i,x,577,376,447)
        label(x,613,t,17,muted,0,'mm')
    fig=panelset('tmp/frames')
    for j,(name,frames) in enumerate(views.items()):
        clip=a.doc['animations'][j]
        timing=a.get(clip['samplers'][0]['input'])
        y=head+j*rh;sky(y,rh,j%2,j+147)
        rule(y)
        stripe=red if j in (7,8) else '#176364'
        label(50,y+96,'%02d'%(j+1),20,stripe,'mono')
        draw.line((92,y+96,143,y+96),fill='#D8AC8A',width=2)
        label(48,y+141,name,38 if len(name)<10 else 35,ink,'round')
        state='LOOP' if clip['extras']['loop'] else 'ONCE'
        label(50,y+188,f'{timing[-1,0]:.1f} s    /    {state}',18,muted,0)
        if name in SPEEDS:
            label(50,y+220,f'{SPEEDS[name]:.1f} m/s',18,stripe,8)
        for i,(f,yaw,alt) in enumerate(frames):
            x=438+i*325
            airborne=name=='glad' and f>50
            fig(j*4+i,x,y+266,294,251 if not airborne else 215)
            event=clip['extras'].get('release',-1)
            if round(event*30)==f:
                label(x,y+292,'F%02d   •   RELEASE'%f,16,red,8,'mm')
            else:label(x,y+292,'F%02d'%f,15,muted,'mono','mm')
    y=head+21*rh
    rule(y)
    label(50,y+39,'SP-MOVES',20,ink,8)
    label(1550,y+39,'Frame numbers start at 0. Snowballs preview the hand attachment.',19,muted,2,'rm')
    board.save('out/sheet.png',compress_level=6)
    board.resize((640,round(board.height*.4)),Image.Resampling.LANCZOS).save('tmp/proof.png')
    board.crop((0,0,1600,head+rh*2)).save('tmp/top.png')

def comparison():
    global board,draw
    board=Image.new('RGB',(1600,2208),cream)
    draw=ImageDraw.Draw(board)
    sky(0,940,2,55)
    crystal(68,60,27,red)
    label(120,54,'Marmalade',56,ink,8)
    label(1550,56,'FACE STUDY     /     REST POSE',24,ink,8,'rm')
    def place(atlas,rect,center,y,width,height):
        tile=atlas.crop(rect).resize((width,height),Image.Resampling.LANCZOS)
        board.paste(tile,(center-width//2,y),tile)
    poses=[]
    for side,prefix in enumerate(['before','after']):
        cx=407+786*side
        label(cx,125,prefix.upper(),23,red if side else muted,8,'mm')
        img=Image.open('tmp/'+prefix+'-face.png')
        place(img,(12,3,1408,1469),cx,163,740,777)
        poses.append(Image.open('tmp/'+prefix+'-poses.png'))
    w,h,n,shots,info=json.loads(Path('tmp/after-poses.json').read_text())
    assert shots==json.loads(Path('tmp/before-poses.json').read_text())[3]
    for row in range(3):
        y=940+row*402
        sky(y,402,row%2,68+row)
        rule(y)
        draw.line((800,y+35,800,y+382),fill='#D7BFC6',width=2)
        for col in range(2):
            i=row*2+col
            cx=405+790*col
            name,f,_,_=shots[i]
            label(cx-350,y+40,name,32,ink,'round')
            label(cx+350,y+41,f'F{f:02d}',18,muted,'mono','rm')
            x0,y0=i%n*w,i//n*h
            for side,atlas in enumerate(poses):
                x=cx+(side*2-1)*186
                place(atlas,(x0+9,y0+12,x0+w-9,y0+h-12),x,y+78,364,324)
    rule(2146)
    label(53,2180,'BEFORE   /   AFTER',18,ink,8)
    label(1547,2180,'Same frame, camera and scale in each pair.  All 21 clips are unchanged.',20,muted,2,'rm')
    board.save('out/proof-face.png')
    board.resize((1000,1380),Image.Resampling.LANCZOS).save('tmp/overall.png')

if __name__=='__main__':
    a=File('out/sp-moves.glb')
    audit(a)
    if 'verify' not in sys.argv:
        assemble(a)
        comparison()
