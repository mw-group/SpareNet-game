"""Bake an sRGB diffuse atlas. Paint parametrically and project the three concept views."""
import json, numpy as np
from PIL import Image
from numpy import sin,cos,pi,abs,exp,clip,minimum as mn,maximum as mx
def layout(items):
    # maximal free rectangles with 10 px gutters
    for j in range(86,40,-1):
        for variant in range(3):
            free=[(0,0,1024,1024)]
            rects={}
            sizes={k:[int(w*j*.01)+10 for w in v['size']] for k,v in items.items()}
            def order(k):
                w,h=sizes[k]
                return (max(w,h),w*h,w+h)[variant]
            for k in sorted(sizes,key=order,reverse=True):
                w,h=sizes[k]
                choices=[]
                for a,b,c,d in free:
                    for m,n,r in [(w,h,False),(h,w,True)]:
                        if c>=m and d>=n:choices.append((min(c-m,d-n),max(c-m,d-n),a,b,m,n,r))
                if not choices:break
                _,_,x,y,w,h,r=min(choices)
                rects[k]=[x+5,y+5,w-10,h-10,r]
                more=[]
                for a,b,c,d in free:
                    if a>=x+w or b>=y+h or x>=a+c or y>=b+d:
                        more.append((a,b,c,d))
                    else:
                        if x>a:more.append((a,b,x-a,d))
                        if y>b:more.append((a,b,c,y-b))
                        if x+w<a+c:more.append((x+w,b,a+c-x-w,d))
                        if y+h<b+d:more.append((a,y+h,c,b+d-y-h))
                free=[r for r in more if not any(r!=t and r[0]>=t[0] and r[1]>=t[1] and r[0]+r[2]<=t[0]+t[2] and r[1]+r[3]<=t[1]+t[3] for t in more)]
            if len(rects)==len(items):
                print('atlas scale',j,flush=True)
                return rects
def render():
    model=json.load(open('tmp/patches.json'))
    rects=layout(model)
    json.dump(rects,open('tmp/rects.json','w'))
    aa=2; N=1024*aa
    T=np.zeros((N,N,3),np.float32)
    done=np.zeros((N,N),bool)
    for name,record in model.items():
        x,y,w,h,swap=rects[name]
        t=np.array(record['tris'])
        if swap:t[:,:,:2]=t[:,:,1::-1].copy()
        size=np.array([w,h])*aa
        m=np.full((h*aa,w*aa,t.shape[2]),np.nan)
        for tri in t:
            a,b,c=tri[:,:2]*size-.5
            p,q=b-a,c-a
            det=p[0]*q[1]-p[1]*q[0]
            assert abs(det)>.001,(name,tri)
            left,top=np.ceil(np.minimum(np.minimum(a,b),c)).astype(int)
            right,bot=np.floor(np.maximum(np.maximum(a,b),c)).astype(int)
            yy,xx=np.mgrid[top:bot+1,left:right+1]
            u=((xx-a[0])*q[1]-(yy-a[1])*q[0])/det
            v=(p[0]*(yy-a[1])-p[1]*(xx-a[0]))/det
            valid=(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)
            m[yy[valid],xx[valid]]=tri[0]+u[valid,None]*(tri[1]-tri[0])+v[valid,None]*(tri[2]-tri[0])
        iy,ix=np.nonzero(np.isfinite(m[:,:,0]))
        coords=m[iy,ix,2:]
        C=shade(name,*coords.T)
        T[iy+aa*y,ix+aa*x]=C
        done[iy+aa*y,ix+aa*x]=True
    print('coverage',done.mean())
    # nearest paint bleed past boundaries, needed by mip filters
    for step in range(12):
        for axis in (0,1):
            for stepdir in [-1,1]:
                mask=~done & np.roll(done,stepdir,axis)
                yy,xx=np.nonzero(mask)
                T[yy,xx]=T[(yy-stepdir*(axis==0))%N,(xx-stepdir*(axis==1))%N]
                done[mask]=True
    T[~done]=[98,57,37]
    out=Image.fromarray(clip(T,0,255).astype('uint8')).resize((1024,1024),Image.Resampling.LANCZOS)
    out.save('tmp/paint.jpg',quality=97,subsampling=0,optimize=True)
