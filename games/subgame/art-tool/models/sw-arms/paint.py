"""Unlit colour bake. Coordinates are on the actual loop patterns in forms.py.
A wash, scumbles from the four painted swatches, then the wear and the yarn.
Values here are paper/sRGB values. No world lighting goes into the asset.
"""
import numpy as np
import bpy, os
from forms import areas
from numpy import sin,cos,exp,abs,pi
TAU=2*pi
def clamp(t): return np.clip(t,0,1)
def mix(c,b,f): return c+(b-c)*clamp(f)
def fuzz(t,w=.025): return clamp(.5+t/w)
def band(t,w,e=.025): return fuzz(w-abs(t),e)
def gauss(t,w): return exp(-((t/w)**2))
def circ(u,d=1): return (u+d*.5)%d-d*.5

def read_source():
    img=bpy.data.images.load(os.path.abspath('swatches.png'))
    v=np.empty(img.size[0]*img.size[1]*4,np.float32)
    img.pixels.foreach_get(v)
    tex=v.reshape(img.size[1],img.size[0],4)[::-1,:,1]
    return 255*tex

def sample(im,x,y):
    X=x.astype(int);Y=y.astype(int)
    a=x-X;b=y-Y
    return (im[Y,X]*(1-a)+im[Y,X+1]*a)*(1-b)+(im[Y+1,X]*(1-a)+im[Y+1,X+1]*a)*b
