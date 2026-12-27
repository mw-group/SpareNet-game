"""One ink atlas. Coordinates in the tailor's pattern. Values are sRGB grey."""
from surface import *
import math
from pathlib import Path
def pack(sizes):
    # rectangular best short-side fit with independent ten pixel gutters
    def attempt(scale,kind):
        rect=[(5,5,1014,1014)]
        result={}
        for n,(w,h) in sorted(sizes.items(),key=lambda p:-(max(p[1])**kind*min(p[1])**(1-kind))):
            w,h=[max(8,round(scale*t))+10 for t in (w,h)]
            pick=[]
            for x,y,a,b in rect:
                for u,v,t in ((w,h,False),(h,w,True)):
                    if u<=a and v<=b:pick.append((min(a-u,b-v),max(a-u,b-v),x,y,u,v,t))
            if not pick:return None
            _,_,x,y,w,h,t=min(pick);result[n]=(x,y,w-10,h-10,t)
            free=[]
            for u,l,a,b in rect:
                if x>=u+a or y>=l+b or x+w<=u or y+h<=l:free.append((u,l,a,b));continue
                if x>u:free.append((u,l,x-u,b))
                if y>l:free.append((u,l,a,y-l))
                if x+w<u+a:free.append((x+w,l,u+a-x-w,b))
                if y+h<l+b:free.append((u,y+h,a,l+b-y-h))
            rect=[(u,l,a,b) for u,l,a,b in set(free) if a>=15 and b>=15 and not any((u,l,a,b)!=(i,j,k,r) and i<=u and j<=l and i+k>=u+a and j+r>=l+b for i,j,k,r in free)]
        return result
    for sc in np.arange(.442,.28,-.002):
        for kind in [.55,.93,.32]:
            r=attempt(sc,kind)
            if r:
                print('Atlas',round(sc,4),round(sum(u*v for _,_,u,v,t in r.values())/1024**2,3))
                return r
def uv(m,boxes):
    result=[]
    for n,q in zip(m.reg,m.uv):
        x,y,w,h,t=boxes[n]
        if t:q=q[:,::-1]
        result.append((q*[w,h]+[x,y])/1024)
    return np.array(result)
tau=2*np.pi
def S(x):return np.sin(tau*x)
def K(x):return np.cos(tau*x)
def satf(x):return np.clip(x,0,1)
def step(x,c,w=.01):
    t=satf(.5+(x-c)/w)
    return t*t*(3-2*t)
def band(x,c,r,w=.01):return step(r,abs(x-c),w)
def bell(x,w):return np.exp(-np.square(x/w))
def pulse(x):return x-np.floor(x+.5)
def paperfile():
    if 'bpy' in __import__('sys').modules:
        import bpy,os
        im=bpy.data.images.load(os.path.abspath('concept.png'))
        p=np.zeros(im.size[0]*im.size[1]*4,'f')
        im.pixels.foreach_get(p)
        return p.reshape(im.size[1],im.size[0],4)[::-1,:,0]*255
    from PIL import Image
    return np.asarray(Image.open('concept.png').convert('L'),float)
def fnoise(x,y):
    def h(x,y):
        z=np.sin(x*127.1+y*311.7+133.3)*43758.5453
        return (z-np.floor(z))*2-1
    a=np.floor(x);b=np.floor(y)
    i=x-a;j=y-b
    i=i*i*(3-2*i);j=j*j*(3-2*j)
    return mix(mix(h(a,b),h(a+1,b),i),mix(h(a,b+1),h(a+1,b+1),i),j)
