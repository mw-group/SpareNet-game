"""UV bake of unlit materials. Input is two original sheets of painted swatches.
All measurements for the broken edge light and contact shadows are in millimetres.
"""
import numpy as np
from math import pi
from forms import pairs

def sat(x):return np.clip(x,0,1)
def fade(x,a,b):
    s=sat((x-a)/(b-a))
    return s*s*(3-2*s)
def mix(a,b,t):return a+(b-a)*t
def sample(img,x,y):
    x=np.clip(x,0,img.shape[1]-1.01);y=np.clip(y,0,img.shape[0]-1.01)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(img[j,i],img[j,i+1],x-i),mix(img[j+1,i],img[j+1,i+1],x-i),y-j)
random=np.random.default_rng(907).uniform(-1,1,(512,512))
def n(x,y,dx=10,dy=None):
    return sample(random,(x/dx+212.3)%510,(y/(dy or dx)+181.93)%510)
def distance(x,y,poly):
    best=np.full_like(x,1.e10)
    pos=np.zeros_like(x)
    u=v=start=0
    for (ax,ay,*_),(bx,by,*_) in pairs(poly):
        dx,dy=bx-ax,by-ay
        length=np.hypot(dx,dy)
        t=np.clip(((x-ax)*dx+(y-ay)*dy)/length**2,0.,1.)
        d=(x-ax-dx*t)**2+(y-ay-dy*t)**2
        c=d<best
        best=np.where(c,d,best)
        pos=np.where(c,start+t*length,pos)
        u=np.where(c,dy/length,u)
        v=np.where(c,-dx/length,v)
        start+=length
    return np.sqrt(best),pos,u,v

def rim(base,d,s,light,amount=1):
    # Broken gouache with dragged bristles parallel to the boundary
    swath=n(s,17,68,10)
    grit=n(s,d,3.2,2.4)
    drag=n(s,d,24,2.7)
    nib=n(s+1.65*d,d,12,9)
    pressure=light*.28+.7*swath+.52*n(s,413,32,30)+.34*nib+.19*grit+.19*drag
    width=12+light*3+7*swath+6*nib+4*grit+5*drag
    body=fade(d,width+5,width-1)*fade(pressure,-.48,.14)
    tail=fade(d,8,1)*fade(pressure,-.95,-.27)
    chalk=219+10*light+26*drag+12*grit+13*nib+15*swath
    return mix(base,np.maximum(base,chalk),amount*np.maximum(tail,body))

def metalfit(c,x,y,anchors,texture,grit):
    # Directional shadows on the reverse. Tabs & hand-peened fasteners are paint.
    for x0,y0,sign,grip in anchors:
        a=x-x0
        b=(y-y0)*sign
        w=35 if grip else 32
        r=17 if grip else 12
        uv=np.maximum(abs(a)-w+11,0)**2+np.maximum(abs(b-r)-26,0)**2
        shadow=np.sqrt(np.maximum(abs(a+6)-w+11,0)**2+np.maximum(abs(b+9*sign-r)-26,0)**2)
        c*=1-.74*fade(shadow,28,6)
        edge=np.sqrt(uv)-11+1.65*grit
        plate=47+texture*.5 + 13*n(a,b,8)+10*grit
        plate+=fade(edge,-6,-2)*np.where((a+sign*b)>10,78,-38)
        plate-=30*fade(abs(b),30,9)
        c=mix(c,plate,fade(edge,2,-1))
        h=b-(35 if grip else 31)
        rad=np.hypot(a,h)+grit*.75
        rivet=85+texture*.4+np.clip((a+h*sign)*4,-56,62)+12*grit
        rivet+=92*fade(np.hypot(a-4,h*sign-5),7,2)
        c*=1-.79*fade(rad,18,11)
        c=mix(c,rivet,fade(rad,13,10))
    return c

