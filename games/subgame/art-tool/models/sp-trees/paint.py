"""Paint in cylindrical coordinates. Rects are in pixels from the lower left.
Every unwrap gets a gutter, extended in its own colours before compression.
"""
import numpy as np
from numpy import sin, cos, pi, exp, sqrt, maximum, minimum, abs
import bpy

tiles = {
    'fir':(0,0,1024,320),
    'snow':(0,320,624,208),'sash':(624,320,400,208),
    'bark':(0,528,496,224),'stone':(496,528,528,224),
    'holly':(0,752,512,272),'birch':(512,752,232,272),
    'cut':(744,752,128,128),'bulb':(872,752,76,128),'leaf':(948,752,76,128),
    'cuff':(744,880,280,144)
}
pad=6
def uv(tile,u,v):
    x,y,w,h=tiles[tile]
    return ((x+pad+(w-2*pad)*u)/1024,(y+pad+(h-2*pad)*v)/1024)
def col(h):
    if not isinstance(h,str):return h
    return np.array(list(bytes.fromhex(h)),np.float32)
def C(t):
    return np.clip(t,0,1)
def T(a,b,t):
    f=C((t-a)/(b-a))
    return f*f*(3.-2*f)
def G(t):
    return exp(-t*t)
def E(t):
    return np.asarray(t)[...,None]
def mix(a,b,t):
    return col(a)+(col(b)-col(a))*E(C(t))
def add(a,t):
    return col(a)*E(t)
def loop(x):
    return (x+.5)%1.-.5
def noise(x,y,n,m,r):
    a=r.normal(size=(m+2,n)).astype(np.float32)
    xx=x*n
    yy=y*m
    i=xx.astype('i')
    j=yy.astype('i')
    u=T(0,1,xx-i)
    v=T(0,1,yy-j)
    b=a[j,i%n]*(1-u)+a[j,(i+1)%n]*u
    c=a[j+1,i%n]*(1-u)+a[j+1,(i+1)%n]*u
    return b*(1-v)+c*v
tau=2*pi

