"""Pack painted source swatches, apply contact shading, extrude borders and bake the two LODs."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np, json,os,sys
from math import *
from pathlib import Path
art={f.stem:Image.open(f).convert('RGB') for f in Path('art').glob('*.png')}
atlas=Image.new('RGB',(1024,1024),(88,45,35))
regions={}
def sat(a,f):
    return a*f+a.mean(axis=2,keepdims=True)*(1-f)
def put(name,x,y,w,h,source,box=None,grade=None):
    for n,(a,b,c,d) in regions.items():
        assert x>=a+c+10 or x+w+10<=a or y>=b+d+10 or y+h+10<=b, (name,n)
    assert x+w<=1019 and y+h<=1019
    regions[name]=x,y,w,h
    im=art[source] if isinstance(source,str) else source
    if box:
        if len(box)==4:im=im.crop(box)
        else:im=im.transform((w*3,h*3),Image.Transform.QUAD,box,Image.Resampling.BICUBIC)
    a=np.asarray(im.resize((w,h),Image.Resampling.LANCZOS),float)
    Y,X=np.mgrid[0:h,0:w]
    if grade:a=grade(a,X/(w-1),Y/(h-1))
    a=np.pad(a.clip(0,255).astype('uint8'),((5,5),(5,5),(0,0)),mode='edge')
    atlas.paste(Image.fromarray(a),(x-5,y-5))
def gain(a,f):
    return (a-[27,10,25])*np.array(f)[...,None]+[27,10,25]
def rim(a,x,y,amt=.25):
    return gain(a,1-amt*(np.exp(-x*18)+np.exp((x-1)*18)+np.exp(-y*18)+np.exp((y-1)*18))+.05*(1-y-x))
def hill(a,x,y):
    r=np.hypot(x-.5,y-.5)*2
    oc=1.04-.035*r-.05*(y+x-.95)-.285*r**5-.26*r**17
    if Path('tmp/shadows.json').exists():
        mask=Image.new('L',(430,430));dr=ImageDraw.Draw(mask)
        from PIL import ImageFilter
        for quad in json.load(open('tmp/shadows.json')):
            dr.polygon([(u*430+2,430-v*430+3) for u,v in quad],fill=255)
        oc*=1-.57*np.array(mask.filter(ImageFilter.GaussianBlur(5.5)))/255
    return gain(sat(a,.83)*[1.,1.05,1.13],oc.clip(.24,1.09))
put('hill',6,6,430,430,'drift',grade=hill)
put('slots',448,6,392,326,'cubbies',grade=lambda a,x,y:rim(sat(a,.88)*[1,1,1.06],x,y,.21))
put('post',852,6,48,326,'concept',(47,192,101,746))
put('side',912,6,106,326,'concept',(859,193,973,743))
def warp(s,x0,x1,top,btm):
    a=np.asarray(art[s])
    j,i=np.mgrid[0:160,x0:x1]
    y=lambda p:np.interp(i,*zip(*p))
    return Image.fromarray(a[(y(top)+(y(btm)-y(top))*j/159).astype(int),i])
base=warp('concept',44,701,[(44,752),(165,751),(373,738),(565,750),(700,755)],[(44,841),(360,827),(700,841)])
put('foot',448,344,300,40,base)
crest=warp('concept',47,691,[(47,113),(176,114),(191,91),(255,87),(282,67),(319,52),(371,42),(410,46),(462,65),(491,87),(553,90),(570,116),(690,111)],[(0,190),(705,190)])
# Use the intact side of the crown on both sides of the low cabinet
crest.paste(crest.crop((0,0,142,160)).transpose(Image.Transpose.FLIP_LEFT_RIGHT),(502,0))
put('crest',448,396,300,40,crest,grade=lambda a,x,y:sat(a,.9))
broken=warp('concept',548,697,[(548,101),(569,119),(582,116),(606,148),(637,154),(659,166),(692,168)],[(548,189),(697,189)])
put('break',760,344,90,40,broken)
put('rope',862,344,156,40,'bag',(57,1014,765,1094))
put('rail',760,396,258,40,'trims',(0,943,1254,1252),lambda a,x,y: sat(a,.83)*[1.04,1.13,1.18])
put('back',6,448,300,300,'concept',(1132,190,1671,749))
def desk(a,x,y):
    f=np.ones_like(x)
    for u,v,r,s in [(-.95,.3,.26,.189),(-.33,.3,.26,.199),(.29,.3,.26,.19),(.1,-.30,.22,.147),(.62,-.25,.105,.106),(.9,-.3,.11,.11),(1.15,.3,.21,.185)]:
        f-=.53*np.exp(-.74*(((x*3-1.517-u)/r)**2+((.63-y*1.3-v)/s)**2)**2)
    return gain(rim(sat(a,.78)*[1.14,1.26,1.36],x,y,.24),f)
put('desk',318,448,250,114,'trims',(0,994,1254,1211),desk)
put('bag',318,574,176,80,'bag',(0,1,1254,415),lambda a,x,y:rim(sat(a,.84),x,y,.34))

def wheel(a,x,y):
    x=x*2-1;y=y*2-1;r=np.hypot(x,y);s=np.arctan2(y,x)
    def tint(col,g):
        nonlocal a
        a=a+(np.array(col)-a)*np.clip(g,0,1)[...,None]
    tint([46,23,32],(r-.7)*32)
    tint([115,68,49],np.exp(-((r-.88)*22)**2)*(.58-.28*(y+x)))
    tint([195,124,63],np.exp(-((r-.675)*29)**2)*(.94-.29*(x+y)))
    tint([54,26,28],np.exp(-((r-.583)*22)**2))
    tint([69,32,28],(r<.36))
    tint([183,105,56],(r<.302))
    tint([240,188,111],np.exp(-((x+.09)**2+(y+.12)**2)*38)*1.5)
    return a
put('wheel',506,574,62,62,'trims',(354,1015,567,1194),wheel)
put('stud',506,648,62,74,'trims',(278,648,444,902),lambda a,x,y:sat(a,.78))
def flapa(a,x,y):
    wax=.65*np.exp(-.88*(((x-.516)/.148)**2+((y-.651)/.207)**2)**2)
    rose=.37*np.exp(-((x-.989)/.107)**2-((y-.08)/.15)**2)
    vine=.18*np.exp(-(x/.034)**2-(y/.146)**2)
    return gain(a,1-wax-rose-vine)
put('flap',580,448,246,158,'hero',(45,34,906,478),flapa)
put('address',580,618,246,158,'hero',(42,526,906,982))
put('wax',838,448,112,112,'hero',(987,19,1461,481))
put('rose',962,448,56,56,'hero',(975,501,1488,989))
put('ink',962,516,56,44,'trims',(88,41,681,267),lambda a,x,y:a*[.16,.24,.55]+[6,13,35])
put('letter',838,572,180,112,'mail',(255,335,318,547,635,454,566,251),lambda a,x,y:sat(a,.91)*[1.,1.04,1.1])
put('pack',318,666,120,56,'mail',(227,965,298,1143,584,1041,515,868),lambda a,x,y:sat(a,.87))
put('tie',450,666,44,56,'mail',(302,937,345,1077,418,1053,373,911))
put('brass',6,760,300,164,'trims',(0,0,1254,311),lambda a,x,y:gain(sat(a,.69)*[1.,1.02,1.02],.98-.17*y-.09*np.sin(y*8)))
put('glass',6,936,300,82,'trims',(0,315,1254,626),lambda a,x,y:sat(a,.82)*[.94,1.0,1.14])
put('grain',318,734,250,100,'trims',(0,997,1254,1206),lambda a,x,y:rim(sat(a,.8)*[1.08,1.19,1.23],x,y,.16))
put('hide',318,846,250,64,'trims',(0,630,1254,939),lambda a,x,y:sat(a,.88))
put('edges',318,922,250,40,'bag',(1,837,1251,1004),lambda a,x,y:gain(a,1.02-.42*y))
put('vine',318,974,250,44,'bag',(16,1128,1220,1210))
# Leave a single corner block for small ortho projections
def lod(n,x,y,w,h):
    path=Path('tmp/'+n+'.png')
    put(n,x,y,w,h,Image.open(path) if 'near' not in sys.argv and path.exists() else 'mail')
lod('dfront',580,793,210,224)
lod('dback',838,696,93,86)
lod('dside',943,696,31,86)
lod('dtop',986,696,32,86)
lod('dheap',802,794,216,224)
atlas.save('tmp/set.jpg',quality=97,subsampling=0,optimize=True)
Image.open('tmp/set.jpg').resize((512,512),Image.Resampling.LANCZOS).save('tmp/half.png')
json.dump(regions,open('tmp/regions.json','w'))