source=np.asarray(Image.open('concept.png')).astype(float)
def tap(x,y):
    x=clip(x,0,1534);y=clip(y,0,1022)
    i=np.int32(x);j=np.int32(y)
    f=(x-i)[...,None];g=(y-j)[...,None]
    return (source[j,i]*(1-f)+source[j,i+1]*f)*(1-g)+(source[j+1,i]*(1-f)+source[j+1,i+1]*f)*g
def mix(a,b,f):return a+(b-a)*np.asarray(f)[...,None]
def light(a,f):return a*np.asarray(f)[...,None]
def smooth(a,b,t):
    u=clip((t-a)/(b-a),0,1)
    return u*u*(3-2*u)
def curve(t,x,y):return np.interp(t,x,y)
def table(t,values):return curve(t,np.arange(len(values)),values)
def bell(x,w):return exp(-((x/w)**2))
def vtop(z):return (1705.514602-z)/1.78+20
def rgb(r,g,b):return np.array([r,g,b],float)
def contrast(c,k=1):return (c-115)*k+115
def shade(name,u,v,x,y,z,nx,ny,nz,ao):
    V=vtop(z)
    A=abs(x); f=abs(u%24-12)
    if name.startswith('face'):
        # central features are projected straight on, feathers broaden over cheek to join temple
        a=abs(u%24-12)
        i=12-a
        df=x/1.96
        lim=curve(V,[105,145,175,207,234,260,287,310,321,329],[79,92,92,81,80,81,79,63,45,22])
        xf=clip(df,-lim,lim)
        cf=tap(304+xf,clip(V,111,327))
        # Sculpted locks at temple, clean skin at the join over the cheek
        sx=clip(755+(y+87)*.35,742,785)
        vs=V+6*bell(V-190,40)
        cs=tap(sx,mn(vs,207))
        sidehair=tap(clip(761+(y+93)*.51,757,811),clip(vs-9,143,204))
        cs=mix(cs,sidehair,smooth(183,216,vs))
        shadecheek=tap(clip(737+.29*(y+106),726,763),clip(231+(V-229)*.82,222,263))
        shadecheek=mix(shadecheek,cf,smooth(249,269,V))
        cs=mix(cs,shadecheek,smooth(6.9,5.82,i)*smooth(174,221,V))
        cs=mix(cs,cf,smooth(235,261,V))
        # map back hair
        bh=curve(v,range(15),[299,294,286,273,266,263,255,251,243,236,231,226,222,220,217])
        bx=1241-np.sign(x)*mn(96,A/2.08)
        cb=tap(bx,clip(bh,216,curve(A,[0,60,107,150,193],[298,293,284,266,249])))
        # around the ear pick up the locks painted in profile
        ct=tap(clip(828+(y-69)*.35,832,871),clip(219+(V-194)*.56,212,267))
        cb=mix(ct,cb,smooth(7.1,9.4,i))
        C=mix(cf,cs,smooth(4.9,6.38,i))
        C=mix(C,cb,smooth(6.25,7.35,i))
        C=light(C,1.065-.06*smooth(8,11,i)-.135*bell(v-14,1.1))
    elif name=='jaw':
        C=light(tap(303+clip(x*.27,-24,24),clip(323-z*.0,319,325)),.88)
        C=mix(rgb(158,72,32),C,smooth(0,.36,v))
    elif name.startswith('ear'):
        hx=(A-206)*.57+(y+30)*.22
        hy=(V-244)*.82
        scale=mx(1,np.hypot(hx/26,hy/27))
        front=tap(799+hx/scale,239+hy/scale)
        # extend the cheek and sideburn painting underneath the raised rim
        arc=table(u,[6,6,6,6,6,6,7,8,8,8,8,8,8,7,6])
        h=table(u,[3,4,5,6,7,8,8,8,7,6,5,4,3,3,3])
        side=shade('face',arc,h,x,y,z,nx,ny,nz,ao*0)
        C=mix(side,light(front,1.09+nz*.11-.19*ny),smooth(.12,1.47,v))
    elif name in ('hat','hatcap','centre'):
        a=(u if name=='hat' else (u*24 if name=='hatcap' else u*2))*pi/12
        j=v if name=='hat' else (10+v if name=='hatcap' else 11+v)
        C=straw(a,j,x,y,nz)
    else:C=clothes(name,u,v,x,y,z,nx,ny,nz,ao)
    # ambient falloff with warm bounce in shadow; touches of ochre in highlights
    amount=.42 if name!='face' else .23
    C=C*(1-ao[:,None]*rgb(.84,1,1.1)*amount)
    return C
