"""Paint into UV space, including all light. No normal or detail textures at runtime."""
import numpy as np
from form import *
import bundle
def c(x):return np.clip(x,0,1)
def s(x):
    t=c(x);return (3-2*t)*t*t
def soft(x,a,b):return s((x-a)/(b-a))
def band(x,a,b,d):return soft(x,a-d,a)*soft(x,b+d,b)
def peak(x,w):return np.exp(-(x/w)**2)
def tri(x):return 1-abs(2*(x%1)-1)
def chart(name):
    if name=='head':return (6,416,399,203,0,10.65)
    if name=='ball':return (6,6,1012,400,-1,13)
    if name=='coat':return (415,416,387,203,0,9)
    if name=='bow':return (812,416,98,85,-.58,2)
    if name.startswith('tail'):return (920+54*int(name[-1]),416,44,85,0,3.45)
    if name.startswith('sole'):return (812+108*(name[-1]=='R'),511,98,108,0,1)
    if name.startswith('arm'):return (6+393*(name[-1]=='R'),629,383,175,0,14)
    if name.startswith('leg'):return (6+393*(name[-1]=='R'),814,383,204,0,16)
    if name.startswith('cord'):return (792,629+39*(5*(name[4]=='R')+int(name[-1])),226,29,0,7.34)
    raise ValueError(name)
def map_uv(m):
    pix=np.zeros_like(m.uv)
    for i,name in enumerate(m.names):
        x,y,w,h,a,b=chart(name);u,v=m.uv[i].T
        if name.startswith(('arm','leg','cord')):
            pix[i]=np.stack([x+w*(v-a)/(b-a),y+h*u],1)
        else:pix[i]=np.stack([x+w*u,y+h*(v-a)/(b-a)],1)
    return pix
def normals(m):
    a,b,d=m.p[m.f].transpose(1,0,2)
    fn=unit(np.cross(b-a,d-a));n=np.zeros_like(m.p)
    for j in m.f.T:np.add.at(n,j,fn)
    return unit(n)
def sample(ink,x,y):
    x=np.clip(x,0,1252);y=np.clip(y,0,1252)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(ink[j,i],ink[j,i+1],x-i),mix(ink[j+1,i],ink[j+1,i+1],x-i),y-j)
def cloth(u,v):
    return sample(src,645+586*tri(u*.5),18+585*tri(v*.5))
def brush(u,v):
    return sample(src,25+578*tri(u*.5),645+590*tri(v*.5))-122
def rope(u,t,index=0):
    return sample(src,646+index*153+119*c(u),659+556*tri(t*.5))
def patch(value,u,v,a,b,w,h,angle,brightness,seed):
    x=(u-a)*cos(angle)-(v-b)*sin(angle)
    y=(v-b)*cos(angle)+(u-a)*sin(angle)
    x+=.006*np.sin(y*33+seed)
    y+=.005*np.sin(x*45+.42)
    d=np.maximum(abs(x)-w,abs(y)-h)+.004*np.sin(x*143+y*122)+seed*.000048
    color=brightness+brush(x*5,y*4)*.8
    value=mix(value,value*.17,soft(d,.014,.002))
    value=mix(value,color+19*peak(d,.005),soft(d,.003,-.002))
    for i,j,f,g in [(x,y,w,h),(y,x,h,w)]:
        r=abs(i)-f
        t=(j+g)*3/g+seed*.0011+.25*i/h
        l=(t-np.round(t))*(g/3)
        value=mix(value,12,peak(l+.002,.004)*peak(r,.016)*soft(abs(j),g+.004,g))
        value=mix(value,202,peak(l,.0032)*band(r,-.012,.011,.004)*soft(abs(j),g+.004,g))
    return value
def ground(u,v,light,shadow):
    return (32+.56*cloth(u,v)+brush(u*2,v*2)*.44)*(1+.56*light)*shadow
def bark(d,sh):
    x,y,z=d.T
    top,second,r,t,w,tone,num=bundle.field(d)
    # a soft shadow below every crossing and broken dark strokes between lays
    phase=t*6.77+.337*r+.025*np.sin(15*r+31*t)
    strand=.5-.5*np.cos(2*pi*phase)
    strands=66+103*strand**.34+brush(phase*.43,2*r)*.54+21*np.sin(phase*2*pi)
    # The outer windings stand clear of one another instead of receding
    # into the dark core. Vary the value on each half turn of the strand.
    tone=tone*np.where(num<16,.62,1)
    strands*=1-.19*r-.04*np.sin(t*18)
    cavity=.41+.59*soft(top-second,0,.088)
    value=tone*(.13+strands/167)*(.14+.86*soft(abs(r),1,.49))*cavity
    value*=.65+.35*soft(top,-.028,.21)
    value*=.84-.164*x-.020*y+.26*z
    value+=brush(x*.8+y*1.31,z*1.7+x*.31)*.34
    value+=7

    return value
