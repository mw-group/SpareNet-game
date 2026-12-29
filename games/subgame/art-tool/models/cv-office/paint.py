"""Build the shared enamel, metalwork and equipment trim sheet. Runs in the host Python."""
from PIL import Image,ImageDraw,ImageFilter,ImageOps,ImageEnhance,ImageFont
import numpy as np, math, random,json
random.seed(20)
rng=np.random.default_rng(101)
src=Image.open('surfaces.png').convert("RGB")
atlas=Image.new("RGB",(1024,1024),(64,67,59))
rects={}
def put(name,x,y,im):
    w,h=im.size
    assert x+w<=1024 and y+h<=1024
    for _,(a,b,c,d) in rects.items():
        assert a>=x+w+8 or b>=y+h+8 or x>=a+c+8 or y>=b+d+8,(name,_)
    rects[name]=(x,y,w,h)
    atlas.paste(Image.fromarray(np.pad(np.asarray(im),((5,5),(5,5),(0,0)),mode='edge')),(x-5,y-5))
def pix(a):
    return Image.fromarray(np.uint8(np.clip(a,0,255)))
def tile(i,w,h,crop=(0,0,1,1),tint=(1,1,1)):
    a,b,c,d=crop
    x,y=i%4*313.5,i//4*313.5
    p=src.crop((round(x+3+a*307),round(y+3+b*307),round(x+3+c*307),round(y+3+d*307)))
    return pix(np.asarray(p.resize((w,h),Image.Resampling.LANCZOS)).astype(float)*tint)
def field(w,h,f):
    y,x=np.mgrid[0:h,0:w]
    return f(x/(w-1),y/(h-1))[:,:,None]
def shade(im,f):
    return pix(np.asarray(im)*field(*im.size,f))
def glow(x,r):
    return np.exp(-np.square(x/r))