def paint(n,x,y,ref):
    # Pigment bunches in the direction of the stroke, with a short dry tail
    side=1 if n[-1]=='R' else -1
    seed=(sum(ord(q) for q in n)%86)*.57
    def cut(x,y,a,b,c,d):
        u=np.abs(pulse(x*.5)*2);t=np.abs(pulse(.5*y)*2)
        return ref[(b+t*(d-b)).astype(int),(a+u*(c-a)).astype(int)]
    def grain(a,b,k=0):return fnoise(a+seed+k,b-seed)
    m=grain(12*x,13*y);q=grain(42*x,31*y);e=grain(130*x,100*y)
    jitter=.009*m+.004*q+.002*e
    # Noise from paper and long broken dry brush shapes
    warp=x+.014*m+.006*q+.02*S(y*.72+seed+x)
    dry=grain(warp*59,y*6)+.58*grain(warp*124,11*y)
    pigment=11*grain(warp*23,y*7)+7*q+4*e+5*dry
    def rim(v,edge,along,strength=1):
        salt=grain(edge*51,along*13)+.47*q+.38*e
        amount=satf(.72+.58*grain(along*7,edge*9)+salt*.4)
        a=step(.015+salt*.011,edge+.004*dry,.008)*amount*strength
        return mix(v,241+8*dry,a)
    def crease(v,h,r,c=1):
        return v+c*(27*bell(h-r*1.4,r*1.1)-53*bell(h,r*.65)-12*bell(h+r,r*1.6))
    def tie(t,u,sz=1):
        axis=t+u*.84+.042*m
        twist=pulse(axis)
        l=145+33*K(u)+33*K(axis*.97-.18)+pigment
        l-=94*bell(abs(twist)-.48,.095)+27*bell(twist+.35,.14)
        l+=37*bell(twist-.29,.098)
        return l*sz
    def wrap(t,u):
        g=t+.11*S(2*u+.16*t)+.35*S(u-.05*t)+jitter*3
        vv=pulse(g)
        return -44*bell(abs(vv)-.49,.08)-10*vv+22*bell(vv+.31,.151)+10*grain(g*3,u*11)
    def written(u,t):
        a=np.zeros_like(x)
        # The same anonymous three marks. Blunt pooled starts, dry split ends.
        for j,(l,r) in enumerate([(.32,.67),(.265,.724),(.34,.64)]):
            k=(u-l)/(r-l)
            w=.046+.019*S(.81*k)+.013*S(1.5*k+.2)
            h=(t-(.305+.203*j)-.024*S(1.24*k+.125*j)-.017*k-.007*m)
            ink=band(h,0,w+jitter*.61,.012)*band(k-.47+6*jitter+h*1.2,0,.5,.04)
            a=np.maximum(a,ink*(.85+.095*grain(k*7,h*51)-.21*step(k,.83,.1)))
        return a
    if n=='mantle':
        # cowl of overlapping black folds. Front and back meet at the points of the shawl.
        a=abs(2*pulse(x));l=K(x-.21)
        u=x+.027*S(x*2+y*.5)+jitter*.52
        r=8*u+.4*S(y*.6+.2)+.13*grain(x*12,4*y)
        val=101+19*l+18*K(6*u)+10*S(r)+pigment*.86-43*bell(pulse(r+.16),.174)
        # the diagonal cloth crosses the ribs
        b=(y-.29-(.41 if side<0 else .45)*S(x-.5)+jitter)
        val=crease(val,b,.035)
        val+=16*step(b,0,.045)-14*bell(b+.1,.044)
        val+=8*S(10*u+y)
        hem=.442-.174*K(a)+.027*S(9*x)+jitter*2
        hem=.28+.43*(1-abs(K(x)))+.041*S(5*x)+.02*S(13*x)+jitter*2
        f=y-hem
        val-=60*bell(f+.025,.12)
        t=y-.38*(1-abs(K(x)))+.04*S(4*x+2*y)+jitter
        p=cut(x*3,t*2,1204,260,1281,334)
        wash=44+13*l+11*K(8*t)+pigment*.64
        wash=wash*.6+p*.35
        for a0 in [.39,.504,.654,.842]:wash=crease(wash,t-a0,.033,.68)
        wash+=22*bell(f-.017,.021)
        val=mix(val,wash,step(f,0,.012))
        val-=22*bell(y-.96,.08)
        val=rim(val,abs(.977-y)*.55,x*1.2,step(abs(S(x)),.48,.18))
        val=rim(val,abs(abs(pulse(x))-.25),y,.7*step(y,.56,.17))
    elif n in ('neck','cowl','join'):
        f=5.7 if n=='neck' else 1.1
        val=99+26*K(x)+15*S(x)+pigment*.76+wrap(y*f,x)
        h=cut(x*2+.23,y,658,105,739,137)
        val=val*.77+h*.23-32*bell(y-1,.18)
        val=rim(val,abs(pulse(x+.084))*.5,y*.57,.74*band(y,.774,.17,.17))
        if n=='join':val=val*.55
        if n=='cowl':val*=.63
    elif n.startswith('sleeve'):
        # bell sleeve under the dark yoke
        a=x-9/14
        r=x+.027*S(2*x+y*.64)+.019*S(y+.1)+jitter*.48
        t=7*r+.2*K(x)+.113*m
        u=K(a+.07)
        l=cut(2*r+.41,1.43*y-.44,150,294,191,392)
        val=130+29*u+12*side+19*S(r*4)+pigment*.85-57*bell(pulse(t),.145)
        val=val*.8+.2*l
        val-=31*step(y,.735+jitter*3+.052*S(5*r),.036)+49*step(y,.865+jitter,.02)+29*bell(y-.98,.07)
        h=y-(.297+.076*S(2*x)+.027*S(5*x))+jitter*2
        val-=76*bell(h,.09)
        shawl=44+13*u+pigment*.74+13*S(11*h)-20*bell(h+.04,.02)+28*bell(h+.012,.014)
        val=mix(val,shawl,step(-h,0,.012))
        val=rim(val,abs(a-.074+.06*S(y)),y,.86*band(y,.318,.128,.12))
        val=rim(val,abs(a+.106+.06*S(y+.31)),y,.82*band(y,.648,.097,.14))
        val+=11*grain(r*15,y*8)+7*grain(r*26+y*2,y*9)
        val=rim(val,abs(y-.138-.047*K(a))*.38,x,.91*step(u,.19,.16))
        val=mix(val,23+pigment*.4,step(y,.832+.026*S(7*x)+jitter,.026))
    elif n in ('hemF','hemB'):
        t=x-.28*y+.035*m+.055*S(.7*y+.41)
        f=y-(.29+.35*(1-x))+.014*m+jitter
        z=K(1.9*t)
        val=119+18*z-27*bell(pulse(2*t-.31),.11)+pigment*.85+12*grain(x*7,y*4)
        val=crease(val,f,.034)
        val=mix(val,64+17*z+pigment*.83,step(f,.012,.05))
        edge=.762+.067*S(1.5*t+.22)+.04*grain(t*14,y*3)+1.74*jitter
        val=mix(val,24+pigment*.54+9*z,step(y,edge,.033))
        val-=41*step(.16,y,.38)+34*bell(x-.01,.044)+49*bell(x-1,.052)
        val+=27*bell(x-.075,.022)*step(.7,y,.2)
        if n=='hemB':val*=.87
    elif n.startswith('robe'):
        a=x-.375
        r=x+.014*S(x*3+y*.56)+.018*S(y*.8+x)+jitter*.52
        light=K(a+.065*side)
        t=7*r+.28*S(y*.8+.4)+.36*K(3*x)+.082*q
        l=cut(r*2.7+.2,y,209,427,302,707)
        val=105+18*light+11*side+16*K(4*r)+pigment*.82+15*K(t-.24)-40*bell(pulse(t-.44),.13)
        val=val*.72+l*.28
        val-=37*step(-light,.23,.4)
        f=y-(.24+.33*S(a+.18)*side)+jitter*1.7
        val=crease(val,f,.031,.96)
        val+=16*step(-f,.01,.018)
        # mended patch
        if side==1:
            h=(x-.261)-.10*(y-.39);g=y-.386+.205*(x-.26)
            dist=np.maximum(abs(h)*1.39,abs(g))-.085+jitter*.3
            val=mix(val,68+pigment+9*K(t),step(-dist,0,.007))
            val-=32*bell(dist-.002,.006)
            val+=96*band(dist,0,.014,.006)*bell(pulse((h*43+g*34+dist*14)),.148)
        edge=.57+.106*S(2*r+.28)+.035*S(8*r+.1)+.04*grain(r*20,y*4)+2*jitter
        fade=y-edge
        val-=23*bell(fade+.037,.047)
        val=mix(val,29+10*light+pigment*.56+7*S(t)+8*S(3*r),step(fade,0,.05+.024*m))
        for t0 in [.16,.44,.57,.697]:
            val-=20*bell(pulse(r-t0),.012)*step(y,.54,.17)
        val=rim(val,abs(a+.07+.04*S(y)),y,.73*band(y,.149,.068,.09))
        val=rim(val,abs(a-.09+.08*S(y+.04)),y,.74*band(y,.592,.072,.15))
        val=rim(val,abs(a+.041-.126*S(y+.26)),y,.73*band(y,.401,.123,.13))
        val=rim(val,abs(a+.109+.04*S(y+.2)),y,.8*band(y,.774,.066,.10))
        val+=step(.24,y,.33)*(.24-y)*14
        val=mix(val,19+.4*pigment,step(y,.879+jitter,.02))
    elif n.startswith(('cuff','lining','sole','end')):
        val=18+pigment*.38
        if n=='endL':val+=35*bell(np.hypot(x-.5,y-.5)-.433,.037)+19*dry
    elif n.startswith('wrap'):
        a=x-.375
        val=108+30*K(a+.06)+pigment*.68+wrap(y*12,x)
        val-=67*bell(y,.23)
        toes=K(x-.625)
        foot=100+21*K(a)+pigment*.78+14*toes+26*bell(y-.761,.08)-56*step(y,.879,.14)
        foot-=57*bell(pulse(11*x+y*.36),.097)*step(toes,.6,.12)*step(y,.776,.045)
        val=mix(val,foot,step(y,.614+jitter,.02))
        val=rim(val,abs(a-.047-.048*S(y))*.39,y,.84*band(y,.42,.15,.2))
        val=rim(val,abs(a+.084-.023*S(y))*.39,y,.73*band(y,.248,.14,.1))
    elif n.startswith('shaft'):
        a=x-4.5/7
        val=48+20*K(a+.123)+15*dry+9*m+7*q+8*S(9*warp)
        val-=31*bell(y,.14)
        for c,r,j in [(.375,.106,4.55),(.882,.079,3.8)]:
            yy=(y-c+jitter*.35)/r
            val-=26*bell(abs(yy)-1.12,.148)
            base=tie(yy*j*.5+.25*S(x*2+y),a)*.88
            diag=pulse(yy*.53+x*.94+.3)
            base=mix(base-60*bell(abs(diag)-.187,.073),tie(diag*2.5+x*.23,x-.45),band(diag,0,.182,.017))
            val=mix(val,base,band(yy,0,.97+.14*S(2*x),.053))
        val=rim(val,abs(a+.078)*.31,y,.83*band(y,.599,.28,.18))
        val=rim(val,abs(a-.061)*.31,y,.83*band(y,.324,.19,.11))
        val*=1-.76*step(y,.969,.023)
    elif n.startswith('brush'):
        a=x-4.5/7
        t=x+.018*S(2*x+1.2*y)+.003*m
        l=K(a+.08)
        b=grain(84*t,y*4)+grain(37*t,y*3)
        f=y-.26-.11*S(3*t)-.14*b-.03*m
        val=10+6*l+5*b+4*q
        val+=step(-f,0,.34)*step(y,.032,.08)*(93+42*l+13*b)*(1 if side==1 else .34)
        val+=bell(pulse(t-.63),.036)*step(.86,y,.3)*(26+17*b)
        # wet reflections reserved for the ink
        for u,c,r in [(.55,.51,.034),(.608,.58,.013),(.34,.725,.016),(.812,.444,.017),(.706,.697,.009),(.057,.52,.026),(.93,.68,.017)]:
            val+=210*band(t-u+.009*m,0,r,.011)*band(y+q*.032+t*.34,c+u*.34,.058,.07)*satf(.71+.5*b)
        val=rim(val,abs(a+.085+.03*S(y)),y,.90*band(y,.46,.22,.21))
        val=rim(val,abs(a-.079+.03*S(y)),y,.9*band(y,.762,.12,.18))
        # fine hooked glints along the two silhouettes of wet ink
        for j in [0.515,.746,.104,.189]:
            a0=t-j+.012*S(y*2.4+j)+.004*q
            val+=164*band(a0,0,.016,.013)*band(y,.703+.086*S(j*3),.166,.16)*satf(.8+b*.4)
            val+=124*bell(a0+.022,.008)*band(y,.69,.104,.11)
        val+=25*bell(y-.916,.075)*step(l,.032,.1)
        if side<0:
            val+=29*step(y,.315,.05)*satf(.4+1.17*b)
            val+=65*bell(pulse(t*7+.14),.05)*band(y,.71,.291,.11)
    elif n=='pages':
        # paper block: a stepped deckle painted through with shadow lines
        f=y+.003*S(x*4+.6*y)+.004*q+.007*m
        a=29*f+.09*S(8*x+y*3)+.14*grain(x*14,y*17)
        edge=abs(pulse(a))
        val=156-26*K(x-.18)+15*S(3*x)+pigment*.76+19*S(a)
        val-=82*bell(edge-.5,.124)+63*bell(abs(pulse(y*5+.03*m))-.5,.085)
        val+=31*bell(pulse(10*y-.096),.094)+21*grain(y*16,x*8)-28*bell(pulse(y*8+.13*m),.081)
        val+=27*bell(pulse(a-.24),.136)
        val+=23*step(y,.73,.32)
        for j in range(10):
            val-=23*bell(pulse(x-.1*j),.005)
        for j in [.047]:
            val-=45*bell(x-j,.021)
            val=mix(val,28+14*S(y*19)+9*m+59*bell(x-j-.005,.003),band(x,j,.014,.003))
            val=mix(val,31+pigment*.8,band(pulse(y*9+.07*m),0,.128,.13)*band(x,j,.032,.008))
        val=rim(val,abs(y-.988)*.3,x)
        val-=83*bell(y-.945,.024)*step(.303,x,.011)
        val=mix(val,24+6*m,band(pulse(x*26.7),0,.088,.05)*band(y,.95,.063,.011)*step(.294,x,.012))
    elif n in ('leafA','leafB','sheet','low','top'):
        val=207+11*S(x*.77)+6*S(y+.5)+pigment*.62+9*m
        if n in ('low','top','leafA'):val-=32
        if n=='low':val-=32
        if n=='sheet':
            for i in range(3):
                val-=106*written(x*1.05,(y-.08-i*.288)*3.23)
        else:
            val-=133*written(x,y)
            seam=abs(pulse((x+.037*y)*8))
            val-=154*band(seam,0,.077,.031)*step(.15,y,.015)+67*bell(seam,.166)*bell(y-.126,.03)
            val-=21*bell(y-.021,.018)
        d=np.minimum(np.minimum(x,1-x)*1.22,np.minimum(y,1-y))
        val+=29*bell(d-.04,.04)
        val-=103*bell(d+.003*jitter,.011)+17*bell(d-.08,.009)
    elif n.startswith('roll'):
        if len(n)>5:
            a=x-.5;b=y-.5
            d=np.hypot(a,b);t=np.arctan2(b,a)/tau
            r=pulse(d*7.2+t+.045*q)
            val=135+35*K(t-.2)+pigment*.62+32*S(r)-78*bell(r,.142)-75*bell(d,.129)+49*bell(d-.434,.042)
            val-=87*step(d,.456,.025)
        else:
            val=164+41*S(x+.067)+pigment*.77+9*m-19*bell(x-.636,.023)
            val-=53*(bell(y-.095,.009)+bell(y-.898,.009))
            val-=56*bell(pulse(x-.54+.034*y),.012)
            val-=74*bell(y-.5,.117)
            for i in (-1,1):
                a=y-.50+.045*i+.019*S(x+.2*i)+jitter*.22
                val-=53*bell(a-.024,.017)
                val=mix(val,74+38*K(x*24+y*11)+pigment+36*bell(a+.012,.007),band(a,0,.032,.007))
            val-=53*step(abs(y-.5),.476,.023)
            u=pulse(x);a0=y-.5
            val-=68*bell(a0,.099)*bell(u,.167)
            for i in (1,-1):
                a=a0+i*u*.68-.011*m
                val=mix(val,109+39*K(a0*20-u*23)+29*bell(a+.008,.01)+pigment*.68,band(a,0,.017,.012)*band(u,0,.138,.033))
            val+=12*grain(warp*34,y*5)
            val-=33*bell(abs(y-.50)-.339,.004)
            val=rim(val,abs(x-.25)*.4,y,.78)
    else:raise ValueError(n)
    if n.startswith(('mantle','sleeve','robe','hem')):
        val+=6*grain(x*49+y*6,15*y)+4*grain(21*x-6*y,42*y)
    if n=='mantle':
        # unify the value across the diagonal bias cut
        val=mix(val,80+14*S(6*x)+9*m+6*q,step(.10,y,.225))
        # heavy twill waist folds bind the front pleats, without hardware
        waist=y-.042-.024*S(x+.12)-.021*K(2*x)+jitter*.65
        val-=42*bell(waist-.03,.073)+36*bell(y,.021)
        a=waist-.014*S(3*x+y)
        val=mix(val,55+12*S(x*6)+pigment*.74+12*K(21*a)-18*bell(a-.012,.01)+29*bell(a-.029,.008),band(waist,.012,.047,.018))
        val-=22*bell(waist+.032,.012)
        val+=14*grain(x*21,y*8)*step(y,.16,.25)
    if n.startswith('robe'):
        val=mix(val,77+11*S(x*4*side)+9*m+6*q,step(.105,y,.23))
    if n.startswith('robe') or n in ('hemF','hemB'):
        val=mix(val,33+6*S(x*7)+6*m+4*q,step(.046,y,.125))
    return np.clip(val,5,248)
def atlas(meshes):
    sizes=meshes[0].sizes|meshes[1].sizes
    boxes=pack(sizes)
    canvas=np.full((1024,1024),86.,'f')
    ref=paperfile()
    for n,(x,y,w,h,t) in boxes.items():
        b,a=np.mgrid[0:h,0:w]
        u=(a+.5)/w;z=(b+.5)/h
        p=paint(n,z,u,ref) if t else paint(n,u,z,ref)
        canvas[y-5:y+h+5,x-5:x+w+5]=np.pad(p,5,'edge')
    for m in meshes:m.atlas=uv(m,boxes)
    return canvas
if __name__=='__main__':
    from PIL import Image
    m=build();img=atlas(m)
    Image.fromarray(img.astype('uint8')).save('tmp/ink.jpg',quality=98)
