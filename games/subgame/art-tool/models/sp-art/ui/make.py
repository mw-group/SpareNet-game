"""Rebuild Snowball Meadow from the individual, saved image-tool paintings.
Run python3 make.py from here. Only Pillow, numpy and the standard library are used.
"""
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageOps, ImageFilter, ImageDraw
import base64, io, json, os
import numpy as np

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
OUT = Path("out")
OUT.mkdir(exist_ok=True)
LZ = Image.Resampling.LANCZOS
items = {}
previews = {}
ICON_NAMES = """play friends room random settings sound sound-off music music-off language
back close ok no crown medal-gold medal-silver medal-bronze heart star
star-empty snowball big-snowball hit knocked-down dizzy ping-good ping-weak ping-bad chat
happy-face sad-face laugh-face angry-face help lock unlock full-screen share clock""".split()


def blank(w, h=None):
    return Image.new("RGBA", (w, h or w))


def centre(base, tile, x=None, y=None):
    x = base.width / 2 if x is None else x
    y = base.height / 2 if y is None else y
    base.alpha_composite(tile, (round(x - tile.width / 2), round(y - tile.height / 2)))
    return base


@lru_cache(maxsize=16)
def source(name):
    im = Image.open(Path('paint') / (name+'.png')).convert('RGBA')
    # Ignore the near-invisible haze beyond the real, antialiased fibre edge.
    a = im.getchannel('A')
    x, y, r, b = a.point(lambda z: 255 if z > 60 else 0).getbbox()
    im.putalpha(a.point(lambda z: max(0, min(255, round((z-9)*255/239)))))
    return im.crop((x-4, y-4, r+4, b+4))


def size(im, w, h, contain=False):
    # Pillow resamples RGBA in premultiplied space, then unassociates.
    return ImageOps.contain(im, (w,h), method=LZ) if contain else im.resize((w,h), LZ)


def artwork(name, w, h, pad=8, contain=False):
    return centre(blank(w,h), size(source(name),w-2*pad,h-2*pad,contain))


def bleed(im):
    """Dilate colour under transparent pixels, including holes, without growing alpha."""
    px = np.array(im)
    a = px[..., 3]
    a[a < 4] = 0
    a[a > 251] = 255
    known = a >= 110
    # Propagate outward in 8-connected shells with no wrap-around.
    if not known.any():
        raise ValueError("empty sprite")
    inner = known.copy()
    inner[1:] &= known[:-1]
    inner[:-1] &= known[1:]
    inner[:,1:] &= known[:,:-1]
    inner[:,:-1] &= known[:,1:]
    y, x = np.nonzero(known & ~inner)
    rgb = px[...,:3]
    while len(y):
        ys, xs = [], []
        for dy, dx in ((0,1),(1,0),(0,-1),(-1,0),(1,1),(-1,1),(-1,-1),(1,-1)):
            v, u = y + dy, x + dx
            np.clip(v, 0, a.shape[0]-1, out=v)
            np.clip(u, 0, a.shape[1]-1, out=u)
            take = ~known[v,u]
            v,u = v[take],u[take]
            known[v,u] = True
            rgb[v,u] = rgb[y[take],x[take]]
            ys.append(v)
            xs.append(u)
        y,x = np.concatenate(ys),np.concatenate(xs)
    return Image.fromarray(px)


def emit(name, im, use, margins=None, **props):
    assert name not in items
    w,h = im.size
    if im.mode == 'RGBA':
        im = bleed(im)
        l,t,r,b = im.getchannel('A').getbbox()
        assert min(l,t,w-r,h-b) >= 6, (name,l,t,w-r,h-b)
    if margins:
        l,t,r,b = margins
        assert l+r<w and t+b<h and min(margins)>=6
    file = name+'.png'
    im.save(OUT / file, compress_level=6)
    items[name] = dict(name=name, file=file, width=w, height=h, margins=margins, use=use, **props)
    previews[name] = im
    return im


def ramp(im, stops, channel='L', mix=None):
    """Tint by value while retaining the original stitch/fibre lighting."""
    rgb = np.asarray(im.convert('RGB'))
    f = np.asarray(im.convert('L')) if channel=='L' else rgb[...,channel]
    lut = np.stack([np.interp(np.arange(256), [s[0] for s in stops], [s[1][i] for s in stops])
                    for i in range(3)],axis=1).astype('uint8')
    result = Image.fromarray(lut[f])
    if mix is not None:
        mask = Image.fromarray((np.clip(mix,0,1)*255).astype('uint8'))
        result = Image.composite(result,im.convert('RGB'),mask)
    result.putalpha(im.getchannel('A'))
    return result