def mixval(a,b,t):return (1-t)*a+t*b
def straw(a,j,x,y,nz):
    t=table(j,[0,4.3,4.75,5.3,5.95,9.7,10.3,12.5,13.15,14.85,16.65,18.26,20.34])
    t+=.073*sin(a*5-.4*t)+.025*cos(a*9+t)+.019*sin(a*22+.2*t)
    rot=a/(2*pi)
    # Bound and plaited straw running around the brim in concentric courses.
    ridge=t%1
    strand=(rot*48+.35*np.floor(t)+ridge*.62+.12*sin(a*11+t))%1
    grain=3.2*sin(2*pi*(t*5.7+sin(a*29+t)*.24))+2.3*cos(23*t+sin(a*49)+sin(a*16+t*1.7))
    detail=-43*bell(ridge-.06,.073)+17*bell(ridge-.21,.105)+7*sin(ridge*pi)-10*bell(strand-.35,.16)+9*bell(strand-.81,.18)+grain
    detail+=7*sin(9*a+.8*t)+4*sin(31*a-1.7*t)+2*sin(55*a+t*8)
    C=rgb(246,180,64)+detail[:,None]*rgb(.94,1.1,1)
    C+=((nz-.15)*24+cos(a+.73)*13)[:,None]*rgb(1,.94,.94)
    C=light(C,.75+.25*smooth(0,1,j)+.024*bell(j-3.2,.64)-.24*bell(j-5.22,.32))
    C+=smooth(8.1,11.6,j)[:,None]*rgb(7,15,31)
    # seam finished with bias-cut vermilion ribbon
    w=j+.045*sin(5*a+j)+.024*sin(9*a)
    col=rgb(190,43,25)+((12*sin(9*w+sin(a*6)) + 17*cos(a+.34)+grain*.4+26*bell(w-6.96,.1)-37*bell(w-5.63,.52)+18*bell(w-7.2,.13)))[:,None]*rgb(1,.67,.38)
    return mix(C,col,smooth(5.31,5.42,w)*smooth(7.64,7.51,w))
def lime(c):
    return c*rgb(.8,1.08,1.12)+rgb(0,0,6)
def verdant(c):
    return c*rgb(.74,1.14,1.23)+rgb(-5,9,13)
