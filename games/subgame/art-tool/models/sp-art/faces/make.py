"""Offline build. Run python3 make.py from this folder. Requires the local Blender bridge."""
from pathlib import Path
import argparse, json, math, os, subprocess
from functools import lru_cache
from PIL import Image, ImageFilter, ImageDraw
import numpy as np

ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
TMP=Path("tmp")
OUT=Path("out")
PAINT=Path("paint")
NAMES='lion tiger bear rabbit cat dog fox cow mouse monkey pig horse'.split()
STATES=['calm','glad','hit','sad']
COVERS={'wide':(1920,1080),'square':(1200,1200),'tall':(1080,1920)}
COLORS={'tomato':'#ee4032','teal':'#119b9e'}
SIZE=(512,512)
Y,X=np.mgrid[:512,:512].astype('f')
LANCZOS=Image.Resampling.LANCZOS

def blender(*args):
    result=subprocess.run(['node','blender.mjs','studio.py',*args],capture_output=True,text=True)
    if result.returncode:
        print(result.stdout,result.stderr)
        result.check_returncode()

def frame_sources():
    for batch in (NAMES[:6],NAMES[6:]):
        print('Posing',', '.join(batch),flush=True)
        blender('portraits','1536','1',*batch)
    print('Staging the three cover compositions',flush=True)
    blender('stage',*COVERS)

def byte(x):return np.clip(x+.5,0,255).astype('uint8')
def unit(x):return np.clip(x,0,1)
def blur(x,r):
    return np.asarray(Image.fromarray(byte(x*255)).filter(ImageFilter.GaussianBlur(r)),dtype='f')/255
def shift(x,u,v):
    arr=np.roll(x,(v,u),axis=(0,1))
    if v>0:arr[:v]=0
    if v<0:arr[v:]=0
    if u>0:arr[:,:u]=0
    if u<0:arr[:,u:]=0
    return arr
def mix(base,tint,f):
    return base+(np.asarray(tint,dtype='f')-base)*unit(f)[...,None]
def noise(seed):
    rng=np.random.default_rng(seed)
    return sum(amp*np.asarray(Image.fromarray(rng.normal(size=(n,n)).astype('f')).resize(SIZE,Image.Resampling.BICUBIC)) for n,amp in [(47,.063),(155,.089),(512,.045)])

def shoulder(alpha,cx,name):
    # Convex bottom contour, rounding into the sleeve edges.
    w={'mouse':181,'monkey':212,'horse':222,'rabbit':196,'dog':207}.get(name,233)
    y0=493 if name in ('mouse','monkey') else 500
    r=((X-cx)/w)**2
    boundary=y0-37*r-14*r*r
    return unit(.5+(boundary-Y)*.76)*alpha

def rim(rgb,a,seed):
    # A broad honey glaze, a few fine ochre bristles and a little purple snow bounce.
    variation=noise(seed)
    thin=unit(a-shift(blur(a,1.55),2,3))
    band=unit(a-shift(blur(a,6),6,8))
    glow=unit(a-shift(blur(a,14),12,16))
    falloff=unit(1.43-.0014*X-.0015*Y)
    cold=unit(a-shift(blur(a,6),-3,-5))
    rgb=mix(rgb,(167,145,208),cold*.31*(1+variation))
    f=(.22*glow+.37*band+.56*thin)*falloff*(1+variation)
    rgb=mix(rgb,(255,189,104),f*.68)
    rgb=mix(rgb,(255,240,174),f**1.7*.84)
    rgb+=np.maximum(0,f[...,None])*np.array((24,9,3),dtype='f')
    return rgb