class Paint:
    def __init__(self,study,concept,strips):
        self.strip=strips
        self.w=study
        self.c=concept
    def shade(self,m,key,P,st):
        x,y,z=P.T
        u,v=st.T
        slab=m.name=='slab'
        back=key in ('back','bevelR')
        w=self.w
        grit=n(x+z*.25,y-z*.55,2.1)
        drag=n(x+y*.42,y-.35*x,22,4)
        dab=n(x+y*.82,y-.79*x,33,16)
        iron=sample(w,310+x*.91,310-y*.76)
        grain=iron-41
        if key=='hemp':
            # Continuous three-ply rope around the hexagonal section. Tarred collars.
            t=(v-.5)*285
            circ=2*pi*(u-.25)
            twist=(v*10.45-3*u+.042*np.sin(circ*2)+.027*grit+.034*n(u,v,.1,.04))%1
            roll=fade(twist,0,.34)*fade(twist,1,.5)
            light=.64+.34*np.cos(circ-.45)+.08*np.sin(t*.067)
            fibre=n(twist,v,.103,.16)*16+grit*10
            c=(71+roll*128+fibre)*light+20*fade(twist,.29,.2)*roll
            c-=30*fade(twist,.16,0)
            # Project the painted yarn over the front and let the twist continue
            # across the seam under the hand.
            cord=sample(self.strip,20+v*1730,798+61*np.sin(circ))
            c=mix(c,cord*1.1-8+8*grit,fade(np.cos(circ),-.3,.63))
            c+=17*n(twist,v,.065,.085)
            ends=abs(t)
            band=(43+78*light**2+27*n(u,v,.07,.02)+9*grit)
            band+=np.where(((ends+grit)%8)<2,-45,6)
            c=mix(c,band,fade(ends,101,104))
            c*=1-.67*fade(ends,121,144)
            return c
        if key.startswith('hide'):
            # Buckled hide with polished edges, compressed folds at the bends
            cross=sat((u-.603)/.397)
            long=v*363
            t=cross*67
            f=n(long,t,49,10)*18+n(long,t,8,19)*11+n(long,t,3,2)*10
            c=61+f+52*fade(v,.33,.74)+grain*.65+grit*6
            c+=(-18+23*np.sin(v*19+1.7))*fade(v,.12,.27)
            a=abs(t-33.5)
            c+=55*fade(a,29,34)+25*fade(a,24,27)*fade(a,31,27)
            c-=37*fade(abs(a-25),3,1)
            c+=43*fade(abs(a-24),2,0)*fade((long%14),5,9)
            belt=sample(self.strip,(1-v if key=='hide1' else v)*1620+51,32+cross*188)
            c=mix(c,belt*(.85+.48*fade(v,.2,.68)),.66)
            side=np.where(u<.103,97,54)+f+67*fade(u,.56,.60)
            side+=17*fade(v,.23,.72)+19*n(long,u,16,.04)
            c=np.where(u<.603,side,c)
            c*=.38+.62*fade(np.minimum(v,1-v),.01,.23)
            return c
        if key=='print':
            # A compressed cup of lead: the bright lip faces the dark inside wall.
            tx=x+12;ty=y+12
            lead=sample(w,944+x*1.83,314-y*1.82)*.864+20+5*drag
            # One oblique depression, pulling the surrounding lead up on the light side.
            px=.91*tx+.41*ty
            py=-.41*tx+.91*ty
            r=np.hypot(px/49,py/24)+.085*drag+.036*grit+.04*dab
            a=np.arctan2(py,px*.48)
            c=lead+fade(r,1.5,.85)*24
            cup=fade(r,.88,.59)
            c-=cup*fade(py+2*drag,-14,10)*113
            c+=cup*fade(py+2*drag,11,-5)*86
            c+=fade(abs(r-.84),.24,.03)*(58+44*np.sin(a))
            c-=fade(abs(r-1.09),.16,.0)*(27-31*np.sin(a))
            c+=8*drag+7*grit
            return mix(lead,c,fade(u,0,.36))
        if key.startswith('bore'):
            light=fade(y,24,-21)
            return 15+5*grit+light**2*(32+grain*.5+12*drag)+fade(v,.2,0)*light*65
        if key=='lead':
            c=sample(w,944+x*1.83,314-y*1.82)
            d=162-np.maximum(abs(x),abs(y))
            # Occlusion just inside the die, strongest at the top.
            up=np.minimum(162-y,x+162)
            c=20+c*.864+7*drag+3*grit
            c*=.30+.70*fade(up+dab*6,-6,53)
            c*=.76+.24*fade(d+grit*4,0,16)
            return c
        if key=='well':
            side=np.where(abs(y)>abs(x),-y/170,x/170)
            c=31+grain*.45+grit*5+16*n(u*1360,v*60,6,20)
            c+=np.maximum(0,side)*(150-106*v+19*dab)
            c-=19*fade(v,.75,1)
            grain=sample(self.strip,u*1765,547+v*127)
            c+=.54*(grain-53)+14*drag
            c+=fade(v,.12,0)*fade(grain,53,116)*56
            return c
        if key in ('gate' ,'lipW','lipE'):
            dr=n(x,y,3,17)
            c=31+grit*6+14*dr
            if key=='lipW':c+=15
            if key=='lipE':c+=104+22*dab+23*dr
            if key=='gate':c+=23+grit*4+14*dr
            c+=79*fade(z+dr*3,148,159)
            return c
        if key.startswith(('rock','iron')):
            # Full-height edge grain and ink collecting along the mortar line.
            s=u*1210+(339 if key[-1]=='1' else 0)
            t=v*80
            o=n(s,t,2,6)
            hi=sat(y/350 if slab else y/224)
            sw=sample(self.strip,(u if key[-1]=='0' else 1-u)*1768, (277+v*191) if slab else (517+v*166))
            if slab:
                c=sw*(.64+.38*hi)+grit*6+n(s,t,25,13)*14+10*o
                c+=22*hi*fade(y,282,370)
            else:
                c=sw*(.8+.48*hi)+o*7+6*grit+n(s,t,9,31)*10
                c+=fade(y,202,255)*24
            c-=14*fade(t,10,3)
            c=rim(c,t*1.37,s,.06+.45*hi,.72)
            c=rim(c,(80-t)*1.46,s+153,-.18+.5*hi,.69)
            return c
        if slab:
            poly=m.xyz[40:60] if back else m.xyz[20:40]
        else:
            poly=m.xyz[24:48] if back else m.xyz[:24]
        d,s,ex,ey=distance(x,y,poly)
        light=ey*.73+ex*(.54 if back else -.59)
        if slab:
            if back:c=sample(w,941-x*.875,942-y*.783)
            else:c=sample(w,314+x*.879,942-y*.79)
            c=1.06*c-14+5*grit+6*drag
            c*=.63+.37*fade(d+dab*14,21,94)
            chip=sample(self.strip,(s*.95+153*back)%1759,278+sat(d/80)*177)
            c=mix(c,chip*.74+8*grit+12*dab,fade(d+dab*24+grit*6,75,14)*.55)
            if key.startswith('bevel'):
                c=c*.68+14+light*38+19*dab+grit*11+11*drag+17*fade(u,.47,.18)
                c-=22*fade(u,.54,1)
            else:
                c+=fade(d,52,14)*(13*dab+14*drag)
        else:
            scuff=sample(self.strip,(s*1.05+514*back)%1764,516+sat(d/74)*165)
            c=iron*1.08+6*grit+3*drag
            c=mix(c,scuff+14*dab,fade(d+grit*5+drag*9,85,17)*.77)
            c+=14*fade(y,-160,260)+8*n(x,y,66)
            if not back:
                c+=8*fade(d,42,6)+5*drag
                if key=='bevelF':
                    c+=23+44*light+15*drag+12*dab
                bx=abs(x)-254
                r=np.hypot(bx,y-2)+grit*1.5
                a=(bx*np.sign(x)*(-1)+y)/44
                c+=fade(r,48,31)*(9+31*a+25*drag)
                c-=fade(r,34,28)*32
                c+=fade(abs(r-30),4,0)*sat(.4+a)*129
                # Top plane at the old parting line is worn smooth.
                interior=178-np.maximum(abs(x),abs(y))
                line=fade(abs(interior+2+2*grit),7,1)
                c+=line*np.where((y>162)|(x<-162),47,86)*(.73+.38*dab+.43*grit)
            else:
                rr=np.hypot(abs(x)-254,y-2)
                c+=fade(abs(rr-31+grit*2),7,2)*(37+45*fade(y,-15,19))
                c+=fade(d,21,7)*(19+light*15)
        if back:
            for idx in range(0,len(m.anchors),2):
                a,b=m.anchors[idx:idx+2]
                grip=a[-1]
                # Broad umbra of the raised loop and a darker short root shadow.
                dx=x-mix(a[0],b[0],sat((y-a[1])/(b[1]-a[1])))
                dy=y-.5*(a[1]+b[1])
                width=23 if grip else 29
                pen=n(x,y,17)*5
                edge=np.hypot(np.maximum(abs(dx+25)-width,0),np.maximum(abs(dy+23)-85,0))+pen
                c*=1-.56*fade(edge,44,1)
                c*=1-.36*fade(abs(dx)+pen,width+16,width)*fade(abs(dy),109,86)
            c=metalfit(c,x,y,m.anchors,grain+drag*13+dab*15,grit)
        worn=fade(n(s+12,d,37,29)+.29*n(s,d,12,4)+.11*grit,.36,.85)
        factor=1-.68*worn
        if slab:
            # Flaked leading edge, deeper cool shadow at the old mortar joint.
            flake=fade(d+18*dab+7*drag,69,4)
            c=mix(c,c*.27+chip*(.54+.31*light)+11*grit,flake*.69)
            if not back:
                tip=fade(np.hypot(x-284,y-334),81,12)
                c-=tip*(17-10*drag)
                factor*=1-.73*tip
                # Scattered pale grains along the light-facing lip of the split.
                near=fade(sample(w,314+(x-6)*.879,942-(y+6)*.79),108,49)
                c+=near*fade(c,93,144)*fade(d,40,110)*(.55+.5*drag)*51
        return rim(c,d,s,light,factor)