class Brush:
    def __init__(self,w,h,seed):
        r=self.r=np.random.default_rng(seed)
        self.w=w
        self.h=h
        self.y,self.x=np.mgrid[0:h,0:w].astype('f')+.5
        self.y/=h
        self.x/=w
        self.a=(self.x-.5)*tau
        self.l=cos(self.a+.87)
        self.sun=T(-.78,.93,self.l)
        self.wash=sum(noise(self.x,self.y,max(3,w//k),max(2,h//k),r)*s for k,s in [(43,.56),(21,.45),(10,.30),(5,.23),(2,.15)])
        self.grain=r.normal(0,1.6,(h,w)).astype('f')
        self.dust=noise(self.x,self.y,w//3,h//6,r)
    def sprinkle(self,b,low,hi,n,scale=1):
        # Small indentations and occasional flecks of mica on the surface.
        r=self.r
        for i in range(n):
            xx=r.random()
            yy=r.uniform(low,hi)
            s=r.uniform(2.3,6)*scale
            box=int(s*3)+1
            iy,ix=int(yy*self.h),int(xx*self.w)
            sl=np.s_[max(0,iy-box):iy+box+1,max(0,ix-box):ix+box+1]
            x=(self.x[sl]-xx)*self.w/s
            y=(self.y[sl]-yy)*self.h/s
            y=(y-x*r.uniform(-.38,.38))*1.44
            d=x*x+y*y
            z=b[sl]
            if i%4==0:
                z=mix(z,'9f5892',exp(-1.5*d)*C(.22+y*.14-x*.1))
                z=mix(z,'fffadb',G((sqrt(d)-1)*3.2)*C(.13-y*.25+x*.1))
            else:
                z=mix(z,'ffe9b7',exp(-d*.44)*.3)
                z=mix(z,'fffef1',exp(-d*5)*1.5)
                if i%5==1:
                    z=mix(z,'fffde4', C(1-abs(x)*3-abs(y)*.47)+C(1-abs(y)*2.4-abs(x)*.66))
                if i%3==1:
                    z=mix(z,'fffde2',G((x-.98)*4)*G((y-.7)*4)*1.45)
            b[sl]=z
        return b
    def snow(self,p,kind):
        a,y,x=self.a,self.y,self.x
        l=self.l
        roll=(.55*cos(6*a+1.3*sin(3*a))+.29*cos(10*a+1)+.15*cos(14*a-2))
        roll*=G((p-.48)*2.7)
        # The lower turn picks up a rosy bounce from the ground.
        k=p+.052*roll+.012*self.wash
        f=.35+l*.38+.25*k+.11*roll+.036*self.wash
        b=mix('8185c9','b5ace9',f*2.6+.2)
        b=mix(b,'f6b9b8',T(.17,.57,f))
        b=mix(b,'ffdcaf',T(.49,.81,f))
        b=mix(b,'fff3cb',T(.74,1.1,f))
        b=mix(b,'ffeed7',T(.49,.97,k)*.476)
        b=mix(b,mix('ac73ab','e78d72',self.sun),T(.426,.063,k)*.66)
        b=mix(b,mix('6d5795','b96555',self.sun),T(.21,-.018,k)*.75)
        b+=E(10*G((k-.39)*9)+4*self.wash+1.3*self.dust)
        if kind=='fir':
            b=mix(b,mix('675084','a9606e',self.sun),T(.633,.995,p)*.996)
        if kind in ('snow','cuff'):
            b=mix(b,'ffdfc9',T(.68,1,p)*.78)
        return b
    def plumage(self,shrub=False):
        a,y,x=self.a,self.y,self.x
        r=self.r
        b=mix('112440','374329',self.sun)
        if shrub:
            layers=[(13,.00,.39),(16,.19,.58),(14,.4,.79),(13,.59,.95)]
        else:
            layers=[(24,.015,.212),(29,.103,.343),(25,.238,.42)]
        for k,(cnt,lo,hi) in enumerate(layers):
            for i in r.permutation(cnt):
                m=(i+r.uniform(-.15,.15)+k*.33)/cnt
                width=r.uniform(.58,.86)/cnt
                length=(hi-lo)*r.uniform(.81,1.14)
                tip=lo+r.uniform(-.14,.19)*length+.05*length*sin(m*tau*6)
                skew=r.uniform(-.75,.75)-sin(m*7*tau+k)*.44
                q=loop(x-m)
                # Only visit this leaf's bounding box.
                mask=(abs(q)<width*2.6)&(y>tip-.24*length)&(y<tip+1.1*length)
                v=(y[mask]-tip)/length
                u=q[mask]/width-skew*(v-.4)-.22*sin(pi*v)
                t=2*v-1
                d=sqrt(u*u*(.73+.6*v)+t*t)
                f=self.sun[mask]
                proj=.5+.42*f+r.uniform(-.13,.14)-.27*u-.085*t
                shade='14404a' if not shrub else '10304b'
                warm=r.random()
                base=mix(shade,'3c815c' if warm<.6 else '25877e',proj)
                base=mix(base,'b4b736' if warm<.6 else '79bd55',C(proj-.46)*f*1.28)
                if shrub:base=mix(base,'2ba397',.42*C(1-u)*(.4+f))
                rim=T(.48,.99,d)
                base*=E(1-.46*rim-.21*T(.64,.98,v))
                base+=add('ffdf84',G((d-.845)*12)*C(-u*.20-t*.11)*(.16+.84*f))
                # Short and long wool strokes curl with the leaf.
                for j in range(-1,2):
                    dx=u-(.415*j*(.6+.63*sin(v*pi))-.12)
                    h=r.uniform(.28,.53)
                    dv=(v-h)/r.uniform(.23,.43)
                    s=dx/(.079+.04*sin(v*pi))
                    base=mix(base,'142736',.52*G((dx-.105)*11)*G(dv))
                    base=mix(base,'ffdf55' if warm<.6 else '97e682',T(1.5,.24,s*s+dv*dv)*(.21+.36*f))
                if shrub:
                    base=mix(base,'bbefa4',G((u+.09)*13)*T(.04,.3,v)*T(.93,.64,v)*.76)
                    veins=G(sin((v+.19*abs(u))*pi*4)*6)*T(.098,.34,abs(u))*T(.9,.66,abs(u))
                    base=mix(base,'b7dc70',veins*.37)
                shadow=G((d-1)*4)*C(1.4+u*.6)*.81
                b[mask]=mix(mix(b[mask],'112338',shadow),base,T(1.03,.935,d))
        return b
    def fir(self):
        a,y=self.a,self.y
        b=self.plumage()
        edge=.349+.021*cos(7*a+.65*sin(4*a))+.017*sin(13*a-.4)+.009*cos(18*a)+.0025*self.wash
        e=y-edge
        b=mix(b,'18213b',.58*T(-.102,-.005,e)+.24*T(.14,.039,y))
        p=(y-.34)/.66-(edge-.349)*1.45*G(e*6)
        b+=add('ffc133',.092*self.sun*G((y-.207)*17))
        s=self.snow(p,'fir')
        self.sprinkle(s,.397,.899,161)
        b=mix(b,'162039',.78*T(.115,.036,y))
        return mix(b,s,T(-.006,.005,e))
    def snowcap(self,cuff=False):
        y,x,a=self.y,self.x,self.a
        if cuff:
            p=.203+.409*sin(pi*C((y-.12)*1.23))+.03*self.wash
            b=self.snow(p,'cuff')
            b=mix(b,mix('ac91be','d18d7f',self.sun),T(.682,1,y)*.995)
            return self.sprinkle(b,.31,.77,22,.67)
        p=y+.03*sin(5*a)*sin(pi*y)+.04*cos(8*a+1)*sin(pi*y)
        b=self.snow(p,'snow')
        return self.sprinkle(b,.19,.95,104)
    def bark(self):
        a,y,x=self.a,self.y,self.x
        l=self.l
        w=self.wash
        # Thick sinewy channels, pulled around the knots.
        knobs=[(.455,.5,.055,.16),(.17,.67,.03,.095),(.78,.295,.048,.14),(.913,.746,.029,.11)]
        u=x+.014*sin(y*6+3*a)+.006*sin(y*11+5*a)+.002*w
        for X,Y,W,H in knobs:
            dx=loop(x-X)/W
            dy=(y-Y)/H
            u-=.51*dx*W*exp(-.36*(dx*dx+dy*dy))
        m=cos(tau*12*u+.87*sin(u*5*tau))
        l=l+.25*m+.08*sin(7*a)+.076*w
        b=mix('482138','994035',T(-1.34,1,l))
        b=mix(b,'e47734',T(.04,1.15,l))
        b=mix(b,'ffb24e',T(.96,1.47,l))
        b+=E(6*w+2*self.dust+4*sin(u*tau*43)+3*sin(u*tau*87+6*y))
        for i in range(36):
            v=loop(u-i/36)
            mid=self.r.random()
            h=self.r.uniform(.14,.76)
            f=C(1-((y-mid)/h)**2)
            g=.001+f*self.r.uniform(.002,.007)
            if i%3==1:g*=1.37
            b=mix(b,'452039',f*G(v/g)*.89)
            b=mix(b,'ffd06b',f*G((v+g*1.39)/(.52*g))*(.07+.48*self.sun))
            b=mix(b,'ffdda1',.43*f*G((v-g*1.79)/.0024)*G((y-mid)/.109))
        for X,Y,W,H in knobs:
            u=loop(x-X)/W
            v=(y-Y)/H
            d=sqrt((u+.25*v)**2+v*v)+.03*w
            b=mix(b,'ffb256',.63*G((d-1.15)*6)*C(.5+u*.63-v*.4))
            b=mix(b,'5c2533',.75*G((d-.96)*7)+.6*G((d-.63)*9))
            b=mix(b,'391e30',.94*T(.54,.31,d))
        return mix(b,'3e2239',T(.29,-.03,y)*.47+T(.69,1.06,y)*.53)
    def sash(self):
        a,y,x=self.a,self.y,self.x
        # Draped double piping and woven lozenges.
        b=self.snow(.208+y*.36,'sash')
        p=6*a
        v=(y-(.47+.146*cos(p)+.019*sin(2*p)))*.744
        f=abs(v)
        b=mix(b,'993058',.58*G((v+.164)/.108))
        g=mix('a4082a','ff4222',self.sun*.84+.17*cos(p*2)+.15)
        g+=E(26*G((v-.1)/.045)-27*G((v+.154)/.042)+3*self.dust)
        g=mix(g,'ffbd40',T(.023,.003,abs(f-.123)))
        kite=abs(loop(30*x))+.33*abs(v)/.087
        g=mix(g,'ffdf7e',T(.34,.23,kite))
        b=mix(b,g,T(.183,.159,f))
        # A rosette gathers the ribbon over each lantern.
        u=loop(x*6)/.137
        v=(y-.61)/.284
        d=sqrt(u*u+v*v)
        b=mix(b,'721132',.746*G((d-.87)*4.45))
        cord=mix('812241','fa4531',C(.66+.34*v-.36*u))
        cord=mix(cord,'ffdb74',T(.112,.034,abs(d-.76)))
        b=mix(b,cord,T(1.008,.886,d))
        return mix(b,'ffdd62',T(.479,.398,abs(u)+.73*abs(v)))
    def bulb(self):
        x,y=self.x,self.y
        b=mix('cb3319','ffa40b',C(.767+.38*self.l-abs(y-.5)*1.53))
        b=mix(b,'fff99e',G((y-.46)*2.8)*(.79+.24*self.l))
        b=mix(b,'fff9d9',G((x-.4)*7)*G((y-.63)*6)*1.6)
        b=mix(b,'fffcec',G((x-.58)*23)*G((y-.67)*15)*1.6)
        return mix(b,mix('902032','d97514',self.sun),T(.812,.835,y))
    def projection(self,skin):
        """Raster the sculpt back into the chart, to stamp the berries at
        a constant physical radius even across changes in slope."""
        pos=np.zeros((self.h,self.w,3),'f')
        lo=np.array(uv('holly',0,0))
        extent=np.array(uv('holly',1,1))-lo
        for tri,st in zip(skin.faces,skin.maps):
            coords=(np.array(st)-lo)/extent*[self.w,self.h]-.5
            if coords.min()<-1 or coords.max(0)[1]>self.h:continue
            xl,yl=np.maximum(0,np.floor(coords.min(0)).astype(int))
            xh,yh=np.minimum([self.w,self.h],np.ceil(coords.max(0)).astype(int)+1)
            if xh<=xl or yh<=yl:continue
            p,q,r=coords
            v,u=np.mgrid[yl:yh,xl:xh]
            det=(q[0]-p[0])*(r[1]-p[1])-(r[0]-p[0])*(q[1]-p[1])
            b=((u-p[0])*(r[1]-p[1])-(v-p[1])*(r[0]-p[0]))/det
            c=((v-p[1])*(q[0]-p[0])-(u-p[0])*(q[1]-p[1]))/det
            mask=(b>=-1e-5)&(c>=-1e-5)&(b+c<=1.00001)
            a0,b0,c0=[np.array(skin.verts[j]) for j in tri]
            pos[v[mask],u[mask]]=a0+E(b[mask])*(b0-a0)+E(c[mask])*(c0-a0)
        return pos
    def holly(self):
        position=self.projection(self.shrub)

        x,y,a=self.x,self.y,self.a
        r=self.r
        b=self.plumage(True)
        b=mix(b,'19213d',.62*T(.75,1,y)+.38*T(.25,0,y))
        # Vary the number, size and angle of the fruit in each bunch.
        for cx,cy,mul,tilt,N in [(.08,.37,.85,.72,3),(.168,.588,.924,-.32,2),
                      (.248,.31,.95,-.45,2),(.354,.557,.908,.37,3),
                      (.464,.408,1.177,-.35,3),(.566,.559,1.039,.17,3),(.651,.32,.88,.39,2),
                      (.736,.675,.89,-.28,3),(.859,.398,1.133,.35,3),(.957,.575,.972,.32,3)]:
            center=position[int(cy*self.h),int(cx*self.w)]
            ax,ay=center[:2]
            length=sqrt(ax*ax+ay*ay)
            ay/=length
            ax/=length
            px,py,pz=np.moveaxis(position-center,-1,0)
            around=-ay*px+ax*py
            depth=px*ax+py*ay
            elev=(pz*.982-depth*.189)
            for j,(dx,dy) in enumerate([(-.91,.41),(.9,.45),(.175,-.99)][:N]):
                dx,dy=cos(tilt)*dx-sin(tilt)*dy,sin(tilt)*dx+cos(tilt)*dy
                radius=r.uniform(.94,1.073)*mul*.073
                u=(around-dx*mul*.062)/radius
                v=(elev-dy*mul*.065)/radius
                d=sqrt(u*u+v*v)+T(.101,.245,abs(depth))*2
                d+=T(.85,.94,y)+T(.089,.018,y)
                b=mix(b,'1a142b',.91*G((d-.97)*2.03))
                z=sqrt(C(1-d*d))
                light=.67*z+.51*v-.49*u
                red=mix('820934','fc2228',T(-.32,.72,light))
                red=mix(red,'ff8534',T(.58,1.0,light)*.86)
                red+=add('ff8063',.38*G((d-.868)*12)*C(-v+.31*u))
                red=mix(red,'fff6bc',G((u+.336)*4.7)*G((v-.41)*6.1)*1.76+G((u+.61)*12)*G((v-.10)*13))
                # Little star calyx inset, with a tiny rim highlight.
                ha,hb=r.uniform(.01,.56),r.uniform(-.29,.52)
                t=np.arctan2(v-hb,u-ha)
                e=sqrt((u-ha)**2+(v-hb)**2)-.045*cos(5*t)
                red=mix(red,'ffcd55',.72*G((e-.192)*16)*C((u-ha)*3-(v-hb)*4))
                red=mix(red,'6c0c31',T(.21,.054,e))
                b=mix(b,red,T(1.06,.951,d))
        return b
    def stone(self):
        a,x,y=self.a,self.x,self.y
        w=self.wash
        r=self.r
        # Gently broken planes of violet porphyry.
        def strata(x,y):
            return .51*sin(x*tau*4+y*3)+.26*cos(x*tau*9-y*4)+.23*sin(x*tau*17+y*4)
        p=y+.136*strata(x,y)+.026*w
        f=.42*self.l+.69*p+.064*w
        b=mix('463e68','79639a',T(-.52,.3,f))
        b=mix(b,'c37984',T(.18,.83,f))
        b=mix(b,'f7ab75',T(.64,1.26,f))
        b=mix(b,'65406e',T(.79,1,p)*.62)
        for v in (.23,.36,.71):
            q=y+.16*sin(a*3+v)-v+.064*cos(a*7+.25)+.02*w
            b=mix(b,'f6bf84',G(q*23)*.184)
        for X,A,B,H in [(.128,.12,.44,.52),(.2,.09,.52,.36),(.39,-.105,.79,.42),(.555,.057,.32,.53),(.83,-.14,.4,.46)]:
            y2=(y-B)/H
            t=loop(x-X)-A*H*(abs(y2-.036)-.61*abs(y2+.31)+.57*y2)+.0023*w
            g=.0003+.0046*C(1-y2*y2)
            b=mix(b,'ffc788',G((t-g*1.27)/(1.55*g))*.62*C(1-y2*y2))
            b=mix(b,'472e59',G(t/g)*.96*C(1-y2*y2))
        for _ in range(163):
            cx,cy=r.random(2)
            h=r.uniform(1.1,5.8)
            u=loop(x-cx)*self.w/h
            v=(y-cy)*self.h/(h*1.34)
            d=(u-.45*v)**2+v*v
            b=mix(b,'ffdc9b' if _%3 else '412753',T(1.4,.53,d)*r.uniform(.16,.64))
        for cx,cy in [(.1,.47),(.311,.486),(.48,.64),(.67,.37),(.844,.71)]:
            for i in range(7):
                h=r.uniform(2.2,8)
                u=loop(x-cx-r.normal(0,.019))*self.w/h
                v=(y-cy-r.normal(0,.058))*self.h/(h*1.59)
                d=sqrt(u*u+v*v)+w*.11
                b=mix(b,'633955',G((d-1.04)*3)*.73)
                b=mix(b,mix('c06238','ffce53',C(.39+v*.41-u*.44+.19*w)),T(1.06,.8,d))
                b=mix(b,'fff895',G((d-.73)*9)*C(.25+v*.35-u*.34))
        return mix(b,'492e59',T(.725,.993,y)*.884+.28*T(.32,.034,y))
    def birch(self):
        a,x,y,w=self.a,self.x,self.y,self.wash
        r=self.r
        b=mix('98648a','e2937a',T(-1.17,.12,self.l+.053*w))
        b=mix(b,'ffdeb0',T(-.41,.74,self.l+.076*w))
        b=mix(b,'fff1bf',T(.68,1,self.l+.07*w))
        b+=E(4.2*w+3.25*sin(a*9+y*6)+2*self.dust)
        for i in range(64):
            X,Y=r.random(2)
            width=r.uniform(.024,.122)
            h=r.uniform(.002,.017)
            u=loop(x-X)/width
            v=(y-Y+.005*sin(3*u)+.002*w)/h
            d=u*u+v*v
            b=mix(b,'ffe5b2',.52*G((v+.94)*1.4)*G(u))
            b=mix(b,'643041',T(1.38,.33,d)*r.uniform(.18,.73))
        for X,Y,W,h in [(.18,.13,.098,.022),(.41,.275,.157,.023),(.51,.674,.084,.046),(.267,.539,.084,.028),(.92,.36,.14,.029),(.704,.9,.121,.031),(.625,.069,.082,.027),(.792,.598,.104,.024),(.104,.874,.126,.033),(.308,.805,.063,.014)]:
            u=loop(x-X)/W
            v=(y-Y+.004*sin(u*4)+.002*w)/h
            d=abs(u)**1.25+abs(v+.44*abs(u))**1.33+.09*w
            b=mix(b,'fff3ab',.81*G((d-1.31)*2)*C(.39-v*.61))
            b=mix(b,'884338',T(1.39,.84,d))
            b=mix(b,'49233a',T(.95,.34,d))
            b=mix(b,'59243a',G((v-.24)*8)*T(1.57,.51,abs(u))*.78)
        return b
    def cut(self):
        x=self.x*2-1
        y=self.y*2-1
        a=np.arctan2(y,x)
        d=sqrt((x+.21)**2+(y-.06)**2)+.015*self.wash+.023*cos(a*5)
        b=mix('ffce6f','eb873b',.52+.32*cos(38*d-1.6*sin(d*13)))
        b=mix(b,'9c4230',.61*C((cos(d*38-1.6*sin(d*13))-.68)*3.2)+.46*G(d*7))
        b=mix(b,'84332e',T(.83,.935,x*x+y*y))
        radius=sqrt(x*x+y*y)
        return mix(b,'702538',.83*T(.829,.582,radius))
    def leaf(self):
        x,y=self.x,self.y
        b=mix('b2251d','ffb119',C(y*1.266+.19*sin(x*tau)-.24*cos(x*2*tau)))
        b=mix(b,'ffeda1',.47*G(sin(x*tau)*10)+.47*G(sin(5*pi*y-1.76*abs(sin(x*tau)))*6))
        return b

def atlas(path,shrub):
    raw=np.zeros((1024,1024,4),'f')
    for i,(name,(x,y,w,h)) in enumerate(tiles.items()):
        brush=Brush(w-2*pad,h-2*pad,37+i)
        brush.shrub=shrub
        fn=getattr(brush,{'snow':'snowcap','cuff':'snowcap'}.get(name,name),None)
        if not fn:continue
        b=fn(True) if name=='cuff' else fn()
        b=C((b+E(brush.grain))/255.)
        raw[y:y+h,x:x+w,:3]=np.pad(b,((pad,pad),(pad,pad),(0,0)),mode='edge')
    raw[:,:,3]=1
    img=bpy.data.images.new('Taffy',1024,1024,alpha=False,float_buffer=False)
    img.colorspace_settings.name='sRGB'
    # Byte images expose sRGB channel values directly.
    img.pixels.foreach_set(raw.ravel())
    img.update()
    settings=bpy.context.scene.render.image_settings
    settings.file_format='JPEG'
    settings.color_mode='RGB'
    settings.quality=97
    img.filepath_raw=path
    img.file_format='JPEG'
    img.save(quality=97)
    return bpy.data.images.load(path,check_existing=False)
