"""Reproducible colour painting in atlas space. All pigments here are sRGB."""
import numpy as np, math, random
from forms import panels, pad, tau, pi, cos, sin
SS=3
def col(x):
    return np.array([int(x[i:i+2],16) for i in (0,2,4)],float) if isinstance(x,str) else np.array(x)
def mix(a,b,t):
    return col(a)+(col(b)-col(a))*np.asarray(t)[...,None]
def ramp(x,*keys):
    t=np.array([a for a,c in keys])
    y=np.array([col(c) for a,c in keys])
    return np.stack([np.interp(x,t,v) for v in y.T],axis=-1)
def sat(v):
    return np.clip(v,0.,1.)
def smooth(v):
    x=sat(v)
    return x*x*(3-2*x)
def bell(v):
    return np.exp(-v**2)
class Canvas:
    def __init__(self,tex):
        self.tex=tex
        x,y,w,h=panels[tex]
        self.turn=tex=='cane'
        if self.turn:h,w=w,h
        self.w=(w-2*pad)*SS;self.h=(h-2*pad)*SS
        self.y,self.x=np.mgrid[0:self.h,0:self.w]
        self.x=(self.x+.5)/self.w
        self.y=(self.y+.5)/self.h
        self.rgb=np.zeros((self.h,self.w,3))
    def tri(self,a,b,c,colors,strength):
        x0,y0=np.floor(np.min([a,b,c],0)).astype(int)
        x1,y1=np.ceil(np.max([a,b,c],0)).astype(int)
        x0=max(0,x0);y0=max(0,y0);x1=min(self.w,x1);y1=min(self.h,y1)
        if x0>=x1 or y0>=y1:return
        (u,v),(s,t)=b-a,c-a
        den=u*t-v*s
        if abs(den)<.0001:return
        x=np.arange(x0,x1)[None,:]+.5-a[0]
        y=np.arange(y0,y1)[:,None]+.5-a[1]
        l=(x*t-y*s)/den
        r=(y*u-x*v)/den
        sel=(l>=-1e-7)&(r>=-1e-7)&(l+r<=1.0000001)
        if not np.any(sel):return
        dest=self.rgb[y0:y1,x0:x1]
        color=colors[0]+l[sel,None]*(colors[1]-colors[0])+r[sel,None]*(colors[2]-colors[0])
        dest[sel]=dest[sel]*(1-strength)+strength*color
    def poly(self,pts,colors,strength=1):
        vs=np.array(pts)*[self.w,self.h]
        cs=np.array([col(c) for c in colors]) if isinstance(colors,list) else np.tile(col(colors),(len(vs),1))
        for off in ([0,1] if vs[:,0].min()<0 else [0])+([-1] if vs[:,0].max()>self.w else []):
            p=vs+[off*self.w,0]
            for i in range(2,len(p)):self.tri(p[0],p[i-1],p[i],cs[[0,i-1,i]],strength)
    def lance(self,a,b,w,c1,c2,bend=0,ridge=0,alpha=1):
        # Two planes of a folded brush mark.
        dx=b[0]-a[0];dy=b[1]-a[1]
        l=math.hypot(dx*self.w,dy*self.h)+.0001
        n=np.array([-dy*self.h/l,dx*self.w*self.w/self.h/l])
        center=np.array(a)+np.array([dx,dy])*.59+n*bend
        mid=mix(c1,c2,.63)
        p=center+n*w;q=center-n*w
        for tip,color in [(a,c1),(b,c2)]:
            self.poly([tip,p,center],[color,mid-ridge*.5,mid+ridge],alpha)
            self.poly([tip,center,q],[color,mid-ridge,mid],alpha)
    def flush(self,atlas,join=True):
        x,y,w,h=panels[self.tex]
        a=self.rgb.reshape(self.h//SS,SS,self.w//SS,SS,3).mean(axis=(1,3))
        if join:
            avg=(a[:,0]+a[:,-1])/2
            for i,k in enumerate([.87,.5,.22,.05]):
                a[:,i]=mix(a[:,i],avg,k);a[:,-1-i]=mix(a[:,-1-i],avg,k)
        a=a.transpose(1,0,2) if self.turn else a[::-1]
        atlas[y:y+h,x:x+w]=np.pad(a,((pad,pad),(pad,pad),(0,0)),mode='edge')
def needles(c,snow,final):
    x,y=c.x,c.y
    f=(y-.18)/.82
    rng=random.Random(417 if final else 713)
    R=rng.uniform
    # Irregular whorls of new growth. Their edges catch yellow light.
    n=5 if final else 7
    loc=[.021,.178,.322,.474,.603,.736,.871] if not final else [.031,.254,.458,.655,.856]
    lit=[.07,.66,.32,.96,.15,.64,.26] if not final else [.4,.81,.52,.96,.34]
    if snow:lit=[.26+.55*q for q in lit]
    def palette(v):
        return ramp(v,(-.1,'0e2635'),(.06,'10373b'),(.28,'16534b'),(.46,'297052'),(.61,'538c48'),(.78,'96bc39'),(1,'c1dc49'),(1.2,'ffed77'))
    lf=.145+.035*np.sin(x*62+f*4)
    for i,mid in enumerate(loc):
        d=(x-mid+.5+.04*f*np.sin(mid*33))%1-.5
        lf+=bell(d*n*2.75)*(.155+.51*lit[i])
    val=lf*(.23+.77*smooth((1.01-f)*1.52))+.05
    if final:val=lf+.20*f
    c.rgb=palette(val)
    under=c.rgb.copy()
    for layer,(start,stop) in enumerate([(.91,-.09),(.97,.235),(1.03,.54)]):
        for i,o in enumerate(loc):
            light=lit[i]
            tilt=.043*sin(o*33)
            for j in [-3,3,-2,2,1,-1,0]:
                d=j/6/n
                y1=start+R(-.1,.13)
                y2=stop+R(-.045,.074)+abs(j)*R(.018,.048)
                a=(o-tilt*y1+d*.2,.18+.82*y1)
                b=(o-tilt*y2+d*.86+R(-.013,.013),.18+.82*y2)
                value=.49+light*.54-abs(j)*.092-layer*.158+R(-.075,.07)
                dark=.14+.16*light-.023*abs(j)
                if final:
                    dark+=.18+.23*layer
                    value+=layer*.20
                if snow:value=.35+.135*light-abs(j)*.055
                elif j<1 or j==2:value+=.10
                w=R(.16,.229)/n
                c.lance(a,b,w,palette(dark),palette(value),bend=-d*.20,ridge=R(6,20),alpha=.91)
                if (j+layer)%2==0 or j==0:
                    c.lance(mix(a,b,.45),b,w*.22,palette((value+dark)*.5),palette(value+.15),bend=-d*.05,ridge=7,alpha=.72)
    if snow:
        # Scalloped cornice, blue-violet undershadow, reflected cyan, white top.
        rim=.295+.026*np.sin(2*tau*x+.55)+.046*np.sin(7*tau*x+.4)+.019*np.sin(17*tau*x-.7)
        for i in range(23):
            d=((x-(i+R(.15,.85))/23+.5)%1-.5)
            rim-=R(.015,.098)*np.sqrt(sat(1-(d/R(.009,.031))**2))
        dx=y-rim
        light=(.065*np.cos(x*tau*3+f*2)+.083*np.sin(x*7*tau-f*2)+.035*np.sin(x*9*tau+f))
        h=dx-light*.3
        base=ramp(h,(-.1,'39688c'),(0,'689bc2'),(.059,'b5e0f3'),(.13,'e2f7ff'),(.24,'fffefa'),(.42,'e8fbff'),(.71,'b2dcf3'))
        tint=(light+(.25 if final else -.01))[...,None]*np.array([146,82,36])
        base+=tint
        c.rgb=mix(c.rgb,'112d4a',.76*smooth(1+dx/.06))
        c.rgb=mix(c.rgb,base,smooth(dx/.009))
        c.rgb+=bell((dx-.038)/.011)[...,None]*[20,24,17]
        for i in range(36 if not final else 19):
            ox=R(0,1); oy=R(.455,.88)
            c.lance((ox,oy),(ox+R(-.045,.036),oy-R(.045,.14)),R(.002,.015),'effaff','fffffb',.001,3,R(.14,.68))
        c.rgb=mix(c.rgb,'4b87aa',sat(.23-light*1.7+(y-.61)*.20)*smooth(dx/.08))
        c.rgb+=bell((dx-.132)/.092)[...,None]*[16,12,4]
        for j in range(15):
            q=j/15+.018
            d=R(.11,.37)
            c.lance((q,1),(q+R(-.08,.056),.43),R(.02,.055),'5b82b2','92d4f1',.009,16,d)
            c.lance((q,.65),(q+R(-.026,.041),.39),.017,'fdfffc','fbffff',.006,3,R(.1,.6))
        if not final:
            edge=.96+.046*np.sin(x*7*tau+.6)+.035*np.sin(x*13*tau)
            c.rgb=mix(c.rgb,'376991',.91*smooth(1+(y-edge)*3.95))
            c.rgb=mix(c.rgb,'173654',.76*smooth(1+(y-edge)*12))
    elif not final:
        c.rgb=mix(c.rgb,'102c35',.93*smooth((y-.67)/.33))
    if not snow:
        c.rgb+=smooth(1-np.abs(y-.23)/.24)[...,None]*np.array([19,15,3])
        c.rgb+=bell((x-.39)/.2)[...,None]*[12,9,2]
    if final:
        c.rgb=mix(c.rgb,'fffef5' if snow else 'd3e85c',smooth((y-.72)/.277))
    c.rgb=mix(under*.64+[0,8,10],c.rgb,smooth((y-.04)/.14))
    c.rgb=mix(c.rgb,'143249' if snow else '0d2a34',smooth((.115-y)/.115))
def bark(c):
    x,y=c.x,c.y
    rng=random.Random(151)
    R=rng.uniform
    def wood(v):
        return ramp(v,(0,'271a2b'),(.18,'482636'),(.3,'6b3734'),(.49,'915035'),(.65,'b66d3b'),(.86,'e69a50'),(1.1,'ffcf76'))
    def lum(u):
        return .45+.18*np.sin(tau*(u-.01))-.063*np.cos(4*tau*u)+.075*np.sin(6*tau*u)
    xx=x+.045*np.sin(y*6+tau*x)+.018*np.sin(14*y+3*tau*x)
    c.rgb=wood(lum(xx)+.094*np.cos(xx*tau*10+y*3))
    for i in range(23):
        ox=i/23
        cy=R(.33,.77)
        off=R(-.037,.036)
        w=R(.021,.065)
        l=lum(ox)
        a=(ox-R(.01,.109),R(-.45,.13));p=(ox+off,cy-.13);b=(ox+R(-.17,.10),R(.82,1.25))
        c.poly([a,(p[0]+w,p[1]),b,p],[wood(l-.17),wood(l+.12),wood(l-.1),wood(l-.08)],.88)
        c.lance(a,p,.013,wood(l-.21),wood(l+.26),off*.29,10,.73)
        c.lance(p,b,.01,wood(l-.12),wood(l+.05),.019,5,.88)
    for ox,oy in [(.358,.39),(.71,.68),(.117,.66),(.885,.28)]:
        l=lum(ox)
        for w,h,d,dy in [(.065,.175,.14,.023),(.046,.137,-.24,.012),(.032,.097,.12,0),(.021,.054,-.28,-.005)]:
            c.lance((ox-.024,oy-h+dy),(ox+.053,oy+h+dy),w,wood(l+d-.08),wood(l+d+.05),.021,7,.9)
    for i in range(70):
        ox=R(0,1);oy=R(.05,.9);d=R(-.23,.20)
        c.lance((ox,oy),(ox+R(-.03,.043),oy+R(.041,.32)),R(.002,.008),wood(lum(ox)+d),wood(lum(ox)+d-.03),R(-.01,.009),6,.7)
    c.rgb=mix(c.rgb,'321f30',.67*smooth((.23-y)/.23))
    c.rgb=mix(c.rgb,'271d2a',.89*smooth((y-.62+.04*np.sin(x*tau*6))/.36))
def atlas():
    pic=np.zeros((1024,1024,3))
    for tex in panels:
        c=Canvas(tex)
        if tex in ('spruce','spire','snow','cap'):needles(c,tex in ('snow','cap'),tex in ('spire','cap'))
        elif tex=='bark':bark(c)
        elif tex in ("red","green"):crown(c,tex=="red")
        elif tex=="leaves":grass(c)
        elif tex=="cane":reed(c)
        elif tex in ("chip","spur","foot","rock"):stone(c)
        elif tex=='sole':c.rgb[:]=[49,33,44]
        c.flush(pic)
    return np.clip(pic,0,255)

def crown(c,maple):
    x,y=c.x,c.y
    rng=random.Random(55 if maple else 35)
    R=rng.uniform
    if maple:
        pal=[(-.13,'381d34'),(.04,'662033'),(.19,'942439'),(.34,'c0322b'),(.53,'e9501d'),(.735,'fc8620'),(.916,'ffb529'),(1.14,'fff08b')]
    else:
        pal=[(-.13,'0d2231'),(.04,'113d3e'),(.19,'135745'),(.34,'1e7245'),(.51,'3e903e'),(.735,'80b737'),(.94,'bfdc46'),(1.14,'f9f58b')]
    lut=ramp(np.linspace(-.2,1.25,1500),*pal)
    P=lambda t: lut[min(1499,max(0,int((t+.2)*1499/1.45)))]
    def lit(u):
        return -.066*cos((u+.046)*tau)+.106*cos((u-.31)*tau)+.048*sin(u*tau*3)
    # Large overlapping banks of foliage. Work from the occluded side out to
    # the sunny lip and finish each one with calligraphic leaf shapes.
    def sprig(x,y,a,r,t,high=False):
        v=np.array([x,y])
        def pt(d,s):
            return v+np.array([cos(a+d),sin(a+d)*2.48])*r*s
        if maple:
            ring=[(-2.56,.36),(-1.86,.22),(-1.62,.66),(-1.12,.31),(-.83,.88),(-.407,.46),
                  (0,1.24),(.333,.46),(.827,.91),(1.16,.38),(1.67,.57),(2,.26),(2.4,.39)]
            pos=[pt(d,s) for d,s in ring]
            for i in range(len(pos)-1):
                lv=.09 if i%2 else -.021
                c.poly([v,pos[i],pos[i+1]],[P(t-.127),P(t+lv),P(t+lv+.055)],.96)
            if high:
                c.lance(v,pt(0,1.1),r*.075,P(t-.07),P(t+.3),0,5)
                c.lance(pt(pi,.82),v,r*.041,P(t-.32),P(t-.08))
        else:
            for j in [-2,2,-1,1,0]:
                d=j*.374
                s=(1.2-abs(j)*.265)*R(.87,1.16)
                c.lance(v,pt(d,s),r*.201,P(t-.15),P(t+R(-.066,.16)),r*.08,8,.97)
    fy=y+.033*np.cos(5*tau*x)+.011*np.sin(x*tau*14+y*8.1)+.012*np.cos(3*tau*x+y*13)
    tone=.03+.82*fy+.142*np.sin((x-.17)*tau)+.065*np.sin(x*tau*6)
    c.rgb=ramp(tone,*pal)
    banks=[(.255,7,.115),(.421,6,.19),(.588,7,.185),(.785,6,.2),(.949,6,.17)]
    if not maple:banks=[(.238,7,.13),(.367,6,.17),(.546,7,.19),(.688,6,.163),(.892,5,.185),(.988,4,.11)]
    for k,(yy,n,h) in enumerate(banks):
        for j in range(n):
            u=(j+(.19 if k%2 else .72)+R(-.187,.17))/n
            v=yy+R(-.044,.048)
            rx=R(.57,.91)/n;ry=h*R(.7,1.24)
            t=lit(u)+v*.71+R(-.11,.123)
            # Draw a deep broken shadow beneath the main branch.
            bottom=v-ry*.63
            center=(u,bottom+.37*ry)
            for ii in range(14):
                a=(ii+.5)/14*pi
                dest=(u+cos(a)*rx*R(.58,.94),v-ry*(.17+sin(a)*R(.63,.94)))
                c.lance(center,dest,rx*.19,P(t-.12),P(t-.391),rx*.016,3,.74)
            # Fan facet strokes from the shadow line up.
            for q in [-1,1,-.72,.74,-.52,.49,-.29,.27,.064]:
                v1=v+ry*(.42-.73*q*q+R(-.21,.17))
                end=(u+q*rx*.827,v1)
                foot=(u+q*rx*.67+R(-.016,.016),bottom-h*R(.01,.33))
                T=t+.19-.19*abs(q)+R(-.092,.105)
                c.lance(foot,end,rx*R(.19,.34),P(t-.208),P(T),R(-.16,.14)*rx,R(1,12),.965)
            for ii in range(25):
                q=R(-.91,.91)
                depth=R(.03,.78)
                a=pi*.58-q*.99+R(-.47,.39)
                ox,oy=u+q*rx,v+(depth-.45-q*q*.4)*ry
                rad=R(.012,.029) if maple else R(.018,.038)
                val=t+R(-.136,.12)+.29*(depth-.28)-q*q*.18
                sprig(ox,oy,a,rad,val)
            for ii in range(5):
                q=R(-.8,.8)
                ox,oy=u+q*rx,v+(.32-abs(q)*.57)*ry
                a=pi*.51-q*1.62+R(-.43,.43)
                val=t+.238+R(-.09,.173)
                if ii==0 or (ii==1 and k>1):
                    sprig(ox,oy,a,R(.021,.034),val,True)
                else:
                    c.lance((ox,oy),(ox+.025*cos(a),oy+.074*sin(a)),.006,P(val-.16),P(val+.09),.0021,9,.89)
    # A few individual leaves kicked over in the wind.
    for i in range(64):
        u=R(0,1);v=R(.186,.95);a=R(-.3,pi*1.8)
        t=lit(u)+.68*v+R(.12,.386)
        sprig(u,v,a,R(.009,.019),t,True)
    # A few sunlit tips separate the large crowns from the side sprays.
    if not maple:
        c.rgb=mix(c.rgb,'0c423e',.71*bell((fy-.748)/.041))
        c.rgb=mix(c.rgb,'103f32',.37*bell((fy-.422)/.041))
        for i in range(125):
            u=R(0,1);v=R(.77,.98)
            d=R(.005,.016)
            c.lance((u,v),(u+R(-.042,.035),v+.049),d,P(.235+lit(u)+v-.75),P(v-.159+lit(u)),.006,6,.54)
        for i in range(46):
            u=R(0,1);v=R(.8,.94)
            sprig(u,v,R(.37,2.6),R(.008,.018),v-.116+lit(u))
        c.rgb+=bell((fy-.64)/.085)[...,None]*[24,12,-2]
        for i in range(48):
            ox=R(0,1);oy=R(.34,.89)
            a=R(-.1,3.24)
            level=R(.52,.84)+lit(ox)
            for j in range(3):
                t=a+j*.48
                c.lance((ox,oy),(ox+.021*cos(t),oy+.047*sin(t)),.005,P(level-.22),P(level+.075),0,6,.9)
    else:
        for i in range(22):
            ox=R(.05,.99);oy=R(.29,.84)
            sprig(ox,oy,R(0,tau),R(.013,.022),.38+oy*.48+lit(ox),True)
    c.rgb+=bell((fy-.39)/.135)[...,None]*np.array([13,6,2])
    c.rgb=mix(c.rgb,P(-.124),smooth((.29-y)*3.55))
    c.rgb=mix(c.rgb,P(1.03),smooth((y-.922)*12.78))
    if maple:
        c.rgb=mix(c.rgb,'a82823',.205*bell((fy-.495)/.037))
    else:
        c.rgb=mix(c.rgb,'0d423f',.145*smooth((.75-y)/.43))
def grass(c):
    x,y=c.x,c.y
    rng=random.Random(745)
    R=rng.uniform
    def P(v):
        return ramp(v,(0,'104641'),(.18,'236444'),(.33,'4e9135'),(.56,'90bd2c'),(.79,'c6e640'),(1,'fff395'))
    c.rgb=P(.465+.11*np.sin(x*19+y*3)+.27*y)
    for y1,y2,n in [(1,.15,36),(.88,.34,26),(1.11,.52,25)]:
        for j in range(n):
            u=(j+R(.13,.9))/n
            tilt=R(-.181,.18)
            a=(u,y1+R(-.083,.035));b=(u+tilt,y2+R(-.124,.16))
            w=R(.023,.057)
            light=.59+.18*sin(tau*3*u)+R(-.172,.222)
            c.lance(a,b,w,P(light+.317),P(light-.352),-.031,22,.92)
            c.lance(a,mix(a,b,.92),w*.088,P(light+.44),P(light-.14),-.029,12,.74)
    c.rgb=mix(c.rgb,'154d40',smooth((.34-y)/.36))
    c.rgb=mix(c.rgb,'d6e451',smooth((y-.77)/.23)*.6)
def reed(c):
    x,y=c.x,c.y
    rng=random.Random(999)
    R=rng.uniform
    u=x-.018*np.sin(14*y)
    tone=.386-.29*np.cos((u-.094)*tau)+.08*np.cos(u*3*tau)+.067*np.sin(u*4*tau)+.063*np.cos(y*tau*4)
    tone+=.19*bell(((u-.452)%1-.5)/.033)
    c.rgb=ramp(tone,(0,'254633'),(.11,'396535'),(.35,'73912c'),(.53,'9dba37'),(.727,'aecb46'),(1,'ffee83'))
    for i in range(90):
        u=R(0,1);v=R(0,1)
        c.lance((u,v),(u+R(-.01,.01),v+R(.03,.35)),R(.0022,.015),'c4cf43',rng.choice(['ebee7b','225321']),.004,2,R(.1,.32))
    for k in range(5):
        d=(y+.01*np.cos(tau*x+3*k)+.006*np.sin(2*tau*x))-(.139+.19*k)
        c.rgb=mix(c.rgb,'153e2c',smooth(1-abs(d+.015)/.026)*.85)
        c.rgb=mix(c.rgb,'eff18a',smooth(1-abs(d-.004)/.011)*.81)
        c.rgb=mix(c.rgb,'527027',smooth(1-abs(d-.019)/.009)*.76)
    c.rgb=mix(c.rgb,'285c36',.65*smooth((.136-y)/.136))

def stone(c):
    # Bake directly in object space so cracks flow around corners and
    # mineral veins and moss turn from the top down over the chamfers.
    import forms
    m=forms.moss()
    pts=np.array(m.p)
    tris=np.array(m.f)
    p=pts[tris]
    def unit(v):
        return v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
    fn=unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
    vn=np.zeros_like(pts)
    for k in range(3):np.add.at(vn,tris[:,k],fn)
    vn=unit(vn)
    # Occlusion and face tint are softened across the bevels.
    xx,yy,ww,hh=panels[c.tex]
    U=np.array(m.uv)*[1024,-1024]+[-xx-pad,1024-yy-pad]
    U=U*[SS,-SS]+[0,c.h]
    buf=np.zeros((c.h,c.w,8),np.float32)
    for i,(a,b,d) in enumerate(U):
        if np.any(a<-1) or np.any(a>[c.w+1,c.h+1]):continue
        x0,y0=np.floor(np.min(U[i],0)).astype(int).clip(0)
        x1,y1=np.ceil(np.max(U[i],0)).astype(int)
        u,v=b-a;s,t=d-a
        x=np.arange(x0,x1)[None,:]+.5-a[0]
        y=np.arange(y0,y1)[:,None]+.5-a[1]
        l=(x*t-y*s)/(u*t-v*s);r=(y*u-x*v)/(u*t-v*s)
        w=np.stack([1-l-r,l,r],-1)
        mask=w.min(2)>=-1e-6
        patch=buf[y0:y1,x0:x1]
        patch[mask,:3]=w[mask]@p[i]
        patch[mask,3:6]=unit(.5*fn[i]+.5*w[mask]@vn[tris[i]])
        patch[mask,6]=np.exp(-w[mask].min(1)*45)
        patch[mask,7]=1
    # Lengthen the pigment out into the triangular gutters at the poles.
    near=np.where(buf[:,:,7]>0,np.arange(c.w)[None,:],-1)
    left=np.maximum.accumulate(near,axis=1)
    right=np.minimum.accumulate(np.where(near<0,c.w,near)[:,::-1],axis=1)[:,::-1]
    idx=np.arange(c.w)[None,:]
    best=np.where(np.abs(left-idx)<np.abs(right-idx),left,right).clip(0,c.w-1)
    buf=buf[np.arange(c.h)[:,None],best]
    x,y,z,nx,ny,nz,edge,_=buf.transpose(2,0,1)
    # Form angular strata with an occasional split catching the sky.
    def noise(k):
        return .54*np.sin(k*3.381+.43)+.292*np.cos(k*6.41)+.16*np.sin(12*k-.28)
    l=nx*-.56+ny*-.34+nz*.72
    a=.68*x+.79*y
    b=.83*x-.56*y
    r=z+.17*x+.059*y+.06*noise(a)+.027*noise(b*1.89)
    az=np.arctan2(y,x)
    warp=.066*noise(r*3.93)+.022*noise(r*8)
    f=np.abs(np.sin((a+.35*b+warp-z*.23)*8+.34))+.13*noise(4*r+b)
    seam=smooth((.115-f)*14)*smooth(noise(a+1.45*r+.50)*2)
    vein=bell((f-.13)/.056)*smooth(noise(a+1.45*r+.50)*2)
    beds=.065*noise(3.0*r)+np.floor(4*noise(r*1.9+a*.03))*.016
    main=c.tex=='rock'
    depth=smooth((z+.1)/(.98 if main else .50))
    if c.tex=='foot':depth=smooth((z+.12)/.58)
    hue=.238+.28*depth+.195*l+.21*nz+beds+edge*.081-.26*seam+.152*vein
    hue+=.025*smooth(7*(np.sin(r*44+b*3.7)-.77))+.025*noise(14*x+17*y+3*z)
    ao=(bell((x-.78)/.42)*bell((y+.4)/.59)*sat(1-z/.68)+bell((x+.92)/.42)*bell((y-.49)/.48)*sat(1-z/.44))
    hue-=.27*ao
    rock=ramp(hue,(-.1,'212637'),(.2,'39424b'),(.44,'656864'),(.675,'97957b'),(.925,'cac29d'),(1.2,'fff0c3'))
    # The boundary is lobed like a row of overlapping cushions. Little
    # isolated daubs pick up the same rim light as the main moss bed.
    dh=z-.944+.053*np.cos(3*az)+.129*np.sin(5*az+.7)+.027*np.sin(14*az-.06)
    dh+=.052*noise(a*2+b*2)+.048*noise(b*3.35)+.023*noise(11*b+12*a)
    if not main:dh+=.585 if c.tex=='spur' else .66
    if c.tex=='foot':dh-=.5
    marks=noise(12*a-2*y+7*z)*noise(14*b-9*z)+.11*noise(14*(x-y+z))
    marks+=.19*noise(15*(y-x)+4*y+9*z)
    clusters=.044*noise(x*7+y*6)+.075*noise(y*5+z*5)
    th=dh+.047*marks
    tone=.332+.24*l+.20*nz+.17*sat(dh*4)+.15*noise(3*b+r)+clusters+.18*marks
    tone+=.16*bell((th-.071)/.042)-.328*bell((th-.006)/.04)
    tone+=.145*smooth(8*(marks-.32))
    moss=ramp(tone,(0,'113432'),(.25,'245336'),(.46,'50772e'),(.69,'81ab2a'),(.90,'b1cb39'),(1.12,'e9e266'),(1.3,'fff495'))
    speck=smooth(8*(marks-.368)+10*np.minimum(th+.165,0))*sat(3*(z-.1))
    # Jewel-like patches of lichen with a few tiny sunny flecks.
    if main:
        for sx,sy,sz,size in [(-.34,-.78,.78,.056),(-.28,-.83,.753,.036),
                    (.34,-.66,.612,.075),(.24,-.71,.612,.027),(.62,.31,.75,.071),
                    (-.65,.54,.685,.092),(.15,.88,.604,.067),(-.785,-.476,.609,.069)]:
            dist=np.sqrt((x-sx)**2+(y-sy)**2+(z-sz)**2)
            speck=np.maximum(speck,smooth((size-dist+.016*marks)*85))
    rock=mix(rock,'273637',.7*smooth((dh+.107)/.107))
    c.rgb=mix(rock,moss,np.maximum(smooth((th+.016)/.03),speck))
    if main:
        rng=random.Random(121)
        for i in range(155):
            x0=rng.uniform(.012,.99); y0=rng.uniform(.458,.928)
            px=c.rgb[int(y0*c.h),int(x0*c.w)]
            if px[1]<px[2]+37:continue
            for j in range(2):
                a=rng.uniform(.22,2.56)+j*.41
                c.lance((x0,y0),(x0+.016*cos(a),y0+.026*sin(a)),.004,px*.85,px+[49,44,21],.001,6,.85)