def paper(k,x,y):
    # Mirror across stroke boundaries for continuous pigment.
    return sample(src,(.017+.965*abs(circ(x,2))+(k%2))*src.shape[1]/2,
                      (.017+.965*abs(circ(y,2))+(k//2))*src.shape[0]/2)

class Wash:
    def __init__(self,name,x,y):
        self.x=x;self.y=y
        rng=np.random.default_rng(2928+list(areas).index(name))
        self.grain=rng.standard_normal(x.shape)
        def noise(s,t):
            w,h=areas[name][2]-areas[name][0],areas[name][3]-areas[name][1]
            return sample(rng.standard_normal((int(h/t)+4,int(w/s)+4)),x*w/s,y*h/t)
        self.fleck=noise(1.32,1.12)
        self.wet=noise(8,7)
        self.dry=noise(4.5,1.55)*.66+self.fleck*.33+self.grain*.15
        self.drag=noise(16,2.4)*.62+self.dry*.43
        self.long=noise(1.6,8)*.57+self.fleck*.32+self.grain*.14
        self.smudge=noise(23,12)
    def metal(self):
        x,y=self.x,self.y
        return (paper(0,x,y)-113)*.48+(paper(3,x*3.1,y*1.1)-117)*.38+7*self.fleck
    def white(self,c,stroke,weather,weight=1):
        return mix(c,246+5*self.fleck+4*self.wet,stroke*fuzz(weather,.41)*weight)
    def line(self,x,y,p,q,r):
        i=x-p[0];j=y-p[1];a=q[0]-p[0];b=q[1]-p[1]
        g=clamp((i*a+j*b)/(a*a+b*b))
        return fuzz(r-np.hypot(i-a*g,j-b*g),.026)
    def balance(self,x,y):
        # Chased gate master's mark, open beam and two solid pans.
        def L(p,q,r): return self.line(x,y,p,q,r)
        v=np.maximum.reduce([L((0,-.64),(0,.70),.074),L((-.76,.26),(.76,.29),.053),
                L((-.33,-.77),(.33,-.77),.052),L((-.28,-.74),(0,-.53),.046),L((.28,-.74),(0,-.53),.046),
                fuzz(.186-abs(x)-abs(y-.64),.04),fuzz(.16-abs(x)-abs(y-.28),.03)])
        for s in [-1,1]:
            a=.657*s; b=-.26+s*.02
            v=np.maximum.reduce([v,L((a,.27),(a-.27,b),.022),L((a,.27),(a+.27,b),.022),
                L((a-.297,b),(a+.297,b),.036),
                fuzz(.30-np.hypot(x-a,(y-b)*1.45),.035)*fuzz(b-y,.014)])
        return v
    def hawser(self,c,d,u,w,bright=1):
        # d is signed across a turn, u follows that turn. The cords are
        # three-ply, with paint lifting away on alternate pitches.
        t=d/w+self.fleck*.018
        phase=u+.38*t+.037*sin(7*t+u)+.025*self.dry
        q=circ(phase)
        ridge=clamp(1-t*t)
        fiber=clamp(1-(2*q)**2)
        cord=(46+113*ridge+42*t+51*q+17*sin(12*q)+12*self.dry+15*self.wet)
        cord*=.35+.65*fiber**.54
        cord=mix(cord,244+9*self.grain,fuzz(t+.23,.43)*band(q+.20,.095,.066)*.84)
        cord=mix(cord,72+44*ridge,band(q-.37,.055,.022)*.72)
        cord=self.white(cord,band(t-.39,.16,.12),.16+self.dry+q,.74)
        cord*=bright
        c=mix(c,16+3*self.fleck,gauss(t+.24,1.32)*.96)
        c=mix(c,20+4*self.fleck,band(t,1.085,.14))
        return mix(c,cord,band(t,.96,.10))

    def bell(self):
        x=self.x*16;u=x%8; a=u-4; t=1-self.y; front=(x<8)
        da=abs(a)
        b=t+.009*self.fleck+.011*self.wet
        k=da+.04*self.long+.024*self.wet
        pigment=self.metal()*.62+(paper(0,u/8,1-t)-108)*.55+5*self.grain
        # Planished lead, brightly beaten at the face and turned edge.
        value=np.where(front,151,113)
        c=64+8*self.wet+23*gauss(a+2.65,.54)
        c=mix(c,value+7*self.wet+(1-t)*22,fuzz(1.91-k,.39))
        c+=31*gauss(a+1.40,.39)-42*gauss(a-1.58,.42)
        c-=(29+30*fuzz(2-k,.2))*fuzz(t-.56+.063*self.wet,.28)
        c+=pigment*1.19
        # Large travelling reflections fractured along the metal grain.
        broken=paper(3,x*.82-.20*t,t*1.44)
        scuff=paper(2,x*.39-.14*t,t*.98)
        c+=24*gauss(k-.57,.91)*gauss(t-.34,.17)*front
        c+=clamp((broken-165)/71)*gauss(da-1.31,.65)*62
        c-=clamp((174-broken)/104)*gauss(da-1.27,.39)*36
        c=mix(c,29+pigment*.31,gauss(b-.199,.031)*.88)
        c=mix(c,160+pigment,band(b-.144,.025,.022)*.74)
        c-=28*fuzz(b-.815,.05)
        c=self.white(c,band(t-.171+.009*self.long,.011,.015),.05+self.fleck+.52*self.wet)
        c=mix(c,76+pigment*.83,fuzz(.105-b,.031))
        c=mix(c,192+pigment*.74,fuzz(.046-b,.021))
        c+=22*gauss(b-.137,.03)
        c=self.white(c,band(b-.108,.028,.029),.36+self.dry*.81)
        c=self.white(c,band(t-.015+self.dry*.009,.011,.01),.25+self.wet)
        # Broad lost-and-found dry edges on the side corners.
        c+=50*gauss(k-2.13,.23)+19*gauss(k-3.61,.34)+39*gauss(b-.937,.068)
        c=self.white(c,band(k-2.10,.108,.063),.22+self.long*.79+self.wet*.7)
        c=self.white(c,band(k-3.62,.072,.06),-.36+self.wet+.5*self.long)
        c=self.white(c,band(b-.962,.042,.017),.57+self.dry)
        # Dish-shaped hammer bites, crimp scars and their broken lower lips.
        c=self.white(c,gauss(k-2.55,.56),fuzz(scuff-102,30)-.53+.31*self.wet)
        c=mix(c,35+pigment*.31,fuzz(b-.978,.022)*.84)
        rng=np.random.default_rng(719)
        for i in range(78):
            X,Y=rng.uniform(0,16),rng.uniform(.10,.88)
            if abs(X-4)<.84 and Y<.47: continue
            w=rng.uniform(.042,.175)
            h=rng.uniform(.028,.089)
            dx=(x-X)/w
            dy=(t-Y)/h+dx*rng.uniform(-.85,.85)
            z=np.hypot(dx,dy)+.096*self.fleck
            c=mix(c,c*.22,fuzz(.79-z,.29)*clamp(dy+.35)*.93)
            c=mix(c,235,band(z-.89,.112,.19)*clamp(-dy+.15)*.85)
        # Clusters of broken casting flaws, rubbed bright on the burr.
        for A,B,V,H in [(2.72,.303,.63,.051),(4.97,.396,.27,.036),(3.88,.225,.56,.029),(5.12,.565,.07,-.13),
                        (10.58,.299,.88,.133),(12.81,.245,.36,.031),(3.02,.285,.21,.017),(13.14,.471,.121,.108)]:
            g=self.line(x,t,(A,B),(A+V,B+H),.006)+self.line(x,t,(A+.02,B+.003),(A+V*.42,B+H*.4),.01)
            c=mix(c,31,g*fuzz(.3+self.long,.3))
            c=self.white(c,self.line(x,t,(A,B-.011),(A+V,B+H-.011),.009),.22+self.long)
        X=(a+.009*self.fleck)/.622
        Y=(t-.345+.004*self.fleck-.006*a)/.119
        c=mix(c,247,front*self.balance(X-.019,Y+.055)*.9)
        c=mix(c,22+.13*pigment,front*self.balance(X,Y)*fuzz(.82+self.fleck*.62,.48))
        # The two sets reverse on the far shoulder, continuing over the crown.
        shade=fuzz(t-.78,.12)*gauss(a,.77)
        c=mix(c,c*.38,shade)
        for sign,count,thick in [(-1,2,.041),(1,3,.035)]:
            A=a*sign*np.where(front,1,-1)
            h=.68+.19*A+(.017*sin(2.0*A+.83*sign)+.004*sin(6*A+.6))*clamp(1.77-.88*abs(A-.22))
            d=t-h
            c=mix(c,13+pigment*.16,gauss(d+.03,.118)*.89)
            for i in range(count):
                g=d-(i-(count-1)/2)*(thick*2.02+.003*sin(A*4+i))+.007*sin(3*A+2*i)
                c=self.hawser(c,g,A*(3.35 if count==2 else 3.79)+i*.42+t*1.52+.319*g/thick,thick,1.09-.15*(da>2.65)+.114*sin(A*3))
        return c

    def table(self,sole):
        x,y=self.x-.5,self.y-.5
        w=abs(x);h=abs(y)
        r=np.hypot(x,y*.74)
        p=self.metal()
        if sole:
            c=182+p-153*gauss(r,.233)
            c=self.white(c,band(r-.37,.062,.058),.17+self.dry)
            c-=84*gauss(r-.16,.043)
            for sign,n in [(-1,3),(1,2)]:
                spacing=.091 if n==2 else .069
                for s in [-1,1]:
                    start=s*(.114+.012*gauss(w-.26,.061)-.066*gauss(w,.135))
                    for i in range(n):
                        d=y-start-(i-(n-1)*.5)*spacing
                        c=np.where(sign*x>0,self.hawser(c,d,18*x+i*.34+y*4,spacing*.503,.79+.105*self.wet),c)
            c=mix(c,24+6*self.wet,fuzz(.16-r,.046))
            c=mix(c,92+p*.58,fuzz(w-.452,.049)*fuzz(.257-h,.046)*.42)
            return c
        else:
            c=84+p+16*self.wet-71*gauss(np.hypot((w-.226)*1.2,y*.96),.198)
            c=self.white(c,band(h-.379,.025,.043),.06+self.dry)
            c=mix(c,22+6*self.wet,fuzz(h-.43,.033))
            for sign,n in [(-1,2),(1,3)]:
                for i in range(n):
                    spacing=.078 if n==2 else .057
                    d=x*sign-.376+.237*y*y-spacing*(i-.5*(n-1))-.005*sin(y*11+i)
                    c=self.hawser(c,d,y*14+i*.43,spacing*.508,.90+.10*self.wet)
            return c
    def bow(self,small=False):
        x=self.x;u=self.y*TAU
        dist=np.minimum(x,1-x)
        d=self.y+self.drag*.009
        pig=(paper(3,self.y,.96*x)-114)*.72+(paper(0,self.x,self.y)-113)*.38+6*self.fleck
        c=63+48*cos(u-.32)*sin(pi*x)+13*sin(u*2)+11*cos(6*x)+pig*.76
        c+=.52*(paper(1,self.y*1.09+.08*x,x*1.58)-54)+8*self.wet
        c+=28*gauss(circ(d-.188),.087)*gauss(x-.31,.23)
        c+=32*gauss(circ(d-.72),.073)+16*gauss(d-.49,.04)
        c+=29*gauss(circ(d-.109),.083)*gauss(x-.341,.083)
        c=mix(c,c*.41,gauss(circ(d-.372),.064))
        for f in [.19,.295,.312,.55,.916]:
            c=mix(c,32,band(x-f+.24*circ(d),.007,.005)*gauss(circ(d-.102),.079)*fuzz(.18+self.long,.5))
            c=self.white(c,band(x-f+.24*circ(d)-.01,.004,.006)*gauss(circ(d-.102),.095),.11+self.long)
        c=mix(c,23+pig*.31,gauss(dist,.095))
        c+=58*gauss(circ(d),.09)
        for g in [.043,.86,.18,.697,.48]:
            c=self.white(c,band(circ(d-g+.012*self.wet),.022,.032),-.47+self.dry+.51*self.wet+.34*cos(4*x-1.4))
        c=self.white(c,gauss(circ(d),.062),.12+self.dry+.46*sin(TAU*x))
        return c
    def timber(self):
        x,y=self.x,self.y
        z=x*1350-250
        t=circ(y,.5)
        p=paper(2,(y*1.79+.018*sin(15*x)),2.8*(1-x))
        c=38+(p-51)*.88+35*gauss(t-.118,.066)+13*self.drag+6*self.smudge
        c+=10*gauss(z,135)
        c+=28*gauss(t,.057)+10*gauss(t+.147,.012)
        c=self.white(c,band(circ(t-.044+.008*self.drag,.5),.039,.024),.35+self.wet+.47*self.drag,.95)
        c=self.white(c,band(circ(t+.050+.006*self.dry,.5),.021,.02),.055+self.drag+.3*self.smudge,.73)
        c=mix(c,25+p*.17,fuzz(-212-z,.8)+fuzz(z-969,11))
        c+=16*gauss(z-225,78)*fuzz(self.drag,.39)+12*gauss(z-649,86)
        c+=19*gauss(t-.215,.022)*fuzz(self.drag+.21,.43)
        c+=85*gauss(z+238+self.drag*2,4.5)+22*gauss(z+224,6)
        c=self.white(c,band(z+239+self.dry*2,3,2),.47+self.wet)
        # Light lashings and a large frapped collar under the bell.
        for start,n,r,pitch in [(-166,2,7.5,7),(424,3,7.1,7.7),(984,5,10,14)]:
            for i in range(n):
                d=z-start-i*(r*1.94)-sin(TAU*y+.62*i)*(r*.63)
                c=self.hawser(c,d,y*pitch+.26*i,r,.98+.22*cos(TAU*t*2-1))
        for i in [0,1]:
            c=self.hawser(c,z-1048-i*20-35*sin(TAU*y+.75),14*y+.4*i,10.8,1.04)
        c=self.hawser(c,z-1073+14*sin(TAU*y*2-.36),12*y+.004*z,9.7,.74)
        return mix(c,c*.25,fuzz(z-1088,20))
    def iron(self):
        x,y=self.x,self.y
        z=x*1860-494
        p=(paper(1,y*1.6,2.1*x)-63)*.59+self.fleck*6
        t=circ(y,.5)
        c=29+11*gauss(z,175)+p+11*self.drag
        c+=47*gauss(t,.065)+27*gauss(t-.173,.027)
        c=self.white(c,band(circ(t-.040+.007*self.dry,.5),.031,.022),.54+self.drag+.31*self.wet,.95)
        c=self.white(c,band(circ(t+.052+.007*self.dry,.5),.019,.018),.06+self.wet+.4*self.dry,.8)
        scar=z+399+5.8*sin(TAU*y+.31)+1.41*self.dry
        c+=46*gauss(scar,12)+133*gauss(scar,5.6)
        c-=34*band(scar-9,2.5,3)
        c=self.white(c,band(scar+3,1.8,2.4),.36+self.dry)
        c+=72*gauss(z+482,5)
        # Longer fifth cut, with the burr catching the paper.
        q=(z+288)/43
        k=abs(circ(np.round(q),5))==0
        dist=circ(q)+.045*self.dry+.021*sin(y*31+x*13)
        where=band(circ(y-.225,.5),np.where(k,.154,.067),.021)*fuzz(z+303,3)*fuzz(1343-z,3)
        c=mix(c,11,where*band(dist+.073,.143,.055))
        c=mix(c,244+5*self.fleck,where*band(dist-.032,np.where(k,.094,.065),.055))
        c=mix(c,218,band(circ(y-.228,.5),.032,.031)*band(abs(dist)-.32,.056,.08)*where*k)
        c=mix(c,16+8*self.wet,gauss(z+356,25))
        for j in [-1,0,1]:
            c=self.hawser(c,z+356-j*15+5*sin(TAU*y+j*.58),8*y+j*.37,8,.98)
        c=self.hawser(c,z+353+16*sin(TAU*y+2),8*y,8,.88)
        c+=157*gauss(z-1310+self.dry*2,8)
        c=mix(c,45+1.2*p,clamp((z-1321)/11))
        c+=116*gauss(z-1351+self.dry*2,5)*gauss(circ(t-.22,.5),.059)
        c+=124*gauss(t,.079)*fuzz(z-1302,7)
        c+=100*gauss(t-.175,.054)*fuzz(z-1299,6)
        c+=50*gauss(t+.201,.033)*fuzz(z-1299,5)
        rho=np.hypot((z-1349)/12,circ(y-.25,.5)/.104)
        c=mix(c,15,band(rho,1.26,.21))
        c=mix(c,80+5*self.dry+43*clamp((z-1349)/9),band(rho,.82,.19))
        c=mix(c,230,band(rho-.72,.15,.15)*fuzz(z-1344,3))
        for Z in [-466,-434]:
            c=mix(c,218+9*self.dry,band(z-Z+self.dry*1.2,3.8,2)*band(circ(y-.23,.5),.061,.023))
        return c
    def point(self):
        x,y=self.x,self.y
        
        w=np.where(y<.5,y*2,2-y*2)
        p=(paper(1,y,1-x)-64)*.41+(paper(3,2*w,x)-108)*.32
        k=w+self.drag*.016
        v=192+p*.78+6*self.dry
        v=mix(v,27+p*.55,fuzz(k-.54,.012))
        v=mix(v,92+p,fuzz(k-.708,.06))
        v=mix(v,206+p*.68,fuzz(k-.834,.028))
        v=mix(v,242+6*self.fleck,fuzz(.23-k,.017))
        v+=25*band(k-.51,.013,.015)
        v=self.white(v,band(k-.793,.025,.035),.38+self.drag)
        v=mix(v,38+p*.66,fuzz(.059-x+.043*self.wet+.024*self.dry,.05))
        v=mix(v,38+p*.52,fuzz(k-.916+.025*self.drag,.056))
        v=self.white(v,band(k-.878,.026,.035),.33+self.drag)
        for X,W,L in [(.198,.009,.36),(.251,.004,.20),(.574,.006,.14),(.89,.011,.27)]:
            v=mix(v,43+p,band(x-X+.146*w,W,.009)*fuzz(L-w+.048*self.wet,.032)*.85)
        v=mix(v,215+p,band(k-.656,.014,.013)*gauss(x-.42,.209))
        v=mix(v,98+p,band(k-.359,.009,.016)*gauss(x-.27,.11))
        return v
    def pins(self):
        x,y=self.x,self.y
        c=41+29*cos((y-.731)*TAU)+(paper(1,y,x)-64)*.6
        c+=34*gauss(x-.702,.04)+58*gauss(x-.18,.05)
        c+=48*gauss(x-.612,.028)
        c=mix(c,20+8*self.fleck,band(x-.561,.036,.044))
        c+=36*gauss(y-.263,.071)
        c=mix(c,14+5*self.fleck,gauss(x-.636,.021))
        c=mix(c,20+6*self.fleck,gauss(x-.026,.067))
        c+=11*self.long+6*self.wet
        c+=31*gauss(y-.133,.043)*gauss(x-.38,.203)
        c=mix(c,23,band(x-.276-.33*circ(y),.014,.014)*fuzz(.139-abs(circ(y)),.095))
        c=self.white(c,band(y-.694+.023*self.drag,.065,.079),.61+self.drag)
        c=self.white(c,band(x-.706+.012*self.long,.02,.028),.43+self.long)
        return mix(c,127+32*self.dry,fuzz(x-.85,.03))
    def cord(self):
        x,y=self.x,self.y
        r=circ(y)
        d=circ(x*21+2*y+.035*self.drag)
        c=120+27*cos(TAU*r+2)+16*self.wet+17*self.fleck
        c=mix(c,25,band(abs(d)-.5,.081,.085))
        c+=77*gauss(d-.257,.141)
        c=self.white(c,band(r+.39,.067,.076),.23+self.drag)
        c*=.81+.19*sin(6*x+1.2)
        c=mix(c,64+7*self.wet,.5*gauss(x-.02,.052)+.39*gauss(x-.99,.056))
        return c
    def chain(self):
        x,y=self.x,self.y
        p=21*self.wet+13*self.drag
        c=68+44*cos(TAU*y)+p+28*cos(TAU*x*2)+.37*(paper(0,x,y)-119)
        c+=48*gauss(y-.58,.11)+37*gauss(y-.76,.083)
        c=mix(c,c*.61,gauss(circ(x,.5),.081))
        c=self.white(c,band(circ(y-.33+.016*self.dry),.041,.043),.11+self.dry)
        c+=28*gauss(circ(y-.406),.04)*fuzz(self.drag-.05,.54)
        c=self.white(c,band(circ(y-.029+.02*self.dry),.071,.043),.22+self.wet+.59*self.dry)
        return self.white(c,gauss(y-.694,.094),.27+self.drag)
    def end(self):
        r=np.hypot(self.x-.5,self.y-.5)
        return 36+23*self.wet+51*gauss(r-.43,.06)+37*sin(62*r+self.dry)
def bake():
    global src
    src=read_source()
    print("Swatches",[[round(float(tex.mean())) for tex in np.split(row,2,axis=1)] for row in np.split(src,2)])
    plate=np.full((512,512),60.)
    funcs={'bell':Wash.bell,'crown':lambda s:s.table(False),'sole':lambda s:s.table(True),'bow':Wash.bow,
         'oak':Wash.timber,'iron':Wash.iron,'blade':Wash.point,'pinL':Wash.pins,'pinR':Wash.pins,
         'smallbow':lambda s:s.bow(True),'lanyard':Wash.cord,'chain1':Wash.chain,'chain2':Wash.chain,'chain3':Wash.chain,
         'end1':Wash.end}
    for name,(x,y,X,Y) in areas.items():
        w=X-x;h=Y-y;s=3
        v,u=np.mgrid[:h*s,:w*s]
        sheet=Wash(name,(u+.5)/(w*s),(v+.5)/(h*s))
        vals=np.clip(funcs[name](sheet),12,249).reshape(h,s,w,s).mean(axis=(1,3))
        # The single cut down the narrow left cheek closes in the brush.
        if name == 'bell':
            for i in range(13):
                blend=.5*(1-(i/13)**.8)
                left=vals[:,i].copy()
                right=vals[:,-1-i].copy()
                vals[:,i]=mix(left,right,blend)
                vals[:,-1-i]=mix(right,left,blend)
        # Slight bristle contrast to carry through linear filtering.
        soft=np.pad(vals,1,mode='edge')
        blur=(soft[1:-1,:-2]+soft[1:-1,2:]+soft[2:,1:-1]+soft[:-2,1:-1])*.25
        vals=np.clip(vals+.29*(vals-blur),11,250)
        plate[y-5:Y+5,x-5:X+5]=np.pad(vals,5,mode='edge')
    # A hint of warm paper, fully achromatic darks.
    a=plate/255
    pixels=np.stack([a+.014*sin(pi*a),a,a-.022*sin(pi*a),np.ones_like(a)],axis=2)
    img=bpy.data.images.new('Weighing gate',512,512)
    img.colorspace_settings.name='Non-Color'
    img.pixels.foreach_set(pixels[::-1].astype('f').flatten())
    img.update()
    sc=bpy.context.scene
    sc.display_settings.display_device='sRGB'
    sc.view_settings.view_transform='Raw'
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=98
    sc.render.image_settings.color_mode='RGB'
    sc.render.dither_intensity=0
    img.save_render(os.path.abspath('tmp/ink.jpg'),scene=sc)
    bpy.data.images.remove(img)
    sc.view_settings.view_transform='Standard'