COCOA = [(0,(31,15,32)),(82,(65,31,43)),(151,(96,53,56)),(218,(137,78,68)),(255,(231,171,113))]
TEAL = [(0,(14,16,33)),(54,(16,40,62)),(113,(9,80,89)),(172,(2,120,127)),(203,(12,147,149)),(255,(102,207,181))]
WHITE = [(0,(45,45,45)),(72,(124,124,124)),(152,(193,193,193)),(215,(244,244,244)),(255,(255,255,255))]
SLATE = [(0,(36,26,44)),(72,(85,68,85)),(169,(137,128,144)),(230,(189,179,179)),(255,(236,223,206))]


def press(im):
    # Keep the bottom anchored and the art registered. Compress the lower gusset.
    w,h = im.size
    split = int(h*.81)
    n = round(h*.11)
    out = blank(w,h)
    body = im.crop((0,0,w,split))
    out.paste(body, (0,n))
    bottom = im.crop((0,split,w,h-8))
    out.paste(size(bottom,w,h-8-split-n),(0,split+n))
    return out


def ribbon(name,w,h):
    # Extend a straight stretch of the original key at native yarn scale.
    strip = size(source(name), round(3.75*(h-16)),h-16)
    n = strip.width
    cap = round(n*.26)
    core = strip.crop((cap,0,n-cap,strip.height))
    gap = w-16-cap*2
    repeat = max(1,round(gap/core.width))
    result = blank(w,h)
    result.paste(strip.crop((0,0,cap,strip.height)),(8,8))
    for i in range(repeat):
        x, x2 = round(i*gap/repeat), round((i+1)*gap/repeat)
        tile = core if i%2==0 else ImageOps.mirror(core)
        result.paste(size(tile,x2-x,strip.height),(cap+8+x,8))
    result.paste(strip.crop((n-cap,0,n,strip.height)),(w-8-cap,8))
    return result


def trim():
    margin = [106,47,106,65]
    for key in ['button-main','button-plain']:
        art = artwork(key,640,200)
        emit(key,art,'Primary action' if key.endswith('main') else 'Secondary action',margin)
        emit(key+'-down',press(art),'Pressed state. Move label down by 22 source pixels.',[106,66,106,65])
    emit('button-off',ramp(press(art),SLATE),'Unavailable action',[106,66,106,65])
    emit('panel',artwork('panel',900,700),'Large dialog. Inset text below the snow.',[202,199,202,138])
    emit('panel-small',artwork('panel',600,400),'Compact dialog',[138,118,138,83])
    emit('title-board',artwork('title-board',900,220),'Sign for a short heading',[144,87,144,49])
    tab = artwork('button-plain',400,150)
    emit('tab',press(tab),'Inactive tab',[83,54,83,47])
    emit('tab-on',artwork('button-main',400,150),'Selected tab',[83,42,83,47])
    emit('field-input',artwork('field-input',620,150),'Text input well',[100,40,100,40])
    emit('bar-ground',ramp(ribbon('field-input',600,80),COCOA),'Meter track',[67,26,67,26])
    emit('bar-fill',ramp(ribbon('button-plain',570,62),WHITE),'Tint and clip from left',[46,21,46,23],tint=True)
    emit('bubble',artwork('bubble',534,212),'Speech. Keep tail at lower left.',[119,49,79,74])
    emit('toast',ramp(artwork('button-plain',660,142),COCOA),'Short notification in light type',[103,36,103,46])


def tile_knit():
    # Find integer multiples of the yarn repeat, then feather overlapping periods.
    a = np.asarray(Image.open('paint/pattern-knit.png').convert('RGB'),np.float32)
    for axis in (0,1):
        a = np.swapaxes(a,0,axis)
        n = len(a)
        def err(d):
            return np.square(a[:-d:3,::3]-a[d::3,::3]).mean()
        d = min(range(round(n*.75),round(n*.93)),key=err)
        overlap = n-d
        v = (np.cos(np.linspace(0,np.pi,overlap))[:,None,None]+1)*.5
        a[:overlap] = a[d:]*v + a[:overlap]*(1-v)
        a = np.swapaxes(a[:d],axis,0)
    im = Image.fromarray(a.astype('uint8'))
    # Apply the resizing kernel with periodic neighbours at all boundaries.
    repeated = Image.fromarray(np.tile(np.array(im),(3,3,1)))
    return size(repeated,1536,1536).crop((512,512,1024,1024))