def noise(w,h,n):
    return np.array(Image.fromarray(rng.standard_normal((max(2,h//n),max(2,w//n))).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
def grain(im,p=3):
    w,h=im.size
    return pix(np.asarray(im)+((noise(w,h,1)+noise(w,h,4)*.6+noise(w,h,14)*.7)*p)[:,:,None])
def enamel(w,h,i=0,edge=True,top=True,tint=None):
    c=tint or ((.80,.88,.875) if i==0 else (.93,.96,.91))
    im=tile(i,w,h,(0,0,.94,.93),c)
    y,x=np.mgrid[0:h,0:w]
    d=x*0+np.minimum(x if edge else w,y if top else h)
    an=noise(w,h,1)+noise(w,h,5)*.65+noise(w,h,12)*.55
    f=1.035-.34*np.exp(-d/25)-.20*np.exp(-d/5)+.5*glow(d-1.8,.81)-.05*glow(d-4,1.2)
    m=an+.5*noise(w,h,2)-np.log(1+d*.48)*.98
    arr=np.asarray(im)*f[:,:,None]
    for level,tone in [(1.1,[176,158,124]),(1.44,[66,42,27]),(2.15,[121,63,29]),(2.71,[187,138,82])]:
        sel=m>level
        arr[sel]=np.array(tone)+an[sel,None]*6
    return grain(pix(arr),2.3)
def panel(im,k=.34):
    return shade(im,lambda x,y:1.07-.12*y-k*np.exp(-np.minimum.reduce([x,1-x,y,1-y])*16))
def screw(im,x,y,r=3):
    d=ImageDraw.Draw(im)
    d.ellipse((x-r-1,y-r-1,x+r+1,y+r+2),(32,30,24))
    d.ellipse((x-r,y-r,x+r,y+r),(127,117,103))
    d.arc((x-r,y-r,x+r,y+r),175,345,(246,221,184),1)
    d.line((x-1,y+1,x+1,y-1),(34,29,24),1)
def strip(i,w,h,m, tint=(1,1,1),crop=(0,0,1,1)):
    g=tile(i,w,h,crop,tint)
    return grain(shade(g,lambda x,y:np.interp(y,np.linspace(0,1,len(m)),m)),1.6)
def border(im):
    d=ImageDraw.Draw(im);w,h=im.size
    d.rectangle((0,0,w-1,h-1),outline=(30,31,26),width=2)
    d.line((2,h-3,2,2,w-3,2),(170,173,147),1)
    return im
# Staggered tiling surfaces. The first two edges carry the industrial seam.
im=enamel(246,246)
im=shade(im,lambda x,y:1.06-.14*glow(x,.29))
screw(im,10,11,2);put('sea',5,5,im)
im=tile(1,206,206,(.03,.08,.59,.94),(.95,1,1.03))
# Suppress the isolated bright handling marks that would repeat across a worktop.
blur=np.asarray(im.filter(ImageFilter.GaussianBlur(4))).astype(float)
im=pix(np.asarray(im)-np.maximum(blur-59,0)*.85)
im=shade(im,lambda x,y:1.23-.31*np.exp(-np.minimum(x,y)*25)+.25*glow(np.minimum(x,y)-.007,.005))
put('top',261,5,im)
put('rim',261,221,strip(3,206,30,[.47,1.55,1.22,.92,.85,.77,.6,.32,.55,.16]))
put('bone',477,5,enamel(206,206,2))
put('grill',477,221,strip(13,206,30,[.35,1.4,.29,.5]*5))
im=panel(tile(5,238,162,(.035,.07,.962,.95),(.9,.99,.99)))
put('file',693,5,border(im))
im=enamel(78,74)
d=ImageDraw.Draw(im)
d.rounded_rectangle((4,4,73,69),8,(42,42,35),(173,172,149),2)
d.rounded_rectangle((8,8,69,62),6,(23,22,17),(79,72,56))
im.paste(tile(5,66,27,(.225,.63,.79,.80)),(6,37))
im.paste(tile(5,19,20,(.81,.53,.92,.66)),(30,13))
put('latch',693,177,grain(im,1.5))
# Auxiliary oscilloscope trace
aux=tile(1,150,74,tint=(.72,1.04,.85))
aux=Image.blend(Image.new('RGB',aux.size,(50,64,55)),aux,.16)
d=ImageDraw.Draw(aux)
for j in range(4):
    d.line([(x,32+j*4+math.sin(x*.14+j*.3)*21*math.exp(-((x-67)/52)**2)) for x in range(5,142)],(174-18*j,166-12*j,142-8*j))
for j in range(7):
    d.line((11+j*20,55,11+j*20,61),(135,131,117))
d.line((6,58,143,58),(130,125,115))
put('trace',781,177,grain(aux,3))
im=tile(0,78,246,tint=(.7,.77,.79))
im=shade(im,lambda x,y:(.82+.39*y+.25*glow(x-.05,.025)-.19*glow(x-.5,.33)))
put('shade',941,5,im)
# Drawer, ventilation and instrument faces
im=panel(tile(4,222,133,(.01,.045,.985,.95),(.84,.924,.93)),.18)
put('vent',5,261,im)
im=enamel(222,100,edge=False,top=False)
im=panel(im,.48)
# real cast pulls attach over this contact shadow
im=shade(im,lambda x,y:1-.70*glow(y-.51,.16)*np.exp(-((x-.5)/.182)**8)-.22*glow(y-.66,.25)*glow(x-.5,.27))
put('drawer',5,404,border(im))
put('reel',237,261,tile(6,246,246,(.001,.001,.998,.999)))
im=tile(7,246,128)
put('control',493,261,im)
im=tile(13,246,108,(.1,.1,.94,.89),(.76,.77,.735))
d=ImageDraw.Draw(im)
for a in [19,162]:
    for i,col in enumerate([(11,11,10),(149,111,80),(82,62,48)]):
        d.line([(a-16,2+i),(a+4,70+i),(a+58,86+i),(122,85+i)],col,2)
    for cx,cy,r in [(a+4,68,14),(a+55,81,11)]:
        d.ellipse((cx-r-3,cy-r,cx+r+3,cy+r+8),(16,13,10))
        im.paste(tile(6,2*r,2*r,(.362,.36,.64,.65)),(cx-r,cy-r),
                 Image.fromarray(np.uint8(field(r*2,r*2,lambda x,y:(x-.5)**2+(y-.5)**2<.25)[:,:,0])*235))
for x in [95,142]:
    d.rectangle((x-2,3,x+11,62),(18,16,13))
    im.paste(tile(3,6,59,tint=(.75,.73,.66)),(x,1))
    screw(im,x+3,7)
im.paste(strip(3,38,23,[.32,.98,1.29,.86,.61,.27]),(104,70))
put('tape',493,399,im)
put('crt',749,261,tile(9,221,181))
im=tile(7,221,55,(0,.69,.65,.991))
im.paste(tile(7,70,55,(0,.68,.36,.997)),(49,0))
im.paste(tile(7,49,55,(.045,.20,.20,.404)),(0,0))
im.paste(tile(7,102,55,(.66,.404,.999,.683)),(119,0))
put('knob',749,452,im)
im=tile(0,39,246,tint=(1.73,1.10,.31))
im=shade(im,lambda x,y:.94+.12*glow(x-.065,.03)-.32*glow(x-.93,.055))
put('ochre',980,261,grain(im,11))
# Cyclic wire pitch in the sash. The repeat in the quiet band extends the pane.
im=tile(8,246,221,(.015,.016,.99,.96),(.87,.96,1.04))
yy,xx=np.mgrid[:221,:246]
under=np.asarray(im.filter(ImageFilter.GaussianBlur(1.18))).astype(float)
fraction=np.clip((yy-101)/22,0,1)[:,:,None]
dust=noise(246,221,8)*3+noise(246,221,39)*5+noise(246,221,2)*2
frost=np.stack([np.full_like(xx,53),np.full_like(xx,67),np.full_like(xx,62)],axis=2)+dust[:,:,None]
tube=glow(yy-18,2.6)*np.exp(-((xx-123)/86)**12)+.33*glow(yy-18,10)*glow(xx-123,96)
frost+=tube[:,:,None]*np.array([150,166,136])
texture=under*fraction+frost*(1-fraction)
for a in [-1,1]:
    t=(xx*7/245+a*yy/32+.5)%1-.5
    texture+=(glow(t,.019)*43-glow(t-.035,.021)*23)[:,:,None]
im=grain(pix(texture),2.4)
put('glass',5,517,im)
put('edge',5,748,strip(0,246,19,[.63,1.55,1.04,.91,.66,.42],(.87,.97,.97)))
# Render hand chalk onto a common slate with a worn edge to the strokes
sl=tile(1,246,246,(.015,.01,.58,.95),(.64,.90,.81))
blur=np.asarray(sl.filter(ImageFilter.GaussianBlur(4))).astype(float)
sl=pix(np.asarray(sl)-np.maximum(blur-[37,47,38],0)*.98)
sl=grain(Image.blend(sl,sl.filter(ImageFilter.GaussianBlur(2)),.41),2)
sl=shade(sl,lambda x,y:1.10-.15*y+.07*glow(y-.84,.018))
fade=field(246,246,lambda x,y:np.minimum.reduce([x,1-x,y,1-y,.5*abs(x-.5)])/.17).clip(0,1)
sl=pix(np.asarray(sl)*(.57*fade+.15)+np.array([50,64,55])*(.85-.57*fade))
im=tile(10,246,246,(.009,.01,.995,.989))
pic=im.copy()
im.paste(pic.crop((0,0,143,246)).resize((123,246)),(0,0))
im.paste(pic.crop((143,0,246,246)).resize((123,246)),(123,0))
alpha=np.clip((np.asarray(im).mean(axis=2)-68)/50,0,1)[:,:,None]
im=pix(np.asarray(im)*1.38+10)
im=pix(np.asarray(sl)*(1-alpha)+np.asarray(im)*alpha)
d=ImageDraw.Draw(im)
for v in [10,15,21,27,34,40,47]:
    d.line((148,101+v,184+random.randrange(28),101+v+random.randrange(-2,3)),(135,143,121))
for x in range(18,117,9):d.line((x,217,x,220),(146,148,117))
for x in range(8):
    d.line((76,19+x*5,90+random.randrange(26),19+x*5),(132,133,105))
for i in range(12):
    x=random.randint(8,229);y=random.choice([10,119,232])
    d.line((x,y,x+6,y+1),(154,153,136))
put('diagram',261,517,im)
put('slate',517,517,sl)
im=tile(11,246,246,tint=(.91,1.09,1.05))
im=shade(im,lambda x,y:1.09-.47*np.exp(-np.minimum.reduce([x,y,1-x,1-y])*18))
d=ImageDraw.Draw(im)
d.rounded_rectangle((4,4,241,241),19,outline=(151,149,111),width=1)
d.rounded_rectangle((6,6,239,239),18,outline=(22,26,19),width=2)
put('vinyl',773,517,im)
# Fire bottle, label stencils without letters
im=tile(12,246,204,tint=(1,.91,.75))
d=ImageDraw.Draw(im)
d.rectangle((77,38,169,154),(39,33,26))
im.paste(tile(2,89,112),(79,40))
d.rectangle((82,44,164,68),(148,29,13))
d.rectangle((85,48,92,64),(210,184,139))
d.rectangle((95,48,98,64),(210,184,139))
for j in range(3):
    x=96+27*j
    d.ellipse((x-10,75,x+10,95),(44,42,35))
    d.polygon([(x-5,87),(x+2,78),(x+1,84),(x+6,84),(x-3,93),(x-2,87)],(199,170,111))
    for k in range(8):
        d.line((x-10,101+k*3,x+random.randint(4,10),101+k*3),(86,68,54))
d.rectangle((83,131,163,147),(51,47,38))
for x in [92,110,131,152]:d.rectangle((x,136,x+4,142),(173,128,44))
im=shade(im,lambda x,y:(.47+.59*glow(x-.46,.26)+.32*glow(x-.32,.026)+.27*glow(x-.74,.045))*(1.1-.36*y-.26*glow(y-1,.09)))
put('red',5,777,grain(im,2.7))
put('redrim',5,991,shade(tile(12,246,28),lambda x,y:(.78+.14*glow(x-.46,.26)+.05*glow(x-.33,.04)+.05*glow(x-.74,.061))*
np.interp(y,[0,.12,.25,.45,.77,.91,1],[.45,.86,1.10,.93,.59,.44,.36])))
put('iron',261,773,panel(tile(13,164,145,tint=(.77,.81,.80)),.175))
put('nickel',434,773,shade(tile(3,73,144),lambda x,y:.33+.42*x+.86*glow(x-.24,.095)+.47*glow(x-.79,.08)))
put('steel',261,927,strip(3,246,42,[.27,.52,.92,1.45,1.08,.75,.39,.35,.62,.87,.52,.19]))
put('rubber',261,979,strip(13,246,40,[.37,1.31,.89,.54,.39,.66,.2],(.72,.79,.8),(.1,.2,.9,.75)))
im=tile(15,166,168,tint=(.92,.93,.91))
put('pot',517,773,shade(im,lambda x,y:(1.16-.42*y-.38*glow(y-1,.09))*(.92+.05*glow(x-.53,.35))))
im=tile(13,70,70)
put('soil',693,773,grain(shade(im,lambda x,y:.51+.52*glow(x-.47,.35)*glow(y-.5,.35)),12))
im=tile(3,70,88,tint=(.8,.75,.64))
y,x=np.mgrid[:88,:70]
r=np.sqrt(((x-34.5)/34)**2+((y-43)/43)**2)
im=pix(np.asarray(im)*np.interp(r,[0,.19,.21,.28,.31,.5,.57,.75,.83,.92,1],[.55,1.51,.23,.32,1.08,.55,.34,.43,.69,.39,.25])[:,:,None])
put('hub',693,853,im)
im=tile(15,246,68,(0,.43,1,.79),(.74,.85,.66))
im=shade(im,lambda x,y:(.83+.22*np.sin(x*3.14)**.65)*(.63+.48*y+.83*glow(y,.029)-.29*glow(y-.066,.025)+.13*np.sin(63*y+.6*x)))
d=ImageDraw.Draw(im)
for i in range(90):
    x=random.randint(0,225)
    y=random.randrange(35,67)
    d.line((x,0,x+random.randint(31,52),y),random.choice([(115,83,46),(85,62,39),(155,117,69)]))
put('leaf',517,951,grain(im,5))
im=tile(13,246,141)
for y in range(-3,149,11):
    x=random.randint(5,183)
    d=ImageDraw.Draw(im)
    c=random.choice([(145,87,48),(166,140,85),(177,159,117),(107,118,102),(199,170,111)])
    d.rectangle((0,y+1,245,y+9),c)
    d.rounded_rectangle((x,y-6,x+44,y+8),2,c,(50,43,32))
    d.line((x+3,y-3,x+39,y-3),(213,203,171),2)
    d.line((2,y+5,243,y+5),(220,205,162))
    d.line((2,y+7,243,y+7),(115,86,63))
put('paper',773,773,panel(grain(im,5),.68))
im=tile(3,129,95,(.01,.1,.71,.89),(.79,.86,.81))
im=shade(im,lambda x,y:1-.44*np.exp(-np.minimum.reduce([x,1-x,y,1-y])*14))
d=ImageDraw.Draw(im)
for r,c in [(15,(74,68,55)),(13,(193,192,175)),(11,(38,37,31)),(9,(106,99,79))]:
    d.ellipse((64-r,47-r,64+r,47+r),c)
for a in range(6):
    x=64+6*math.cos(a*math.pi/3);y=47+6*math.sin(a*math.pi/3)
    d.ellipse((x-2,y-2,x+2,y+2),(22,21,18))
put('drain',773,924,im)
im=tile(13,107,42,(.15,.24,.76,.82),(.72,.88,.83))
put('void',912,924,shade(im,lambda x,y:.31+.29*y+.22*glow(x-.4,.42)))
im=tile(2,43,43)
d=ImageDraw.Draw(im)
d.ellipse((0,0,42,42),outline=(43,35,23),width=3)
d.arc((4,4,38,38),139,400,(162,34,17),5)
d.arc((4,4,38,38),228,305,(38,93,69),5)
d.line((25,29,17,8),(31,29,24),2)
d.ellipse((18,18,24,24),(30,28,23))
put('gauge',912,976,im)
atlas.save('enamel.jpg',quality=97,subsampling=0,optimize=True)
json.dump(rects,open('tiles.json','w'))
