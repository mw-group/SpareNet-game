"""Brushes for the baked sRGB atlas. All coordinates here are local to a UV island.
The gradients describe the *curved* forms, independent of polygon edges."""
from design import *
import numpy as np
from numpy import exp, sin, cos, sqrt, pi, maximum as mx, minimum as mn, hypot
from functools import lru_cache

@lru_cache(None)
def rgb(code):
    return np.array(list(bytes.fromhex(code)),dtype='f')
def col(c):
    return rgb(c) if type(c)==str else c
def sat(x):
    return np.clip(x,0,1)
def smooth(x):
    t=sat(x)
    return t*t*(3-2*t)
def mix(a,b,t):
    a,b=col(a),col(b)
    return a+(b-a)*np.asarray(sat(t))[...,None]
def G(x,w=1):
    return exp(-(x/w)**2)
def inside(d,soft=.54):
    return smooth(.5-d/soft)
def period(x,p):
    return (x+p*.5)%p-p*.5
def rect(x,y,w,h,r=0):
    u=abs(x)-w+r;v=abs(y)-h+r
    return hypot(mx(0,u),mx(0,v))+mn(mx(u,v),0)-r
def segment(x,y,x1,y1,x2,y2):
    a=x2-x1;b=y2-y1
    t=sat(((x-x1)*a+(y-y1)*b)/(a*a+b*b))
    return hypot(x-x1-a*t,y-y1-b*t)
def noise(x,y,key=0):
    def value(a,b):
        return lattice[(b.astype(np.int32)+key*211)&511,(a.astype(np.int32)+key*71)&511]
    i=np.floor(x);j=np.floor(y);u=smooth(x-i);v=smooth(y-j)
    return (value(i,j)*(1-u)+value(i+1,j)*u)*(1-v)+(value(i,j+1)*(1-u)+value(i+1,j+1)*u)*v
lattice=np.random.default_rng(94).normal(size=(512,512)).astype('f')
ivory='fff4cf';bright='fffbdf';ink='35222b';metal='aba28a';black='201d29'
palette=[
    # ground, trim, belly, racing stripes, badge, pin stripe
    ('ffb52b','157755','f7e8c7','fff1c9','115342','fff4d0'),
    ('f24332','fff3d2','9e2926','ffedbd','9e2725','ffb83d'),
    ('f6dca9','237599','965c36','f6ab37','135478','fff3d2')]
