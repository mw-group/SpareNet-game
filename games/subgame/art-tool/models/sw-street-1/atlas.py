"""Resample the four painted plates onto a padded trim sheet. Coordinates from top left."""
from PIL import Image, ImageOps,ImageFilter
import numpy as np,json
from pathlib import Path
paint={k:Image.open('paint/'+k+'.png').convert('RGB') for k in ['wood','paper','fibre','metal']}
def pic(a):return Image.fromarray(np.uint8(np.clip(a,0,255)))
def arr(p):return np.float32(p)
def scale(p,w,h):return p.resize((w,h),Image.Resampling.LANCZOS)
def colors(p,level=None,c=1,s=.46):
    a=arr(p)
    k=a.mean(2,keepdims=True)
    return pic((k-k.mean())*c+(k.mean() if level is None else level)+(a-k)*s)
def plate(k,r,*arg):
    return colors(paint[k].crop(r),*arg)
def wet(p,z=.13,weight=.32,top=True):
    a=arr(p); y,x=np.mgrid[0:a.shape[0],0:a.shape[1]]
    d=np.minimum(y/(p.height-1),1-y/(p.height-1)) if top else 1-y/(p.height-1)
    return pic(a*(1-weight*np.exp(-d/z))[:,:,None])
def wrap(p,b=20):
    a=arr(p)
    x=np.linspace(0,1,b)[:,None,None]
    m=(a[:1]+a[-1:])*.5
    a[:b]=m*(1-x)+a[:b]*x
    a[-b:]=m*x+a[-b:]*(1-x)
    return pic(a)
tex=Image.new('RGB',(1024,1024),(70,66,62))
uv={}
def add(tag,x,y,w,h,p):
    p=scale(p,w,h)
    tex.paste(pic(np.pad(arr(p),((6,6),(6,6),(0,0)),mode='edge')),(x-6,y-6))
    uv[tag]=[x,y,w,h]
    return p
t0=plate('wood',(1,0,105,1254))
t1=plate('wood',(108,0,205,1254))
t2=plate('wood',(208,0,311,1254))
bare=plate('fibre',(940,2,1250,1253))
# vertical structural strips; ends of stacking timbers share the same brush load
for name,x,im,mean in [('oak',6,t0,76),('post',82,t2,71),('side',158,t0,50),('ash',234,t1,97)]:
    a=colors(im,mean,.79 if mean>60 else .49,.78)
    a=scale(a,64,596)
    a=wrap(wet(a,.067,.29),16)
    add(name,x,422,64,596,a)
add('plain',310,422,96,596,colors(bare,126,.96,.97))
# repeat complete lays of rope, sampling two half-turns around the column
r=scale(plate('fibre',(6,62,206,1219),144,1,.73),46,298)
r=arr(wrap(r,8))
a=np.concatenate([r,r],axis=0)
b=np.concatenate([a,a],axis=1)
add('rope',418,422,104,596,pic(b))
# stone, metal, cloth
flags=plate('metal',(0,0,1254,526),135,.92,.31)
add('slate',534,502,484,160,flags)
add('lip',534,674,484,29,colors(flags.crop((0,2,1254,114)),96,.9,.75))
add('cloth',534,824,219,194,plate('fibre',(219,6,925,1242),184,1,.8))
add('lead',765,793,253,78,plate('metal',(0,877,1254,1254),125,1.16,.32))
add('brass',765,883,253,79,plate('metal',(0,664,1254,872),137,1,.7))
iron=plate('metal',(0,527,1254,661),59,.96,.62)
add('iron',782,397,236,38,iron)
add('rivet',782,447,114,43,iron.crop((446,0,807,134)))
add('soot',908,447,110,43,plate('wood',(711,827,921,1207),31,.38,.32))
stone=colors(flags.crop((530,8,735,230)),161,.78,.6)
add('step',765,974,253,44,stone)
def rot(a):return a.transpose(Image.Transpose.ROTATE_90)
def put(p,r,a):
    x,y,X,Y=r
    p.paste(scale(a,X-x,Y-y),(x,y))
def shade(p,t,b,l,r):
    x,y=np.meshgrid(np.arange(p.width),np.arange(p.height))
    u=np.maximum(np.exp(-x/l),np.exp(-(p.width-1-x)/r))
    v=np.maximum(np.exp(-y/t),np.exp(-(p.height-1-y)/b))
    return pic(arr(p)*(1-.47*np.maximum(u,v))[:,:,None])
def patch(p,r):
    w,h=p.size
    return tuple(round(a*n) for a,n in zip(r,[w,h,w,h]))
def door(new):
    p=Image.new('RGB',(252,404))
    for x,k in ((0,t2),(210,t0)):
        put(p,(x,37,x+42,391),wet(colors(k,79,1),.09,.39))
    a=colors(rot(t1.crop((0,50,97,1225))),86,.8,.82)
    put(p,(0,0,252,37),wet(a,.09,.42))
    plank=plate('wood',(628,0,940,1254) if new else (314,0,626,1254),44 if new else 174,.30 if new else 1,.34)
    if new:
        # retain full pull relief against quiet paint
        bolt=plate('wood',(879,466,939,665),40,1.03,.64)
        mask=Image.new('L',(60,199))
        mask.paste(255,(7,19,53,181))
        plank.paste(bolt,(251,466),mask.filter(ImageFilter.GaussianBlur(5)))
    q=shade(scale(plank,168,354),18,9,6,5)
    p.paste(q,(42,37))
    put(p,(0,391,252,404),colors(stone,159 if new else 132,.65 if new else 1.2))
    add('new' if new else 'old',270 if new else 6,6,252,404,p)