def bleed(rgb,alpha):
    """Unassociated RGB throughout the gutter, including distant texels.
    Locate nearest solid row/column neighbours and refine along the contour.
    """
    # Avoid propagating quantisation errors from almost-transparent samples.
    solid=(alpha>=64)&(rgb.max(axis=2)>0)
    y,x=Y.astype('i'),X.astype('i')
    ids=y*512+x
    locations=np.where(solid,ids,-1)
    dist=np.where(solid,0,1000000)
    def test(idx):
        nonlocal dist,locations
        d=(idx//512-y)**2+(idx%512-x)**2
        good=(idx>=0)&(d<dist)
        locations[good]=idx[good];dist[good]=d[good]
    for axis in (0,1):
        coord=x if axis==1 else y
        step=1 if axis==1 else 512
        for sign in (-1,1):
            values=np.where(solid,coord*sign,-2048)
            if sign<0:values=np.flip(values,axis)
            q=np.maximum.accumulate(values,axis)
            if sign<0:q=np.flip(q,axis)
            test(np.where(q>-2048,ids+(q*sign-coord)*step,-1))
    # Propagate diagonally from filled scan lines as well, so off-axis corners
    # get the right colour when a mipmap averages across several rows.
    for stride in (128,64,32,16,8,4,2,1):
        for axis in (0,1):
            src=locations.copy()
            for d in (-stride,stride):
                src2=np.roll(src,d,axis=axis)
                if axis==0 and d>0:src2[:d]=-1
                if axis==1 and d>0:src2[:,:d]=-1
                if axis==0 and d<0:src2[d:]=-1
                if axis==1 and d<0:src2[:,d:]=-1
                test(src2)
    assert locations.min()>=0
    return rgb.reshape((-1,3))[locations]

@lru_cache(None)
def snow_paint():
    sheet=Image.open(PAINT/'snow.png').convert('RGBA')
    alpha=np.asarray(sheet.getchannel('A'),dtype='f')
    sheet.putalpha(Image.fromarray(byte(255*unit((alpha-134)/103))))
    return sheet

def impact(name,marks):
    # Stamp centres in the paint atlas. Fit to the actual projected eye line.
    cfg={
      'lion':(1,.32,-5,.50,.38,9),'tiger':(0,-.64,-9,.51,.35,-9),
      'bear':(2,.10,-8,.64,.46,4),'rabbit':(3,-.75,-5,.42,.30,-17),
      'cat':(2,-.33,0,.55,.40,-15),'dog':(1,.51,-3,.47,.38,-4),
      'fox':(0,-.76,-9,.47,.33,6),'cow':(2,.05,0,.57,.46,5),
      'mouse':(1,.73,0,.39,.30,-7),'monkey':(1,.72,-13,.44,.33,-6),
      'pig':(0,-.61,1,.48,.33,9),'horse':(1,-.61,-1,.50,.34,8)
    }
    j,dx,dy,sx,sy,angle=cfg[name]
    left,right=np.array(marks['left']),np.array(marks['right'])
    px,py=np.array(marks['eye'])+(right-left)*dx*.5
    py+=dy
    atlas=snow_paint()
    u,v=j%2*627,j//2*627
    part=atlas.crop((u,v,u+627,v+627))
    cx,cy=[(356,366),(259,358),(334,311),(289,273)][j]
    part=part.resize((round(627*sx),round(627*sy)),LANCZOS)
    snow=Image.new('RGBA',SIZE)
    snow.alpha_composite(part,(round(px-cx*sx),round(py-cy*sy)))
    snow=snow.rotate(angle,Image.Resampling.BICUBIC,center=(px,py))
    # Breakaway crumbs on the other cheek, cap and scarf.
    chips=[(75,112,143,181),(127,246,183,298),(350,151,397,187),(852,121,917,179),(1001,478,1059,528)]
    rng=np.random.default_rng(114+NAMES.index(name))
    for i in range(28):
        t=rng.uniform(-math.pi,math.pi)
        dist=rng.uniform(82,198)
        x=px+dist*math.cos(t); y=py+.81*dist*math.sin(t)
        if y>py+28 and abs(x-marks["nose"][0])<67:continue
        s=int(rng.uniform(5,26) if i<10 else rng.uniform(3,12))
        if not all(10+s<q<501-s for q in (x,y)):continue
        chip=atlas.crop(chips[rng.integers(len(chips))]).resize((s,s),LANCZOS)
        snow.alpha_composite(chip,(int(x-s/2),int(y-s/2)))
    return np.asarray(snow,dtype='f')

def raw(name,state):
    fn=name+'-'+state
    model=Image.open(TMP/(fn+'.png')).convert('RGBA')
    # Filter covered pixels in premultiplied form, and return to straight alpha.
    rgba=np.asarray(model.resize(SIZE,LANCZOS),dtype='f')
    a=rgba[:,:,3]/255
    rgb=rgba[:,:,:3].copy()
    matte=np.asarray(Image.open(TMP/(fn+'-mask.png')),dtype='f')/255
    # Blender's emission pass stores sRGB white coverage over a black body.
    amount=matte[:,:,0]
    amount=np.where(amount<.04045,amount/12.92,((amount+.055)/1.055)**2.4)*matte[:,:,3]
    m=unit(np.asarray(Image.fromarray(amount).resize(SIZE,LANCZOS)))
    return rgb,a,np.minimum(a,m)

def teardrop(rgb,name):
    # Anchor each small bead to a lower eyelid, just outside the iris.
    marks=[(329,287,10,14),(174,301,12,15),(339,265,10,12),(195,318,11,14),
           (178,300,11,16),(314,276,9,12),(182,300,12,16),(333,272,10,13),
           (291,277,9,12),(189,247,11,15),(169,297,11,14),(324,260,11,15)]
    x,y,w,h=marks[NAMES.index(name)]
    dy=(Y-y+.75)/h-1
    dx=(X-x)/w-dy*(.13 if x>256 else -.13)
    r=((dx/(.83+.22*dy+.045*np.sin(5*dy)))**2+dy*dy)**.5
    a=unit((1.03-r)*w)
    rgb=mix(rgb,(72,38,77),shift(blur(a,2.6),2,4)*.4)
    refract=mix(rgb,(111,169,201),.48+.23*r)
    refract=mix(refract,(208,241,248),(.5+.5*dy)**2+.055)
    refract=mix(refract,(72,103,152),unit((r-.8)*4)*.7)
    refract=mix(refract,(255,246,214),unit((1-((r-.76)*7)**2)*(dy+.05))*.85)
    glint=unit((1-((dx+.35)/.25)**2-((dy+.27)/.31)**2)*2)
    glint+=unit((1-((dx-.005)/.125)**2-((dy+.53)/.093)**2)*1.6)
    return mix(rgb,mix(refract,(255,252,239),glint),a)
def mouth_cleanup(rgb,marks):
    # Suppress pale, submillimetre gaps between the puppy's two inner lip surfaces.
    x,y=marks['chin']
    here=(abs(X-x)<75)&(abs(Y-y)<47)
    green=rgb[:,:,1]
    hot=here&(green>48)&(rgb[:,:,0]<green*1.6+5)
    for delta in (3,5,7):
        narrow=(shift(green,0,delta)<39)&(shift(green,0,-delta)<39)
        rgb[hot&narrow]=[57,18,31]
    return rgb

def finish(name,state,marks,dilate=True):
    rgb,a,m=raw(name,state)
    seed=NAMES.index(name)
    if name=='dog':rgb=mouth_cleanup(rgb,marks)
    if state=='sad':rgb=teardrop(rgb,name)
    # Tone down the highlights on the unmasked white pompoms.
    neutral=unit(1-np.ptp(rgb,axis=2)/24)*unit((rgb[:,:,0]-136)/54)*unit((332-Y)/40)
    rgb=mix(rgb,(rgb-245)*1.42+[243,239,233],neutral*.90)
    # The white yarn is painted very close to paper white. Retain its stitch
    # relief and give it a little chin shadow to match the wool on the hats.
    relative=unit(m/np.maximum(a,.001))
    shade=unit(relative-shift(blur(relative,8),0,10))
    wool=(rgb-239)*1.42+220
    wool*=1-.21*shade[...,None]
    rgb=mix(rgb,wool,relative)
    a=shoulder(a,marks['scarf'][0],name)
    m=np.minimum(a,m)
    rgb=rim(rgb,a,seed)
    if state=='hit':
        snow=impact(name,marks)
        cover=snow[:,:,3]/255
        shadow=.26*shift(blur(cover,7),5,9)+.33*shift(blur(cover,2.6),2,5)
        rgb=mix(rgb,(65,40,81),shadow)
        alpha=a+(1-a)*cover
        rgb=mix(rgb,snow[:,:,:3],cover/np.maximum(alpha,.001))
        a=alpha
        m*=1-cover
    alpha=byte(a*255)
    alpha[alpha<4]=0
    rgb=byte(rgb)
    if dilate:rgb=bleed(rgb,alpha)
    portrait=Image.fromarray(np.dstack([rgb,alpha]))
    mask=Image.new("RGBA",SIZE,(255,255,255,0))
    ma=np.minimum(byte(m*255),alpha)
    ma[ma<4]=0
    mask.putalpha(Image.fromarray(ma))
    return portrait,mask

def tint(portrait,mask,color):
    rgba=np.asarray(portrait,dtype='f').copy()
    m=np.asarray(mask.getchannel('A'),dtype='f')
    factor=unit(m/np.maximum(rgba[:,:,3],1))
    c=np.array(bytes_to_rgb(COLORS[color]),dtype='f')/255
    rgba[:,:,:3]*=1+(c-1)*factor[:,:,None]
    return Image.fromarray(byte(rgba))
def bytes_to_rgb(value):return tuple(bytes.fromhex(value.lstrip('#')))

def trials():
    for group in range(2):
        art=Image.new('RGB',(1024,1536),'#f8e3ce')
        for j,name in enumerate(NAMES[group*6:group*6+6]):
            marks=json.loads((TMP/(name+'.json')).read_text())
            for i,state in enumerate(STATES):
                p,m=finish(name,state,marks[state],False)
                p=tint(p,m,('teal','tomato')[(i+j)%2]).resize((256,256),LANCZOS)
                x,y=i*256,j*256
                if (i+j//2)%2:art.paste('#302944',(x,y,x+256,y+256))
                art.paste(p,(x,y),p)
        art.save(TMP/('review-%d.jpg'%group),quality=96,subsampling=0)

def sheet():
    # All combinations at a glance. Each large quartet is followed by the
    # same poses at game size, swapping team colours for the same ground.
    row=214
    width=1040
    proof=Image.new('RGB',(width*2,row*len(NAMES)+44))
    draw=ImageDraw.Draw(proof)
    for half,(paper,ink,rule,big,small) in enumerate([
        ('#f7e4ce','#f0d9bf','#ebcbae','tomato','teal'),
        ('#302a45','#28243d','#474058','teal','tomato')]):
        x0=half*width
        draw.rectangle((x0,0,x0+width-1,proof.height-1),paper)
        draw.rectangle((x0+860,0,x0+width-1,proof.height-1),ink)
        for j,name in enumerate(NAMES):
            y=22+j*row
            if j>0:draw.line((x0+28,y,x0+width-28,y),rule)
            for i,state in enumerate(STATES):
                fn=name+'-'+state
                p=Image.open(OUT/(fn+'.png')).convert('RGBA')
                m=Image.open(OUT/(fn+'-team.png')).convert('RGBA')
                for c,s,dx,dy in ((big,198,18+208*i,8),(small,64,879+78*(i%2),36+78*(i//2))):
                    icon=tint(p,m,c).resize((s,s),LANCZOS)
                    proof.paste(icon,(x0+dx,y+dy),icon)
    proof.save(OUT/'sheet.jpg',quality=96,subsampling=0)

def export_portraits():
    meta={'version':1,'size':[512,512],'colorSpace':'sRGB','alpha':'straight',
          'mask':'white RGB, alpha is visible scarf coverage',
          'bounds':'[left, top, right, bottom] in pixels from top left, exclusive right and bottom',
          'teamColors':COLORS,'animals':NAMES,'expressions':STATES,'portraits':[]}
    for name in NAMES:
        print('Finishing',name,flush=True)
        marks=json.loads((TMP/(name+'.json')).read_text())
        for state in STATES:
            fn=name+'-'+state
            p,m=finish(name,state,marks[state])
            p.save(OUT/(fn+'.png'))
            m.save(OUT/(fn+'-team.png'))
            meta['portraits'].append(dict(id=fn,animal=name,expression=state,
                image=fn+'.png',team=fn+'-team.png',bounds=p.getchannel('A').getbbox(),
                teamBounds=m.getchannel('A').getbbox()))
    (OUT/'portraits.json').write_text(json.dumps(meta,indent=2)+'\n')
    sheet()

def export_covers():
    for fmt,size in COVERS.items():
        source=Image.open(PAINT/(fmt+'.png')).convert('RGB')
        assert abs(source.width/source.height/(size[0]/size[1])-1)<.002
        # Use the whole painting. Differences in aspect are subpixel rounding.
        source.resize(size,LANCZOS).save(OUT/('cover-'+fmt+'.jpg'),quality=97,subsampling=0)

NOTES="""# Snowball portraits

Each row of the proof sheet shows one player, in the order given in portraits.json. Read across for calm, glad, hit and sad. The small groups repeat that order at 64 pixels, two per line, with the other scarf colour.

The PNGs use straight alpha and edge colour bleed. The matching white mask gives visible scarf coverage in alpha, leaving bobbles neutral. Multiply the portrait RGB by the team colour within the scarf and keep the portrait alpha. For partial edges, use mask alpha divided by portrait alpha as the blend weight wherever portrait alpha is positive.

I posed the supplied rigs in Blender, smoothed their surfaces for close-ups and rendered the painted textures unlit. The warm rim, tears and snow are finishing layers. The original models are unchanged.

Each cover has its own Blender arrangement. I used the built-in image tool for the three paintovers and the snow accents. Small background costume and fur details are painterly interpretations. Wide and tall are enlarged from 1672 × 941 and 941 × 1672. Square is reduced from 1254 × 1254. Each uses its complete painting.

Run `python3 make.py` in the faces folder with the local Blender bridge available. The script rebuilds the renders, layouts, portraits, masks, sheet and JPEGs offline. It reuses the selected paintings in paint/ without rerunning the image model. The inputs and prompts are recorded in paint/prompts.json.
"""

def verify():
    meta=json.loads((OUT/'portraits.json').read_text())
    assert len(meta['portraits'])==48
    assert set(p['id'] for p in meta['portraits'])=={n+'-'+s for n in NAMES for s in STATES}
    margin=512
    for item in meta['portraits']:
        p,m=[Image.open(OUT/item[key]) for key in ('image','team')]
        assert p.mode==m.mode=='RGBA' and p.size==m.size==SIZE
        base,team=np.asarray(p),np.asarray(m)
        assert (team[:,:,:3]==255).all() and (team[:,:,3]<=base[:,:,3]).all()
        assert not np.any(team[:284,:,3]) and (team[:,:,3]>200).sum()>1000
        assert not np.any((base[:,:,:3]==0).all(2)&(base[:,:,3]==0)),item['id']
        for image,key in [(p,'bounds'),(m,'teamBounds')]:
            x,y,u,v=image.getchannel('A').getbbox()
            assert [x,y,u,v]==item[key]
            margin=min(margin,x,y,512-u,512-v)
        assert margin>=6,item['id']
    for fmt,size in COVERS.items():
        im=Image.open(OUT/('cover-'+fmt+'.jpg'))
        assert im.format=='JPEG' and im.size==size
        im.load()
    Image.open(OUT/'sheet.jpg').load()
    print('Verified 48 portrait/mask pairs, sheet and 3 covers. Minimum clear margin:',margin,'pixels.')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--reuse-renders',action='store_true',help='Use the Blender passes already in tmp/.')
    ap.add_argument('--check',action='store_true',help='Check an existing build without changing it.')
    options=ap.parse_args()
    if options.check:
        verify()
        return
    for folder in (TMP,OUT,Path('jobs')):folder.mkdir(exist_ok=True)
    if not options.reuse_renders:frame_sources()
    export_portraits()
    export_covers()
    (OUT/'notes.md').write_text(NOTES)
    verify()

if __name__=='__main__':main()