class Canvas:
    def __init__(self,w,h,ss,i):
        self.w=w;self.h=h
        Y,X=np.mgrid[0:h*ss,0:w*ss].astype('f')
        self.x=(X+.5)/ss;self.y=(Y+.5)/ss
        self.u=self.x/w;self.v=self.y/h
        self.main,self.trim,self.belly,self.stripe,self.badge,self.pin=palette[i]
        self.i=i
        self.c=np.zeros((*X.shape,3),dtype='f')
        x,y=self.x,self.y
        # Downwind enamel strokes, slightly broken ridges, and tiny granular pigment.
        self.fold=noise(x/14,y/9,1)
        self.grain=noise(x/6,(y+.5*self.fold)/1.1,2)
        self.dry=noise(x/1.3,y/.94,8)
        self.scrub=noise((x+.45*self.grain)/2.6,(y-.6*self.fold)/.89,4)
        self.jitter=self.dry*.09+self.fold*.19+self.grain*.074
        self.wear=smooth((self.scrub+.57*self.dry+.31*self.grain-1.21)*1.68)
    def lay(self,c,t=1):
        self.c=mix(self.c,c,t)
    def wash(self,amp):
        self.c+=np.asarray(amp)[...,None]
    def shade(self,k):
        self.c*=np.asarray(k)[...,None]
    def finish(self):
        self.wash(self.dry*1.73+self.grain*2.94+self.fold*3.94+self.scrub*1.36)
    def gloss(self,d,width,amount=1):
        self.lay('fffbdc',amount*(.22*G(d,width*3)+.58*G(d+self.jitter,width)*sat(.78+self.grain*.19+.18*self.fold)))
    def chips(self,d,w=2.2):
        self.lay('733e25',.81*self.wear*G(d,w))
        self.lay('fff1c2',self.wear*G(d+.52,w))
    def seam(self,d,w=.66,a=1):
        d=d+self.jitter*.42
        self.lay('482b27',a*(.16*G(d,2.12*w)+.55*G(d,w)))
        self.lay(bright,a*.52*G(d-1.36*w,w*.85))
    def stud(self,x,y,r=1,a=1):
        d=hypot(x,y)
        self.lay('593826',(.4*G(d,r*1.55)+.69*inside(d-r))*a)
        self.lay('fff1c0',.89*inside(hypot(x+.19*r,y+.29*r)-.68*r)*a)
        self.lay('fffbe3',.61*G(d-r*1.31,.42)*sat(y/r)*a)
    def bolt(self,x,y,r):
        d=hypot(x,y)/r
        self.lay('231825',.86*G(d,1.64))
        self.lay('442d25',inside((d-1.07)*r))
        self.lay('fce2ae',inside((d-.86)*r))
        self.lay(mix('e1b988','725145',.42+.55*y/r),inside((hypot(x-.04*r,y-.17*r)/r-.78)*r))
        self.lay(bright,G((x+.28*r)/(.52*r))*G((y+.5*r)/(.2*r)))
    def stamp(self,x,y,r,roundel=True):
        # Winged airmail, double keyline, folded corners and a wax seal
        x,y=x/r,y/r
        d=hypot(x,y)
        if roundel:
            self.lay('4d2821',.59*G(d-.98,.066))
            self.lay(self.badge,inside((d-1)*r))
            self.lay(self.stripe,.68*G((d-.89)*r,.63))
            self.lay('ffedba',.14*G(y+.59,.26)*inside((d-.98)*r))
            x=x/.93;y=y/.93
        def sil(dist,border=.042):
            self.lay('472b22' if not roundel else '1a242c',inside((dist-border)*r,.9))
            self.lay(mix('fffbd9','dec699',.43+1.36*y),inside(dist*r))
        X=abs(x)
        # Three stepped feathers
        for k in [2,1,0]:
            edge=.979-k*.116
            h=y+.124-k*.154+.21*(X-.4)
            q=rect((X-(.22+edge)*.5)+h*.25,h,(edge-.22)*.5,.079,.058)
            sil(q,.033)
        yy=y-.039
        sil(rect(x,yy,.471,.309,.038))
        f=mn(segment(X,yy,0,.039,.46,-.278),segment(X,yy,.154,-.039,.456,.281))
        self.lay('583528',inside((f-.023)*r))
        self.lay('fff8dc',inside((yy-.025+.671*X)*r)*inside((abs(yy)-.275)*r)*inside((X-.43)*r))
        self.lay('642c25',inside((hypot(x,yy-.054)-.114)*r))
        self.lay('d63d25',inside((hypot(x,yy-.04)-.094)*r))
        self.lay('ffaf68',inside((hypot(x+.023,yy-.007)-.045)*r))
    def livery(self,u,v,tail=False):
        if tail:
            top=.482-.071*u+.045*sin(pi*u)
            base=top+.248-.117*u
        else:
            top=.536+.101*G(u-.243,.188)-.026*u
            base=top+.163-.04*G(u-.252,.143)
        d=(v-top)*self.h;f=(v-base)*self.h
        a=inside(72-self.x+5*G(v-.65,.088)+self.jitter,1.55) if not tail else 1
        self.lay(self.belly,inside(-f+self.jitter*.44))
        self.lay(self.pin,a*inside(-d- (.033 if tail else .022)*self.h)*inside(f))
        self.lay(self.trim,a*inside(-d+self.jitter*.61)*inside(f+.12))
        self.lay('fff5cd',a*.29*G(d,.79))
        self.lay('fbe9bd',.22*G(f-.58,.62))
        self.chips(d,1.42)
    def nose(self):
        x,y,u,v=self.x,self.y,self.u,self.v
        self.lay(self.main)
        self.livery(u,v)
        self.shade(1.006+.09*cos(v*pi)-.185*smooth((v-.375)*2.45)-.161*G(u-.19,.105))
        self.lay('a93c20',.10*G(v-.494,.069))
        self.lay('fff4b2',.25*G(y-69,18)*G(x-164,157))
        self.lay('682131',.107*G(v-.664,.086))
        self.gloss(y-142-19*G(u-.25,.175)+7*u,3,.27)
        self.lay('faad70',.114*G(v-.749,.071))
        self.lay('592639',.096*G(v-.79,.145))
        self.lay('ffd89c',.185*G(v-.976,.106))
        # broad sky reflections and a broken glint on the shoulder
        self.gloss(y-53-16*G(u-.25,.19)+self.fold*.7,4,.91)
        self.gloss(y-52-16*G(u-.25,.19),.86,.84*G(u-.368,.137))
        self.gloss(y-56-9*G(u-.32,.24),1.36,.51*G(u-.81,.071))
        self.gloss((x-102)*.34,1.7,.28*G(v-.201,.05))
        self.gloss(y-44-18*G(u-.25,.18),1.2,.52)
        self.gloss(x-91-15*(v-.27)**2,3.8,.75*G(v-.26,.192))
        self.lay('ffffe8',.106*G(y-77,32))
        self.lay('541f17',.125*G(x-221,7))
        for dx in [115,220,320]:
            f=x-dx
            self.seam(f,.70)
            self.stud(abs(f)-3.25,period(y+dx*.52,14),1.08,.9)
            self.chips(f,1.95)
            self.wash(7.5*G(f-4,4)-6*G(f+4,5))
        self.seam(y-28-.015*(x-117),.71,smooth((u-.193)/.087))
        self.stud(period(x+3,14),y-31-.015*(x-117),1,.72*smooth((u-.193)/.087))
        self.seam(y-208,.77,smooth((u-.258)/.12))
        # access hatch under the wing line
        d=rect(x-167,y-192,33,10,4)
        self.seam(d,.79)
        self.stud(abs(x-167)-28,abs(y-192)-5,1.35)
        # rolled shadows inside three formed exhaust gills
        for k in range(3):
            X=(x-(162+3*k))/26
            Y=y-81-k*14+X*2
            t=Y-6*mx(-X+.23,0)**3
            D=(abs(X)**4+(t/(3.6-.9*np.clip(X,-1,1)))**2-1)*1.9
            self.lay('923e20',.29*G(t-3,6.4)*G(X,.872))
            self.lay('592918',.68*inside(D))
            self.lay('221924',.89*inside(D+.54)*inside(t-.44,4))
            self.lay('fff0ae',.91*G(t+4.42-.82*X,1.32)*inside((abs(X)-1)*27,4))
            self.chips(t+4,1.5)
        self.stamp((x-269)*(1.1 if self.i==1 else 1),(y-92)*(.827 if self.i==1 else .97),40,False)
        # Intake recess in the curved forward face
        X=x-76+2*G(v-.5,.16);Y=(y-124)/42
        d=(hypot(X/12.86,Y)-1)*12
        self.lay('772f1c',.36*G(d,4.9))
        self.lay('fff3bd',G(d-1.58,1.26)*(.67-.25*Y))
        self.lay('63371e',inside(d+.04))
        self.lay(mix('181828','55342c',.25+.55*Y+.45*X/12),inside(d+1.25))
        self.lay('120f18',.66*inside(d+2.5))
        self.lay('d5985b',.25*G(d+2,.61)*sat(Y+.52))
        self.chips(d-2,1.8)
        # Shallow lower chin scoop wrapping across both cheeks
        q=(254-y)/28
        e=rect(x-71-.8*q*q,q*12,6.1,11,5)
        self.lay('5e3a25',.5*G(e,3.5))
        self.lay('fff2bd',.76*G(e-1.72,.84))
        self.lay('5d3124',inside(e))
        self.lay(mix('171724','504038',.4+.057*(x-71)),inside(e+1))
        self.lay('cdc8af',.39*G(e+2.36,.58)*sat((x-72)/4))
        self.lay('271825',.65*inside(e+2.84))
        self.stud(x-84,254-y-31,1.39)
        # Spinner with turned collar and worn lip
        self.lay('492b22',.4*G(x-50,5))
        self.lay('ffdea2',G(x-56,1.05)*.7)
        self.lay('39242a',inside(x-53))
        self.lay(self.trim,inside(x-50))
        self.shade(1-inside(x-51)*(.18-.214*cos(pi*v))*smooth(x/15))
        self.gloss(x-22,3.3,.91*G(v,.087))
        self.lay('ffffba',.46*G(x-23,2.4)*G(y,8))
        self.lay('341926',.283*G(v-.749,.151)*smooth(x/17)*inside(x-50))
        self.gloss(y-14,16,.56*G(x-21,14))
        self.seam(x-43,.96)
        self.lay('fff1ae',.46*G(x-48,1))
        self.stud(x-46,period(y,21),1.19)
        self.lay('977153',inside(x-2+self.dry*.84))
        self.chips(x-3,2.3)
        self.chips(x-50)
        self.lay('4e3125',.37*G(x-329,3.7))
        self.lay('fff2ca',.72*G(x-325,.91))
    def wing(self,low=False,small=False):
        x,y,u,v=self.x,self.y,self.u,self.v
        s=1 if small else 1.5
        if small:
            edge=0;rear=1
        else:
            edge=np.interp(u,[0,.012,.29,.62,.814,.918,.974,.991,1],[.019,0,.027,.056,.078,.122,.206,.326,.51]).astype('f')
            rear=np.interp(u,[0,.012,.29,.62,.814,.918,.974,.991,1],[.983,1,.975,.947,.931,.898,.823,.714,.51]).astype('f')
        d=(v-edge)*self.h;f=(rear-v)*self.h
        self.lay(self.main)
        line=(u-(.767 if small else .805)+(.051 if small else .029)*(v-.36))*self.w
        self.lay(self.stripe,inside(-line-9*s))
        self.lay(self.main,inside(-line-6.82*s))
        self.lay(self.stripe,inside(-line-4.83*s))
        self.lay(self.trim,inside(-line))
        if self.i==1:self.lay('ef5d37',inside(abs(line+3*s)-.7*s))
        # paint a little relief into every fabric bay
        rib=period(x-.18*self.w,self.w*(.239 if small else .136))
        self.shade(1+.036*cos(v*pi)-.078*G(rib,4)+.048*G(rib-1.4,1.48))
        if low:
            self.shade(.875-.074*G(v-.363,.21))
            self.lay('b96339',.118*G(v-.26,.26))
        else:
            self.lay('ffdf9a',.161*G(v-.495,.214))
        self.shade(1-.244*G(d,3*s)-.15*G(f,1.8*s)-.16*G(x-self.w,2*s))
        self.gloss(d-5*s,1.63*s,.67 if low else 1)
        self.gloss(d-4.54*s,.71,.73*G(u-.364,.31))
        self.gloss(d-5.56*s,.82,.91*G(u-.808,.145))
        self.lay('fff0ce',.29*self.wear*G(d-3*s,6))
        self.lay('4f221d',(.18 if low else .077)*G(f-3*s,6*s))
        self.gloss(d-8.54*s,.82*s,.51)
        self.gloss(f-2.39*s,.78*s,.47)
        self.chips(d-1.9,3.25)
        self.chips(f-1.07)
        self.chips(x-self.w+1)
        self.chips(line)
        self.seam(rib,.48,.45)
        self.stud(rib+2,period(y,10),.75,.61)
        if not small:
            for dx in [5,57,288,337]:
                self.seam(x-dx,.69,.83)
                self.stud(x-dx-2.9,period(y,13.7),.97,.94)
            self.seam(d-15,.6,.52)
            self.stud(period(x+4,13),d-13,.68,.71)
            self.seam(f-5,.58,.51)
            self.stud(period(x+2,16),f-7,.71,.71)
            self.stamp((x-151)*(1 if self.i==1 else 1.046),(v-.436)*(-143 if self.i==1 else -120),35.5)
            # Small red glass wingtip marker, painted for the solid material
            lamp=rect((u-.980)*380,(v-.284)*139,4.88,5.56,3.91)
            self.lay('562428',.86*inside(lamp-1.18))
            self.lay('ce3b2b',inside(lamp))
            self.lay('ff7d53',inside(lamp+1.7))
            self.lay('fff5c3',.93*G(u-.979,.0061)*G(v-.275,.018))
        # dark return on the hinge line and inlaid hinge plates
        h=(v-(.73 if small else .718))*self.h
        l=(u-(.22 if small else .511))*self.w
        r=(u-.895)*self.w
        slot=mx(mx(-l,r),-h)
        self.lay('502728',.24*G(slot,2.24))
        self.seam(slot,.955)
        self.lay('482321',.68*G(slot,.516))
        self.gloss(slot-2.48,.826,.57)
        for a in ([.356,.784] if small else [.559,.716,.847]):
            t=rect(x-a*self.w,h,4 if small else 6,1.65,.62)
            self.lay('553526',inside(t))
            self.lay('bf935d',inside(t+.74))
            self.lay('fff3c9',inside(t+.74)*G(h+.68,.6))
        self.gloss(x-self.w+4,.88,.55)
        self.shade(1-(.36 if small else .15)*G(x,7))
        self.seam(x-6 if small else x-10,.81)
        if small:
            self.stud(x-9,period(y+2,10),1)
            if self.i==2:self.shade(1-.385*G(x-self.w,11))
    def rudder(self):
        x,y,u,v=self.x,self.y,self.u,self.v
        self.lay(self.main)
        t=y-32+13*(u-.5)+2*sin(u*pi)
        self.lay(self.stripe,inside(t-5))
        self.lay(self.trim,inside(t))
        self.shade(1.04-.138*v-.3*G(v-1,.092)-.193*G(u,.077)-.156*G(1-u,.039))
        self.gloss(x-9,2.16,.97)
        self.gloss(x-14,.82,.6)
        self.gloss(y-3,1.42,.77)
        self.chips(x-2);self.chips(y-3);self.chips(t)
        self.seam(x-110+4*v,1.04)
        self.stud(x-114+4*v,period(y,10),1.04)
        self.seam(y-115,.86)
        self.stud(period(x,12),y-118,.89)
        self.seam(x-17,.64,.75)
        if self.i==2:self.stamp((x-63)*.638-(y-71)*.403,(y-71)*.892,25.9)
        else:self.stamp((x-63)*.651-(y-71)*.324,y-71,26.4)
        self.gloss(x-9.11,.88,.85*G(y-44,27))
        self.shade(1-.173*G(y-133,16))
        self.chips(y-114)
    def taper(self):
        x,y,u,v=self.x,self.y,self.u,self.v
        self.lay(self.main)
        self.livery(u,v,True)
        self.shade(1.066-.333*smooth((v-.171)/.593))
        self.gloss(y-23,2.4,.9)
        self.gloss(y-19,.89,.6)
        self.lay('ffc998',.121*G(v-.98,.104))
        for a in [10,62,128,208,260]:
            self.seam(x-a,.74)
            self.stud(x-a-3,period(y,9.8),.89,.81)
        self.gloss(x-6,1.5,.65)
        self.seam(y-86,.73,.65)
        # twin air mail chevrons forward of the fin
        for a in [31,45]:
            self.lay('d93726' if self.i!=1 else ivory,inside(rect(x-a+(y-34)*.622,y-34,4,7,.56)))
        if self.i<2:self.shade(1-.42*smooth((x-122)/44)*G(y,12))
        d=rect(x-201,y-43.5,60,8,8)
        self.shade(1-.38*smooth(1-d*.076))
        self.seam(d,.91)
        self.chips(x-4)
        self.lay('533425',.47*G(x-275,5.1))
        self.gloss(x-270,1.3,.84)
        self.seam(x-272,.99)
        self.stud(x-267,period(y,9),1.04)
    def turned(self,r,angle,lo,hi,brass=False):
        h=(r-lo)/(hi-lo)
        shine=cos(angle*2-1.04)*.31+.44+.24*G(sin(angle-.248),.195)
        l=shine+.063*sin(r*4)+self.dry*.026
        self.lay(mix('88542a' if brass else '524852','ffdc89' if brass else 'e4e5d9',l),inside(r-hi)*inside(lo-r))
        self.lay('39251e',.82*(G(r-lo,1.4)+G(r-hi,1.4)))
        self.lay(bright,(.68*G(r-lo-1.5,.73)+.69*G(r-hi+1.65,.73)))
        self.chips(r-hi,1.5)
    def studs(self,r,angle,n,R,radius):
        a=period(angle,2*pi/n)
        self.bolt(a*r,r-R,radius)
    def wood(self,x,y):
        line=y+2.7*noise(x/63,y/31,13)+.74*noise(x/20,y/12,3)
        grain=noise(x/47,line/2.8,1)+.72*noise(x/27,line*.86,4)+.55*noise(x/13,line*2,5)
        self.c=mix('612e21','c77b3b',.416+.212*grain)
        self.lay('ffca7d',.26*G(period(line,3.87),.51))
    def bulk(self):
        x,y=self.x-85,self.y-85
        r=hypot(x,y);a=np.arctan2(y,x)
        self.wood(y,x)
        self.shade(.98-.253*G(r-59,9)-.33*G(r-29,9))
        self.seam(period(x-9,18),1.46)
        self.stud(period(x,18),abs(y)-36,1.7)
        self.turned(r,a,61,81)
        self.turned(r,a,14,33)
        self.studs(r,a,14,71,4.71)
        self.studs(r,a+.187,8,26,2.27)
        self.turned(r,a,12,20,True)
        self.lay('211b24',inside(r-13))
        self.lay('634337',G(r-10,1.2)*sat(-y*.09))
        self.lay('231921',inside(rect(x,y+12,2.84,3.25,.8)))
        self.lay('574339',inside(81-r))
        self.lay('b29266',.72*G(r-83,1.74))
    def rib(self):
        x,y=self.x,self.y
        self.wood(x,y)
        self.shade(.87)
        for a,h in [(31,8),(61,9),(94,7),(126,3)]:
            d=hypot(x-a,y-15)-h
            self.lay('fff2c0',.73*G(d-.97,.64))
            self.lay('2c2026',inside(d))
            self.lay('995333',.75*G(d+2,1.1)*sat((16-y)*.27)*inside(d))
        self.stud(period(x,13),abs(y-15)-11,1.28)
    def blade(self):
        x,y,u,v=self.x,self.y,self.u,self.v
        if self.i==0:
            self.wood(x,y)
            self.lay('331c22',.37)
            self.seam(period(y+u*7,13),1)
        else:
            self.lay(['','475163','323542'][self.i])
            self.wash(5*cos(pi*v*3)+noise(x*.02,y*.88,2)*1.33)
        d=x-351-6*(v-.5)
        tip='ffbe30' if self.i==1 else ivory
        self.lay(tip,inside(-d-17))
        self.lay('482324' if self.i==0 else '32303b',inside(-d-11))
        self.lay(tip,inside(-d))
        self.lay('cf4430',inside(abs(d-9)-2))
        self.lay('FFC853',inside(abs(x-63)-2.4))
        self.lay('ecc892',inside(abs(x-71)-1.36))
        self.shade(.98+.17*cos(pi*v)-.32*G(v-1,.26)-.52*G(x,49)-.25*G(v,.067))
        self.lay('ffdfa2' if self.i==0 else 'daefff',(.23*G(y-13,7)+.41*G(y-9,1.93))*(.8+.136*self.grain))
        self.shade(1-.21*G(u-1,.026))
        self.chips(d);self.chips(y-2,3.1);self.chips(y-61,2)
        # Brushed ferrule at the blade foot
        self.lay(mix('504245','d5c6a8',.33+.56*G(y-16,8)-.18*G(y-49,14)),inside(x-36))
        self.seam(x-35,1.5)
        self.seam(x-27,1.1)
        self.stud(x-22,period(y+2,14),1.68)
        self.shade(1-.61*G(x,14))
        badge=hypot((x-109)*.761,y-31)
        self.lay('c69651',inside(badge-9))
        self.lay('4a2822',inside(badge-7.25))
        self.lay(bright,inside(abs(x-109)*.63+abs(y-31)-4.25))
    def hub(self):
        x,y=self.x-74,self.y-74
        r=hypot(x,y);a=np.arctan2(y,x)
        self.lay('3c2b2b')
        self.turned(r,a,27,72)
        self.turned(r,a,54,62,True)
        self.studs(r,a,8,43,6.3)
        self.turned(r,a,12,31,True)
        d=cos(period(a,pi/3))*r
        self.lay('392629',inside(d-19))
        self.lay(mix('f6e3bc','817466',.48+.029*y),inside(d-16))
        self.lay('63432f',inside(r-10))
        self.lay('261e25',inside(r-8))
        self.gloss(r-64,1.6,.84)
    def wheel(self):
        x,y=self.x-85,self.y-85
        r=hypot(x,y);a=np.arctan2(y,x)
        self.lay(mix('232332','464958',.32-.54*sin(a)))
        self.shade(.91-.29*G(r-41,5))
        self.lay('b5cada',.27*G(r-65,4.3)*(.63-.41*sin(a)))
        for z in [47,49,61,74,79]:
            self.seam(r-z,.78,.89)
        self.lay('111223',G(period(a,.19634954),.028)*smooth((r-68)/10))
        self.lay('d6b775',inside(abs(period(a-pi/2,pi))-.13)*inside(abs(r-55)-1.66))
        self.turned(r,a,3,40)
        self.turned(r,a,31,41)
        self.turned(r,a,11,20,True)
        self.studs(r,a,8,26,3.93)
        self.lay('3b3840',inside(r-13))
        self.bolt(x,y,8)
    def rubber(self):
        self.lay('383946')
        self.shade(1-.27*G(self.v-.5,.35))
        self.seam(period(self.x+.367*abs(self.y-16),21.25),1.73)
        self.seam(abs(self.y-16)-8,1.18)
    def leg(self):
        x,y,u,v=self.x,self.y,self.u,self.v
        self.lay(mix('383947','8c97a0',.57+.426*cos(v*pi*1.21)))
        self.lay(mix('575159','cccacc',.416+.31*cos(v*pi)),inside(abs(x-119)-33))
        for k in [44,80,152,193]:
            self.seam(x-k,1.78)
            self.lay('edb356',inside(abs(x-k+4)-2.22))
        self.gloss(y-12,2.47,.82)
        self.gloss(y-47,1.35,.43)
        self.shade(1-.38*G(x,13))
        self.chips(y-12,1.46)
        self.shade(1-.39*G(x-41,12)-.19*G(x-178,13))
        self.lay('dcd8be',.51*G(x-49,.9))
        self.lay('303343',.78*G(x-34,1))
        self.lay('ffa938',.62*inside(rect(x-171,y-26,5,18,2)))
        self.lay('fff9d8',.79*inside(rect(x-171,y-26,1,16,1)))
        # Pivot head on the outside of the elbow
        r=hypot((x-14)*1.23,(54-y)*.818)
        self.lay('382939',inside(r-10))
        self.lay(mix('ffdc92','91603a',.56-.051*(x-14)),inside(r-8))
        self.lay('513526',inside(r-5))
        self.lay('fff3be',.77*G(r-6.83,.62))
    def cuff(self):
        self.lay(mix('362827','9b846a',.58+.367*cos(self.u*3*pi)))
        self.seam(abs(self.x-25)-15,2.3)