for f in [False,True]:door(f)
shut=plate('wood',(944,0,1252,1254),76,.9,.55)
def window(i):
    p=Image.new('RGB',(236,236))
    put(p,(0,0,236,24),colors(plate('paper',(7,1,877,50)),82,1.28))
    put(p,(0,212,236,236),colors(plate('paper',(8,832,877,885)),87,1.18))
    put(p,(0,24,30,212),wet(plate('paper',(7,48,67,829),79,1.32)))
    put(p,(206,24,236,212),wet(plate('paper',(819,48,879,829),79,1.32)))
    u=887*i
    if i==2:q=shade(scale(shut,176,188),9,6,4,5)
    else:
        q=plate('paper',(u+68,69,u+819,816),None,1,.32)
        a=arr(q)
        m=a.mean(2,keepdims=True)
        a=a-3+np.minimum(10,np.maximum(0,(130-m)*.15))
        q=shade(scale(pic(a),176,188),3.7,2,2,2)
    p.paste(q,(30,24))
    add(['lit','head','dark'][i],534+248*(i%2),6+248*(i//2),236,236,p)
for i in range(3):window(i)
p=Image.new('RGB',(236,131),(32,30,28))
put(p,(0,0,236,19),wet(colors(rot(t1),80,.94)))
for x,k in ((0,t0),(210,t2)):put(p,(x,19,x+26,107),wet(colors(k,82,.88)))
put(p,(26,19,210,47),shade(scale(shut.crop((0,40,308,401)),184,28),5,1,2,2))
put(p,(26,47,210,107),plate('wood',(745,780,915,1207),30,.25,.31))
put(p,(0,107,236,131),wet(colors(rot(bare),93,1.07),.09,.3,False))
add('shop',782,254,236,131,p)
# Distance bakes. The lower step faces reuse the identical two paint runs on the near treads.
def copy(k,x0,y0,x1,y1):
    x,y,w,h=uv[k]
    return tex.crop((x+round(x0*w),y+round(y0*h),x+round(x1*w),y+round(y1*h)))
stairs=Image.new('RGB',(219,97))
for box,k,begin in [((0,0,219,27),'oak',.045),((0,48,219,75),'post',.25)]:
    put(stairs,box,rot(copy(k,.12,begin,.51,begin+.49)))
for y in [27,75]:
    put(stairs,(0,y,219,y+16),rot(copy('side',.12,.31,.57,.8)))
    put(stairs,(0,y+16,219,y+22),rot(copy('plain',.11,.16,.38,.62)))
add('risers',534,715,219,97,stairs)
# Minified iron relief: same coordinates on both tiers. Negative space goes to
# the local value of the backing wall for the solid distant proxy.
from PIL import ImageDraw
for idx,(l,r,a,b) in enumerate([(0,.145,.345,.49),(0,0,.406,.406)]):
    h=(a+b)/2
    loop=[(.083,a+.022),(.222,h+.022),(.222,.60),(.278,.60),(.278,h+.022),(.417,b+.022),
          (.5,r+.071),(.452,r),(.336,r),(.288,r+.071),(.36,b-.022),(.14,a-.022),(.212,l+.071),(.164,l),(.048,l),(0,l+.071)]
    holes=[[(x-.06,z+.071),(x+.06,z+.071),(x,t-.079)] for x,z,t in [(.106,l,a),(.394,r,b)]]
    def px(points):return [(round(x*480),round((.6-y)*480)) for x,y in points]
    metal=scale(colors(iron.crop((275,0,547,129)),50,.67),(240),(288))
    for x,z in [(0,l),(.288,r)]:
        y=round((.6-z-.071)*480)
        metal.paste(scale(iron.crop((720,0,996,134)),102,35),(round(x*480),y))
    for x,z in [(.25,.547),(.25,h),(.109,a),(.391,b)]:
        stud=scale(iron.crop((148,556-527,214,623-527)),21,21)
        metal.paste(stud,(round(480*x)-10,round((.6-z)*480)-10))
    mask=Image.new('L',metal.size)
    draw=ImageDraw.Draw(mask);draw.polygon(px(loop),255)
    for hole in holes:draw.polygon(px(hole),0)
    bg=scale(colors(Image.open('refs/ground-plaster.jpg').crop((583,420,813,696)),140,.65),*metal.size)
    bg.paste(metal,(0,0),mask.filter(ImageFilter.MaxFilter(5)))
    add(['weigh','even'][idx],765+68*idx,715,56,66,bg)
add('nail',901,715,117,66,iron.crop((85,1,277,130)))
# Matte scenery reference for the presentation only.
flags=ImageOps.colorize(paint['metal'].crop((0,0,1254,526)).convert('L').point(lambda k:107+.359*k),(5,3,2),(255,253,249))
flags.save('tmp/flags.jpg',quality=96)
Path('trim.json').write_text(json.dumps(uv,indent=1))
tex.save('trim.jpg',quality=96,subsampling=0,optimize=True)