def paint(name,u,v,p,n):
    x,y,z=p.T;l,m,h=n.T
    lit=-l*.48-m*.28+h*.79
    if name=='ball':
        return bark(unit(p-B),n)
    if name=='head':
        a=(u-.5)*2*pi;d=abs(a)
        brow=np.interp(v,range(12),[637,606,554,450,351,270,194,93,40,6,1,0])
        cx=np.interp(v,range(12),[156,136,208,255,268,271,268,265,221,166,94,80])
        ax=321+cx*np.sin(a)
        ay=brow+np.sin(a)**2*9.
        val=sample(src,ax,ay)
        folded=115+cloth(u*3+.23,v*.17)*.56+brush(u*2.4,v*.21)*.92+95*lit
        folded-=56*soft(v,7,1)
        val=mix(val,folded,1-(1-soft(d,1.12,1.48))*band(v,1.08,7.4,.9))
        val*=1-.52*soft(v,2.05,.68)
        val-=16*peak(d-1.31,.065)
        # Knot casts a worn shadow under its lappets.
        val-=44*peak(a+1.26,.27)*peak(v-6,1.4)
        rim=soft(v,8.2,8.69)*soft(v,9.65,9.14)+.8*peak(d-1.45,.095)*band(v,3,7,.8)
        return mix(val,247,.48*c(rim)*soft(brush(u*4,v*.31)+22*np.sin(37*u),-22,4))
    if name.startswith(('bow','tail')):
        return 87+brush(u*1.7,v*.3)*.95+53*lit+cloth(u*1.92,v*.37)*.94+38*np.sin(u*13)
    if name.startswith('cord'):
        j=int(name[-1]);t=np.interp(v,range(8),[0,.049,.134,.213,.285,.364,.412,.45])
        base=178+brush(u*2+.35*j,t*3)*.62+42*lit
        for a in [.12,.209,.344]:
            d=t-a+.004*np.sin(2*pi*u)-.003*j
            base-=67*peak(d,.005)+43*peak(d-.009,.003)
            base+=29*peak(d+.006,.006)
        tw=rope(.5+.48*np.sin((u-.24)*2*pi),t*2.22+j*.17,j%4)
        lay=t*45.7+u*2+.036*np.sin(t*100+u*12.56)
        grooves=peak(tri(lay),.253)
        val=mix(base,tw*.64+100+33*lit-74*grooves+14*np.sin(lay*6.28),soft(t,.142,.193))
        val-=soft(t,.397,.43)*(148*tri(u*5+t*5)+3)
        return val-56*soft(abs(m+.5*l),.74,.993)*soft(h,.0,-.45)
    if name.startswith('sole'):return 49+brush(u,v)*.43+37*soft(v,.58,.86)
    k=name[-1];f=sides.get(k,1)
    dye=brush(3*u+.13,v*.16)
    if name=='coat':
        co=ground(u*5.2,v*.23,lit,.78)
        co+=6*np.cos(2*pi*(u*11+.1*v))
        co=patch(co,u*1.67,v*.084,.64,.241,.066,.060,-.26,101,dye)
        co=patch(co,u*1.67,v*.084,1.037,.262,.092,.052,.18,123,dye)
        co=patch(co,u*1.67,v*.084,1.434,.238,.052,.084,.39,90,dye)
        hem=v-1.18+.17*np.sin(u*65)+dye*.0026
        co*=.33+.67*soft(hem,-.12,.16)
        co+=32*peak(hem,.086)
        # Each loop passes through a punched eyelet, its bottom
        # curving under the edge of the gathered hem.
        for t in [.043,.14,.229,.301,.37,.459,.537,.605,.673,.738,.829,.94]:
            x1=(u-t)*14
            y1=(v-2.24+.12*cos(t*26))
            d=np.hypot(x1*5,(y1-.065)*2.75)
            co=mix(co,147,peak(d-.76,.16));co=mix(co,12,soft(d,.69,.5))
            r=np.hypot((x1+.021*np.sin(6*y1+t*70))*5.8,(y1+.644)*1.52)
            co=mix(co,17,peak(r-1,.55))
            co=mix(co,153+26*np.sin(y1*28)+dye*.55,peak(r-1,.353))
        return co*(1-.52*soft(v,5,7)*soft(m,-.2,.38))
    grain=brush(u*7,v*.57)+dye
    if name.startswith('arm'):
        co=ground(u*2.72+v*.023,v*.17,lit,.88)
        co*=.75+.25*soft(v,0,2)
        co+=16*peak(v-4.64+.35*np.sin(2*pi*u),.22)-30*peak(v-5.03+.3*np.sin(2*pi*u),.22)
        co=patch(co,u*.534,v*.054,.218 if k=='R' else .272,.173 if k=='R' else .253,.060,.061,.34*f,133 if k=='R' else 78,dye)
        co=patch(co,u*.534,v*.054,.402,.286,.045,.068,-.4,67,dye)
        co=patch(co,u*.534,v*.054,.122,.346,.048,.033,.11,95,dye)
        hem=v-7.96+.063*np.sin(33*u)+.001*grain
        co+=25*peak(hem+.177,.074)
        co*=1-.61*soft(hem,-.01,.25)
        wrist=158+.77*dye+56*lit+12*np.sin(2*pi*(6*u+v*.08))
        wrist*=.44+.56*soft(v,9,10.4)
        wrist-=24*peak(v-10.8,.11)+12*peak(v-10.52,.079)
        wrist+=band(v,11.7,13.7,.43)*(15*np.cos(63*u+v*.43)-14*peak(v-13.67,.181))
        co=mix(co,wrist,soft(v,8.91,9.27))
        return co
    if name.startswith('leg'):
        co=ground(u*2.55+.077*np.sin(v),v*.157,lit,.81)+4
        co*=.30+.70*soft(v,.1,3)
        fold=v-7.74+.26*np.cos(6.28*u)+.071*np.sin(19*u)+.002*dye
        co+=21*peak(fold,.22)
        co-=12*peak(fold+.31,.14)
        co+=10*peak(fold+.49,.15)
        co-=28*peak(v-8.25+.31*np.cos(6.28*u),.29)
        co=patch(co,u*.57,v*.064,.288,.444 if k=='R' else .336,.055,.071,.35,108 if k=='R' else 88,dye)
        co=patch(co,u*.57,v*.064,.143,.296,.039,.048,.43,85,dye)
        if k=='R':co=patch(co,u*.57,v*.064,.152,.453,.039,.033,-.29,100,dye)
        hem=v-9-.069*np.sin(u*26)-.001*grain
        co+=28*peak(hem+.061,.1)
        co*=1-.73*soft(hem,0,.78)
        skin=135+55*lit+brush(u*2.2,v*.24)*.72+7*np.cos(24*u)
        skin-=17*peak(v-12.29,.1)
        skin*=.41+.59*soft(v,10,11.7)
        skin*=.47+.53*soft(z,0,.024)
        # flat foot. toes turn across the dorsal plane and under the sole
        y0=y+(.029 if f<0 else -.011)
        a=x*f-.112-(-y0-.248)*.157
        b=-y0-.37+.14*a
        pre=skin.copy()
        skin-=24*peak(b-.002,.009)
        for i,(cx,w) in enumerate([(-.039,.014),(-.013,.011),(.008,.010),(.028,.009),(.047,.009)]):
            d=np.hypot((a-cx)/w,(b-.045+i*.003)/.043)
            skin-=78*peak(a-cx+w,.0026)*soft(b,.002,.04)
            skin+=17*peak(d,.8)
            nail=np.hypot((a-cx)/w,(b-.053+i*.003)/.019)
            skin+=23*soft(nail,.85,.59)-33*peak(nail-.84,.2)
            skin-=32*peak(b-.018+.004*np.cos(a*160),.003)*soft(d,1.2,.6)
        skin=mix(pre,skin,soft(v,12.3,13))
        co=mix(co,skin,soft(v,9.86,10.1))
        return co
    raise ValueError(name)