def atlas(ss=3):
    image=np.empty((1024,1024,3),'f')
    image[:]=rgb('83644b')
    for key,(x,y,w,h) in panels.items():
        i=int(key[-1]) if key[-1].isdigit() else 0
        o=Canvas(w,h,ss,i)
        name=key.rstrip('012')
        if name in ('wing','under','plane','low'):o.wing(name in ('low','under'),name in ('plane','low'))
        else:getattr(o,name)()
        o.finish()
        patch=np.clip(o.c,0,255).reshape(h,ss,w,ss,3).mean(axis=(1,3))
        image[y-6:y+h+6,x-6:x+w+6]=np.pad(patch,((6,6),(6,6),(0,0)),mode='edge')
    return image/255

def enamel(ss=3):
    import bpy
    from pathlib import Path
    a=atlas(ss)
    tmp=bpy.data.images.new('Colours',1024,1024,float_buffer=True)
    pix=np.ones((1024,1024,4),'f')
    pix[:,:,:3]=a[::-1]
    tmp.pixels.foreach_set(pix.ravel());tmp.update()
    s=bpy.context.scene
    s.view_settings.view_transform='Raw'
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=100
    s.render.image_settings.color_mode='RGB';s.render.dither_intensity=0
    path=str(Path('tmp/enamel.jpg').resolve())
    tmp.save_render(path,scene=s)
    bpy.data.images.remove(tmp)
    s.view_settings.view_transform='Standard'
    return bpy.data.images.load(path)