def clothes(name,u,v,x,y,z,nx,ny,nz,ao):
    K=abs(x)
    s=1 if name[3:4]=='R' else -1
    if name=='shirt':
        i=abs(16-u)
        pv=table(v,[334,343,351,368,402,448,486,517,532,550,561,583,612,643])
        # shoulders roll from collar into sleeve 
        span=table(v,[35,42,53,97,101,99,98,101,95,97,99,103,106,108])
        w=table(i,[0,38,71,84,88,84,70,38,0])*span/100
        w+=2*sin(pv*.061)*smooth(3,6,v)*smooth(9,6,v)
        w=mn(w,curve(pv,[334,341,349,362,372,395,475,500,522,541,565,650],[30,38,55,92,98,99,84,84,86,85,90,100]))
        # mirror apron leather at the carrot. The carrot has its own sculpted silhouette.
        U=303+np.sign(x)*w
        front=mix(tap(U,pv),tap(303-w,pv),smooth(9,16,w)*smooth(441,452,pv))
        pvback=pv+curve(pv,[330,400,510,530,550,645],[0,0,0,-4,-5,4])
        wb=mn(table(i,[0,40,73,85,87,82,64,34,0])*span/100,curve(pv,[331,348,360,390,490,524,541,650],[31,40,93,98,83,81,84,97]))
        back=tap(1241-np.sign(x)*wb,pvback)
        C=mix(front,back,smooth(3.1,4.65,i))
        side=tap(1218+10*cos(1.78*i),clip(pv,390,501))
        C=mix(C,side,smooth(2.04,2.49,i)*smooth(5.78,5.5,i)*smooth(520,493,pv)*smooth(370,389,pv))
        g=smooth(-2,11,C[:,1]-C[:,0])
        C=mix(C,verdant(C),g)
        C=light(C,1.04+.055*nz-.03*nx-.1*bell(i-4,1.25))
        # hand painted drop shadows, apron piping
        C=light(C,1-.28*bell(x-100,39)*bell(z-787,73)*smooth(-70,-105,y))
        C=mix(rgb(164,73,34),C,smooth(.48,1.29,v))
    elif name.startswith('arm'):
        t=u*pi/6
        cross=sin(t)
        c=cos(t)
        # sample along the length of the bent sleeve, keeping the cuff perpendicular to the arm
        cx=table(v,[377,395,414,422,427,439,441,447,464,468,486,515,527,533])
        cy=table(v,[388,398,414,430,439,452,455,460,478,481,513,555,572,596])
        w=table(v,[18,34,42,45,48,43,46,48,47,33,27,18,22,24])
        xx=cx+cross*w*.8
        yy=cy-cross*w*.58
        xx=mn(xx,curve(yy,[357,368,379,400,418,438,453,475,503,527,553,572,600],[394,411,420,432,445,466,480,495,505,520,535,549,558]))
        xx=mx(xx,curve(yy,[360,390,437,460,475,494,515,529,560,577,600],[383,386,391,402,416,433,445,460,499,504,509]))
        front=tap(xx,yy)
        # local cloth modelling over the upper arm
        base=verdant(front)
        base=mix(base,verdant(tap(408+cross*10,417+18*sin(4*v))),smooth(4.1,5.45,v)*.89)
        base=light(base,.93+.105*cos(3.33*(v-4.2)+1.6*sin(t*1.3))+.09*cos(t))
        cuffv=clip((v-5.54)/3.05,0,1)
        cuff=tap(444+24*cuffv+28*cross,463+26*cuffv-20*cross)
        cuff=lime(cuff)
        cuff=light(cuff,.91+.12*cross+.06*c+.05*sin(v*5.3+c)+.06*bell(v-7.8,.22))
        C=mix(base,cuff,smooth(5.12,5.3,v))
        C=light(C,1-.32*bell(v-5.11,.39)-.25*bell(v-8.88,.28))
        C=mix(C,skin(u,v,x,y,z,nx,ny,nz,'arm'),smooth(8.73,8.87,v))
        C=light(C,1+.07*nz-.03*nx-.23*bell(v,.84)*bell(cross+1,.52))
        k=u%12
        seam=shade('shirt',16+np.sign(x)*table(k,[2,2,3,4,5,6,6,6,5,4,3,2,2]),table(k,[4,3,3,3,3,3,4,5,5,5,5,5,4]),x,y,z,nx,ny,nz,ao*0)
        C=mix(C,seam,smooth(.65,0,v)*smooth(2,-6,seam[:,0]-seam[:,1])*smooth(.04,-.55,cross))
        # raised hem and short thread catches around the turned sleeve
        band=v+.046*sin(t*3)
        C=light(C,1-.10*bell(band-8.05,.062)+.08*bell(band-7.94,.065))
        C+=rgb(21,16,8)*(bell(band-7.76,.044)*smooth(-.7,0,cos(35*t)))[:,None]
    elif name.startswith(('digit','thumb')):
        C=skin(u,v,x,y,z,nx,ny,nz,name[:5])
    elif name.startswith('sole'):
        band=abs(sin((v-.08-abs(u-.5)*.18)*pi*10))
        t=mx(abs(u-.5)*2,abs(v-.5)*2)
        C=rgb(90,52,38)+(-30*smooth(.48,.23,band)+13*bell(band-.59,.19)-29*bell(v-.7,.055)-18*smooth(.75,.94,t))[:,None]*rgb(1,.78,.7)
    elif name.startswith('leg'):
        C=leg(u,v,x,y,z,nx,ny,nz,s)
    elif name in ('carrot','stem'):
        a=(u/8 if name=='carrot' else u)*2*pi-.77
        t=v if name=='carrot' else v-1
        w=table(t,[.075,.68,.91,1,1.36,1.85,2.05])
        g=sin(a)
        root=tap(341+12*w+13*g,551-44*w+3*g)
        if name=="stem":root[:]=rgb(119,57,29)
        root=mix(root,rgb(250,118,19),.21)
        root=light(root,1.04+.08*nz-.17*nx-.18*ny-.25*bell(t-2.85,.32))
        leaf=tap(362+clip((x-119)*.45,-20,17),clip(503-(z-834)*.5,459,504))
        leaf=mix(leaf,rgb(120,205,46),clip(.32+smooth(leaf[:,1],leaf[:,1]+24,leaf[:,0])*.58,.32,.92))
        leaf=light(leaf,.92+.22*nz+.22*bell(t-5.56,.54)-.24*bell(sin(a*3.5-.05*t),.45))
        C=mix(root,leaf,smooth(2.63,2.94,t))
        if name=='stem':
            lip=tap(303-clip(x*.535,38,74),clip(554+(751-z)*.6,544,559))
            C=light(lip,1.16+.04*ny-.14*bell(z-760,5.4))
        else:
            C=light(C,1-.29*bell(z-759,10)-.07*bell(z-837,5))
            C=light(C,1-.17*(bell(x-104,4)+bell(x-140,4))*smooth(843,876,z))
    return C