def worlds():
    for k,desc in [('menu','Afternoon meadow'),('win','Victory in the meadow'),('lose','Blue hour in the meadow')]:
        name='back-'+k
        im=Image.open('paint/'+name+'.png').convert('RGB')
        emit(name, ImageOps.fit(im,(1920,1080),method=LZ),desc+'. Full bleed.')
    emit('pattern-knit',tile_knit(),'Repeat on both axes',tile=True)

AMBER = [(0,(88,27,38)),(80,(162,58,15)),(138,(218,84,10)),(213,(255,164,12)),(255,(255,224,110))]
ICE = [(0,(41,24,55)),(90,(62,49,87)),(167,(103,97,142)),(218,(158,155,183)),(255,(197,195,212))]


def disk(w, color):
    im = blank(w*3)
    ImageDraw.Draw(im).ellipse((1,1,w*3-2,w*3-2),fill=color)
    return size(im,w,w)


def outline(im, radius=3, color='#4e2844', shift=(0,0)):
    base = Image.new('RGBA',im.size,color)
    base.putalpha(im.getchannel('A').filter(ImageFilter.MaxFilter(2*radius+1)).filter(ImageFilter.GaussianBlur(.55)))
    res = blank(*im.size)
    res.alpha_composite(base,shift)
    return centre(res,im)


def cushion(n, hue='teal'):
    q = artwork('pad',n,n)
    if hue=='teal':
        return q
    # Keep the original creamy stitches and edge light on the cushion.
    r,g,b = np.array(q.convert('RGB'),dtype=float).transpose(2,0,1)
    mask = (g-r+7)/18
    colors = {
        'pumpkin':[(0,(75,19,30)),(58,(153,42,19)),(95,(203,59,16)),(133,(238,91,6)),(178,(255,147,20)),(255,(255,216,116))],
        'red':[(0,(60,17,37)),(54,(124,22,32)),(106,(183,29,28)),(144,(220,42,24)),(205,(249,101,51)),(255,(255,166,103))],
        'plum':[(0,(24,18,42)),(82,(59,42,76)),(127,(94,67,103)),(170,(124,95,127)),(255,(216,180,158))],
        'honey':[(0,(82,35,25)),(62,(161,76,13)),(130,(248,161,23)),(175,(255,195,57)),(255,(255,230,128))],
    }
    return ramp(q,colors[hue],1,mask)


def well(n, rim, colors):
    # Use just the felt centre. The nap continues behind the separate braid.
    inner = round(n*.84)
    nap = source('pad')
    nap = size(nap.crop((int(.21*nap.width),int(.19*nap.height),
                         int(.79*nap.width),int(.77*nap.height))),inner,inner)
    face = ramp(nap,colors,channel=1)
    y,x = np.mgrid[-1:1:complex(0,inner),-1:1:complex(0,inner)]
    shade = np.clip((x*x+(y-.08)**2-.34)*.74,0,.48)
    face = Image.fromarray((np.asarray(face.convert('RGB'))*(1-shade[...,None])).astype('uint8'))
    face.putalpha(disk(inner,'white').getchannel('A'))
    return centre(centre(blank(n),face),rim)