def bake(m,ink):
    global src
    src=ink
    uv=map_uv(m);n=normals(m)
    out=np.zeros((1024,1024));mask=np.zeros_like(out,dtype=bool)
    for tag in np.unique(m.names):
        x=[];y=[];data=[]
        for index in np.where(m.names==tag)[0]:
            tri=uv[index]-.5
            l,t=np.ceil(tri.min(0)).astype(int);r,b=np.floor(tri.max(0)).astype(int)
            j,i=np.mgrid[t:b+1,l:r+1].reshape(2,-1)
            a,b,d=tri
            w=np.linalg.solve(np.stack([a-d,b-d],1),np.stack([i,j])-d[:,None])
            w=np.vstack([w,1-w.sum(0)]).T
            pick=w.min(1)>=-1e-6
            x.append(i[pick]);y.append(j[pick])
            F=m.f[index]
            data.append(w[pick]@np.concatenate([m.uv[index],m.p[F],n[F]],axis=1))
        x=np.concatenate(x);y=np.concatenate(y);data=np.concatenate(data)
        from trim import edgepaint
        val=paint(tag,*data[:,:2].T,data[:,2:5],unit(data[:,5:]))
        out[y,x]=edgepaint(m,tag,data[:,2:5],val,data[:,:2],src)
        mask[y,x]=1
    print('Chart fill',mask.mean(),uv.min((0,1)),uv.max((0,1)))
    # nearest painted colour into gutters, including inward slivers on tip fans
    for _ in range(7):
        fixed=mask.copy()
        for i,j in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
            add=~mask&np.roll(fixed,(i,j),(0,1))
            out[add]=np.roll(out,(i,j),(0,1))[add];mask[add]=1
    out[~mask]=64
    return np.clip(out,5,249).astype('uint8'),uv
if __name__=='__main__':
    from PIL import Image
    m=make()
    ink=np.array(Image.open('ink.png').convert('L').resize((1254,1254)),float)
    tex,uv=bake(m,ink)
    Image.fromarray(tex).save('tmp/ink.jpg',quality=98)