def skin(u,v,x,y,z,nx,ny,nz,part):
    side=np.sign(x)
    l=.025-.07*nx-.048*ny+.21*nz+.045*nx*side
    l+=.057*bell(nx*side-.6,.37)*bell(nz-.5,.32)
    a=rgb(216,112,50)+l[:,None]*rgb(202,180,122)
    if part=='arm':
        a+=bell(v-12.66,.35)[:,None]*rgb(9,-6,-6)
        a+=rgb(18,13,6)*(bell(v-12.64,.26)*smooth(.15,.92,cos(u*6.28))*smooth(8,11,u))[:,None]
        a+=rgb(11,10,5)*(bell(v-10,.51)*bell((u-13),1.2))[:,None]
        # A scattering of freckles on the sunlit forearm
        for du,dv,r in [(12.7,9.98,.078),(13.13,10.1,.053),(14.26,10.02,.074),
                        (12.55,10.28,.057),(13.04,9.65,.068),(13.75,10.48,.065),
                        (13.26,9.88,.044),(13.96,9.56,.082),(14.19,12.41,.08)]:
            a-=rgb(46,34,18)*(bell(u-du,r)*bell(v-dv,r*.71))[:,None]
        a=light(a,1-.31*bell(v-8.72,1.08)-.052*bell(v-11.16,.36)-.09*smooth(12.6,13,v))
    else:
        t=(u/(8 if part=='thumb' else 6))*2*pi
        nail=smooth(.77,.92,np.cos(t-(1.78 if part=="thumb" else 1.57)))*smooth(.45,.31,abs(v-1.97))
        a=light(a,1-(.09 if part=="digit" else .028)*bell(v,.74)-.09*bell(v-1.38,.12)*smooth(-.3,-.92,nx*side))
        a=light(a,1-.095*bell(v-1.15,.16)*smooth(-.26,.6,nx*side)+.12*bell(v-1.4,.21))
        a=mix(a,rgb(255,174,113),nail*.72)
        a+=rgb(26,29,23)*(nail*bell(v-1.76,.072))[:,None]
    return a