def hud():
    red = artwork('score-red',420,160)
    emit('score-red',red,'Tomato team score')
    # Preserve value contrast in the braided rim when shifting yarn hue.
    col = np.array(red.convert('RGB'),np.float32)
    value = np.clip(col[...,0]*.90+col[...,1]*.46,0,255)
    gray=Image.fromarray(value.astype('uint8')).convert('RGBA')
    gray.putalpha(red.getchannel('A'))
    emit('score-teal',ramp(gray,TEAL),'Teal team score')
    emit('clock-board',artwork('button-plain',312,148),'Match time in dark type')
    loop = artwork('ring',128,128,pad=12)
    sight = outline(loop,4,'#3f243e')
    centre(sight,disk(13,'#432339'))
    centre(sight,disk(7,'#fff5da'))
    emit('crosshair',sight,'Centre on aim point')
    ring = artwork('ring',256,256,pad=10)
    cold = ramp(ring,ICE)
    warm = ramp(ring,AMBER)
    y,x = np.mgrid[:256,:256] + .5
    angle = np.arctan2(x-128,128-y)%(np.pi*2)
    sheet = blank(1024,768)
    for i in range(12):
        opacity=np.clip(((i+1)*np.pi/6-angle)*110+.5,0,1)
        frame = Image.composite(warm,cold,Image.fromarray((opacity*255).astype('uint8')))
        sheet.paste(bleed(frame),((i%4)*256,(i//4)*256))
    emit('throw-power',sheet,'Clockwise charge, left to right then down. Hide at zero.',
         frames=dict(width=256,height=256,columns=4,rows=3,count=12,firstStep=1))
    inset = well(200,artwork('ring',200,200),COCOA)
    emit('snowball-slot-empty',inset,'Empty ammunition pocket')
    filled = centre(inset.copy(),size(source('snowball'),138,138,True),100,94)
    emit('snowball-slot',filled,'One snowball in pocket')
    emit('hit-direction',artwork('hit-direction',230,178,contain=True),'Rotate about the aim point towards incoming snow')
    emit('name-ground',ramp(ribbon('button-plain',340,96),COCOA),'Backing for light player names')
    emit('team-arrow',ramp(artwork('team-arrow',120,106,contain=True),WHITE),'Tint by team above player',tint=True)


def controls():
    for n,hue,icon,extent,action in [
        ('throw','pumpkin','snowball',158,'Throw a snowball'),
        ('throw-big','red','big-snowball',204,'Throw a big snowball'),
        ('knead','teal','mittens',195,'Pack snow'),
        ('dodge','teal','boot',182,'Dodge'),
        ('slide','teal','sled',194,'Slide')]:
        base = cushion(320,hue)
        emblem = previews[icon] if icon in previews else source(icon)
        face = centre(blank(320),size(emblem,extent,extent,True),160,150)
        if n=='throw':
            # Short trails from the trailing edge identify flight.
            streak = size(source('button-plain'),79,16).rotate(19,Image.Resampling.BICUBIC,expand=True)
            trail = centre(blank(320),streak,110,177)
            centre(trail,size(streak,68,33),113,199)
            face = centre(trail, size(source(icon),130,130),183,136)
        centre(base,outline(face,3,'#623043',(0,5)))
        emit('pad-'+n,base,action)
    ground = well(320,ramp(artwork('ring',320,320),ICE),
                  [(0,(26,16,36)),(125,(87,63,91)),(220,(143,111,137)),(255,(236,197,153))])
    emit('pad-stick-ground',ground,'Stationary thumbstick well')
    knob = cushion(320,'honey')
    centre(knob,size(source('paw'),172,172,True),160,150)
    emit('pad-stick-knob',knob,'Moving thumbstick. Display at about half the well diameter.')


def signal(active):
    out = blank(192)
    colors = ['','red','honey','teal']
    for i,h in enumerate([66,116,166]):
        swatch = size(source('button-main'),h,49).transpose(Image.Transpose.ROTATE_90)
        if i>=active:
            swatch=ramp(swatch,[(0,(112,88,108)),(130,(181,164,177)),(216,(218,202,207)),(255,(239,229,216))])
        else:
            swatch=ramp(swatch,dict(teal=TEAL,honey=AMBER,
                red=[(0,(75,10,40)),(96,(187,23,16)),(164,(228,50,37)),(235,(255,165,92)),(255,(255,229,187))])[colors[active]])
        centre(out,swatch,38+58*i,179-h/2)
    return out


def icons():
    forms={}
    for name in ICON_NAMES:
        if name.endswith('-off'):
            q=artwork(name[:-4],192,192,13,True)
            mute=centre(blank(192),size(source('close'),92,92),131,130)
            centre(q,outline(mute,3,'#fff4d9'))
        elif name in ('medal-silver','medal-bronze'):
            q = forms['medal-gold']
            rgb = np.array(q.convert('RGB'),np.float32)
            y,x = np.mgrid[:192,:192]
            ribbon = (y<60) & ((rgb[...,0]-rgb[...,1]*2.0)>46)
            ramps={'silver':[(0,(40,28,46)),(80,(80,77,103)),(177,(151,160,194)),(215,(196,214,234)),(255,(255,251,245))],
                   'bronze':[(0,(55,19,35)),(60,(89,35,31)),(160,(159,72,33)),(202,(199,106,56)),(255,(255,204,145))]}
            q = ramp(q,ramps[name.split('-')[1]],mix=~ribbon)
        elif name == 'star-empty':
            q = ramp(forms['star'],SLATE)
            inside = q.getchannel('A').filter(ImageFilter.MinFilter(37)).filter(ImageFilter.GaussianBlur(1))
            q.putalpha(Image.fromarray(np.maximum(0,np.asarray(q.getchannel('A'),int)-np.asarray(inside,int)).astype('uint8')))
        elif name.startswith('ping-'):
            q=signal({'ping-good':3,'ping-weak':2,'ping-bad':1}[name])
        elif name=='dizzy':
            orbit = size(source(name),192,116).rotate(18,Image.Resampling.BICUBIC,expand=True)
            q=centre(blank(192),size(orbit.crop(orbit.getbbox()),174,174,True))
        elif name == 'big-snowball':
            q=artwork('snowball',192,192,10,True)
            centre(q,size(source('star'),68,68,True),43,47)
            centre(q,size(source('star'),46,46,True),149,32)
        else:
            q=artwork(name,192,192,23 if name=='snowball' else 9,True)
        forms[name]=q
        emit(name,q,'Icon for '+name.replace('-',' '))


def sheet():
    # Quiet matte, grouped by role. Include an actual 32px instance beside each icon.
    board = Image.new('RGB',(2160,2080),'#eddbcc')
    draw=ImageDraw.Draw(board)
    def put(key,x,y,w,h,full=False):
        im = previews[key]
        pic = size(im,w,h,not full)
        board.paste(pic,(int(x-pic.width/2),int(y-pic.height/2)),pic if pic.mode=='RGBA' else None)
    for i,key in enumerate(('back-menu','back-win','back-lose')):
        put(key,360+720*i,202,720,405)
    draw.rectangle((0,405,2160,1065),fill='#bdb2c6')
    for i,key in enumerate(('button-main','button-main-down','button-plain','button-plain-down','button-off')):
        put(key,214,480+i*124,376,120)
    put('title-board',800,513,738,182)
    put('panel',637,821,423,336)
    put('panel-small',1018,731,319,215)
    put('bubble',1018,921,319,155)
    put('tab',1304,488,214,88)
    put('tab-on',1526,488,214,88)
    for i,key in enumerate(('field-input','toast','name-ground','bar-ground','bar-fill')):
        put(key,1415,[600,709,814,910,975][i],425,92)
    put('score-red',1890,496,357,137)
    put('score-teal',1890,645,357,137)
    put('clock-board',1890,782,243,115)
    for i,key in enumerate(('crosshair','hit-direction','team-arrow','snowball-slot-empty','snowball-slot')):
        put(key,1690+97*i,936,95,97)
    draw.rectangle((0,1065,2160,1398),fill='#f8e7ce')
    for i,k in enumerate('throw throw-big knead dodge slide stick-ground stick-knob'.split()):
        put('pad-'+k,122+212*i,1232,206,206)
    put('throw-power',1692,1232,382,290)
    put('pattern-knit',2015,1232,243,243)
    for i,name in enumerate(ICON_NAMES):
        row,col=divmod(i,10)
        y=1398+row*170
        draw.rectangle((col*216,y,(col+1)*216,y+170),fill=['#fff2de','#e9e1e6'][(row+col)%2])
        put(name,86+col*216,y+85,137,137)
        put(name,181+col*216,y+85,32,32)
    board.save(OUT/'sheet.jpg',quality=96,subsampling=0)


def portraits():
    """Extract preview-only stand-ins from the supplied painted lineup."""
    src=Image.open('refs/lineup.png').convert('RGB')
    # Splits between the touching silhouettes on the artist's original sheet.
    boundaries=[
        [(0,100),(0,541)],
        [(181,115),(181,238),(184,260),(195,294),(195,336),(170,363),(195,407),(204,510),(202,541)],
        [(400,112),(401,248),(393,272),(381,316),(394,343),(408,367),(390,409),(393,522),(393,541)],
        [(574,130),(571,246),(590,287),(600,317),(582,353),(557,369),(570,405),(568,440),(570,522),(570,541)],
        [(780,100),(780,341),(804,382),(793,415),(791,462),(788,541)],
        [(933,120),(916,279),(934,354),(942,387),(946,459),(943,541)],
        [(1079,102),(1076,343),(1087,389),(1084,438),(1091,541)],
        [(1244,124),(1230,246),(1266,303),(1252,338),(1318,348),(1303,419),(1307,456),(1283,533),(1283,541)],
        [(1468,102),(1456,247),(1456,279),(1431,291),(1432,364),(1451,440),(1450,492),(1444,541)],
        [(1610,110),(1611,276),(1601,314),(1609,377),(1595,414),(1599,476),(1620,541)]]
    feet=[(60,121,179),(216,297,381),(408,484,562),(588,681,776),(806,868,929),
          (951,1017,1085),(1117,1172,1227),(1309,1370,1434),(1479,1540,1596)]
    for (a,b),(left,gap,right) in zip(zip(boundaries,boundaries[1:]),feet):
        l=min(x for x,y in a)
        r=max(x for x,y in b)
        mask=Image.new('L',src.size)
        ImageDraw.Draw(mask).polygon(a+b[::-1],fill=255)
        box=l,115,r,540
        im=src.crop(box)
        rgb=np.array(im,dtype='float32')
        delta=np.linalg.norm(rgb-[255,240,218],axis=2)
        alpha=np.clip((delta-13)/30,0,1)
        # Suppress the violet contact shadow at the baseline.
        alpha[-17:]*=np.clip((rgb[-17:,:,0]-rgb[-17:,:,2]+15)/48,0,1)
        for x1,x2 in [(left-l,gap-l),(gap-l,right-l)]:
            # Round off the silhouetted toes where they rest in the snow.
            yy,xx=np.mgrid[0:17,0:x2-x1]
            toe=(((xx-(x2-x1)*.5)/((x2-x1)*.51))**2+((yy+1)/16)**2)
            alpha[-17:,x1:x2]*=np.clip((1-toe)*9,0,1)
        alpha[-17:,:left-l]=0
        alpha[-17:,right-l:]=0
        alpha[-17:,gap-3-l:gap+2-l]=0
        alpha*=np.array(mask.crop(box))/255
        matte=Image.fromarray((alpha*255).astype('uint8')).filter(ImageFilter.MedianFilter(3))
        # Keep only the connected silhouette. This removes neighbours' tufts.
        core = matte.point(lambda z: 255 if z>82 else 0).filter(ImageFilter.MinFilter(5))
        ImageDraw.floodfill(core, ((gap-l),220), 128)
        core = core.point(lambda z: 255 if z==128 else 0).filter(ImageFilter.MaxFilter(5))
        matte=Image.fromarray(np.minimum(np.array(matte),np.array(core)))
        matte=matte.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(11)).filter(ImageFilter.GaussianBlur(.8))
        im.putalpha(matte)
        yield im.crop(matte.point(lambda z:255 if z>95 else 0).getbbox())


def portrait_data(im):
    b=io.BytesIO()
    im.save(b,format='WEBP',quality=94,method=5)
    return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode('ascii')


def main():
    trim()
    hud()
    icons()
    controls()
    worlds()
    assert len(items) == 76 and len(ICON_NAMES) == 40
    assert sum(bool(info['margins']) for info in items.values()) == 15
    assert all(previews[k].size==(192,192) for k in ICON_NAMES)
    for name,im in previews.items():
        if name.startswith('pad-'):
            assert im.size==(320,320)
        if im.mode=='RGBA':
            px=np.asarray(im)
            assert (px[px[...,3]==0,:3].max(axis=1)>0).all(),name
        else:
            assert im.mode=='RGB' and (name.startswith('back-') or name=='pattern-knit')
    film=np.asarray(previews['throw-power']).reshape(3,256,4,256,4).transpose(0,2,1,3,4).reshape(12,256,256,4)
    assert np.all(film[...,3]==film[0,:,:,3])
    assert not film[:,:6,:,3].any() and not film[:,-6:,:,3].any()
    assert not film[:,:,:6,3].any() and not film[:,:,-6:,3].any()
    gold=((film[...,0]>film[...,2]) & (film[...,3]>127)).sum(axis=(1,2))
    assert (np.diff(gold)>0).all()
    sheet()
    kit = dict(scale=2,alpha='straight',marginOrder=['left','top','right','bottom'],
               marginUnit='source pixel',assets=list(items.values()))
    (OUT/'kit.json').write_text(json.dumps(kit,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    cast = [portrait_data(im) for im in portraits()]
    page = Path('preview.tpl.html').read_text(encoding='utf-8').replace('/*CAST*/',json.dumps(cast))
    (OUT/'preview.html').write_text(page,encoding='utf-8')
    (OUT/'notes.md').write_text(Path('notes.md').read_text(encoding='utf-8'),encoding='utf-8')
    print(f"{len(items)} pieces built in {OUT.resolve()}")


if __name__=='__main__':
    main()