def raster(patterns,paint,scale=3):
    size=512*scale
    coverage=np.zeros((size,size),bool)
    color=np.zeros((size,size),np.float32)
    for m in patterns:
        xyz=np.array(m.xyz,dtype=float)
        for key in sorted(set(t[2] for t in m.tri)):
            samples=[]
            for ids,uv,k,st in m.tri:
                if k!=key:continue
                a,b,c=uv*scale
                x0,y0=np.floor((uv*scale).min(0)).astype(int)
                x1,y1=np.ceil((uv*scale).max(0)).astype(int)
                y,x=np.mgrid[y0:y1,x0:x1].reshape(2,-1)
                mat=np.linalg.inv(np.array([b-a,c-a]).T)
                p,q=mat@np.array([x+.5-a[0],y+.5-a[1]])
                bc=np.stack((1-p-q,p,q),1)
                ok=bc.min(axis=1)>=-1e-7
                bc=bc[ok]
                samples.append(np.column_stack([x[ok],y[ok],bc@xyz[ids],bc@st]))
            a=np.concatenate(samples)
            for pts in np.array_split(a,len(a)//80000+1):
                x,y=pts[:,:2].astype(int).T
                color[y,x]=paint.shade(m,key,pts[:,2:5],pts[:,5:])
                coverage[y,x]=True
    print('UV fill %.1f%%'%(coverage.mean()*100))
    # Dilate gutters after supersampling, including partial pixels.
    def avg(a):
        return a.reshape(512,scale,512,scale).mean((1,3))
    c=avg(color)/np.maximum(avg(coverage),1.e-7)
    cov=avg(coverage)>0
    for turn in range(10):
        total=np.zeros_like(c);weight=np.zeros_like(c)
        for dx,dy in ((1,0),(-1,0),(0,-1),(0,1),(1,1),(-1,-1),(-1,1),(1,-1)):
            total+=np.roll(c,(dx,dy),(0,1))
            weight+=np.roll(cov,(dx,dy),(0,1))
        c=np.where(cov,c,total/np.maximum(weight,1))
        cov|=weight>0
    c=np.clip(np.where(cov,c,43),13,248)
    warmth=np.minimum(c/87,1)
    return np.stack([c+3.3*warmth,c,c-5.2*warmth],2).astype('uint8')

if __name__=='__main__':
    from PIL import Image
    import forms
    src=lambda p:np.array(Image.open(p+'.png').convert('L'),dtype=float)
    paint=Paint(src('wash'),src('concept'),src('strips'))
    for ms in forms.patterns():
        im=Image.fromarray(raster(ms,paint))
        im.save('tmp/'+ms[0].name+'.jpg',quality=97,subsampling=0)