def leg(u,v,x,y,z,nx,ny,nz,s):
    i=u%12; a=(i-1)*pi/6
    # two co-ordinated leather fronts; a dark trouser inseam under the split 
    pv=table(v,[643,676,718,740,749,761,780,799,811,814,821,848,855,861,887,901,912,931,950,958,975,979])
    right=sin(a)
    legpos=clip(1174-right*37,1144,1209)
    # back and side down the knee.
    pant=tap(legpos,clip(pv,650,807))
    pant=light(pant,1.06+.096*nz-.18*bell(v-4.2,1.21)-.12*bell(right+1,.38))
    sidepant=tap(1190+9*cos(a*2+.03*v),clip(pv,649,805))
    pant=mix(pant,light(sidepant,1.06+.135*nz-.09*bell(v-4.2,1.21)),smooth(.1,.87,right))
    pant=light(pant,1-.23*bell(i-4.22,.06)+.11*bell(i-4.32,.06))
    dw=abs(x)/1.68
    ww=curve(i,[0,1,2,3,4,5,6,7,8,9,10,11,12],[0,41,75,94,104,111,115,116,117,116,112,0,0])
    dw=mixval(ww,dw,smooth(0,1.2,v))
    dw=mn(dw,curve(pv,[643,680,730,744,749],[105,111,119,116,111]))
    dw=mx(dw,curve(pv,[643,680,700,732,750],[0,0,4,8,13]))
    pv2=mn(pv,749-.0017*(dw-47)**2)
    apron=tap(303+dw*s,pv2)
    apron=light(apron,1.04-.19*bell(i-3.1,.71)-.12*smooth(1.7,4,v))
    # folded outer apron selvedge and shaded cut at inside
    inside=mn(i,12-i)
    wd=np.where(i>7,i-12,i)
    edge=curve(v,[0,1,3,4],[3.47,3.0,2.88,2.86])-wd
    apron=light(apron,1-.34*bell(edge,.12)+.18*bell(edge-.16,.1)-.26*bell(wd+.14,.12))
    C=mix(pant,apron,smooth(-.14,.01,edge)*smooth(-.26,-.1,wd)*smooth(4.21,3.97,v))
    # lime felt turnover
    cuff=lime(tap(1168-right*44,clip(pv,817,852)))
    cuff=light(cuff,1+.13*nz-.036*nx-.053*ny+.067*cos(4*v+cos(a)))
    C=mix(C,cuff,smooth(8.35,8.61,v))
    band=v+.054*sin(4*a)
    C=light(C,1-.11*bell(band-11.18,.102)+.09*bell(band-11.03,.095))
    C+=rgb(28,22,13)*(bell(band-10.84,.042)*smooth(-.56,.14,cos(34*a)))[:,None]
    # leather: map counter in rear view, toe cap from front & profile
    upper=tap(1167-right*39,clip(pv,859,975))
    ox=table(v,[0]*13+[369,370,373,377,379,380,380,380,380])
    toe=tap(ox+right*curve(v,[13,15,16,18,19],[38,41,46,47,48]),clip(pv,859,975))
    sx=curve(y,[-199,-164,-115,-82,-61,-42,-13,33,85],[658,678,703,717,729,749,773,802,832])
    sx=mx(sx,curve(pv,[858,884,897,903,910,921,939,979],[724,722,712,690,677,665,659,658]))
    leather=tap(sx,clip(pv,858,976))
    Cboot=mix(upper,toe,smooth(-.64,.0,cos(a)))
    Cboot=mix(Cboot,leather,smooth(.43,.97,abs(sin(a))))
    Cboot=mix(Cboot,rgb(86,44,25),smooth(80,132,Cboot[:,2]))
    Cboot=light(Cboot,1.12+.05*nz-.29*bell(v-12.8,1.11)-.072*nx-.19*bell(v-18.45,.37))
    C=mix(C,Cboot,smooth(12.41,12.66,v))
    # join the drop to the waist across the seat
    rim=shade("shirt",16+s*mn(i,8),np.full_like(v,13),x,y,z,nx,ny,nz,v*0)
    C=mix(C,rim,smooth(.84,0,v)*smooth(2,3,i)*smooth(9,8,i))
    return C
if __name__=='__main__':render()
