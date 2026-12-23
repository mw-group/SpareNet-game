"""Colour-only UV bake. The brushwork in paint.jpg supplies the small-scale pigment."""
import numpy as np
from numpy import sin,cos,exp,sqrt

def sat(x):
    return np.clip(x,0,1)
def smooth(a,b,t):
    v=sat((t-a)/(b-a))
    return v*v*(3-2*v)
def ramp(v,colors,keys=None):
    c=np.array(colors)
    if keys is None:keys=np.linspace(0,1,len(c))
    return np.stack([np.interp(v,keys,ch) for ch in c.T],axis=-1)
def mix(a,b,r):
    r=r[...,None]
    return a*(1-r)+b*r
def mirror(t):
    return 1-np.abs(t%2-1)

def sample(x,y):
    # The source is sRGB. Coordinates are expressed in the original paint grid.
    x=np.clip(x*(brush.shape[1]-1)/1253,0,brush.shape[1]-1.001)
    y=np.clip(y*(brush.shape[0]-1)/1253,0,brush.shape[0]-1.001)
    i,j=x.astype(int),y.astype(int)
    return mix(mix(brush[j,i],brush[j,i+1],x-i),mix(brush[j+1,i],brush[j+1,i+1],x-i),y-j)

def value(c):return c @ [.37,.52,.11]
def foliage(x,y):
    return (value(sample(4+1245*mirror(x),4+825*mirror(y)))-41)/171

def wood(u,v):
    xx=.14+u*.405
    # Blend around the reverse of the trunk to close the grain.
    t=smooth(.40,.50,u)
    a=sample(mirror(xx)*1246,843+405*mirror(v))
    b=sample(mirror(xx-.405)*1246,843+405*mirror(v))
    return (value(mix(a,b,t))-44)/130

pinePalette=[(23,38,41),(26,57,53),(41,84,65),(64,111,68),(106,144,68),(165,181,68),(217,208,82),(255,232,141)]
woodPalette=[(46,24,32),(81,38,37),(117,53,38),(160,77,46),(201,111,62),(244,166,95),(255,215,134)]
def tree(tag,S,T,P,N):
    x,y,z=P.T
    nx,ny,nz=N.T
    l=.79*nz-.49*nx-.36*ny
    if tag=='sole':
        return np.full_like(P,[111.,113.,60.])
    if tag in ('lee','wind','bark','farwood'):
        trunk=tag in ('bark','farwood')
        if trunk:
            u=(S-6)/120-.5 if tag=='bark' else (S-478)/28-.5
            # Curl around a central knot and run the grain up into each arm.
            v=.446-(z-1.97)*.52
            a=wood(u+.012*sin(z*4),v)
            b=wood(.30-u*.68+.08*sin(z*2.3),v*.91)
            grain=a*(.66+.34*smooth(1.,1.65,z))+b*.34*smooth(1.65,1.,z)
            lit=-.76*nx-.55*ny
            w=.29+.45*grain+.18*lit+.06*nz
            w-=.136*smooth(2.71,3.76,z)+.12*smooth(.95,0.,z)
        else:
            u=(S-136)/56-.5
            v=(T-(264 if tag=='lee' else 383))/105
            grain=wood(u*.73+.265,v*.84)
            w=.19+.40*grain+.164*l-.22*smooth(.48,0.,v)
            uu=np.interp(u,[-.5,-.25,0,.25,.5],[-.5,-1/3,-1/6,0,.5] if tag=='lee' else [-.5,0,1/6,1/3,.5])
            vv=.446-(z-1.97)*.52
            a=wood(uu+.012*sin(z*4),vv)
            gain=smooth(.68,1.,v)
            wt=.29+.45*a+.18*(-.76*nx-.55*ny)+.06*nz-.136*smooth(2.71,3.76,z)
            w=w*(1-gain)+wt*gain
        col=ramp(w,woodPalette)
        # A broken moss line scallops over the root flare.
        if trunk:
            f=foliage(u*1.95+.81,z+.38)
            level=.405+.18*sin(19*u+2*z)+.06*cos(46*u)+.083*cos(33*u-.8)+.26*f
            moss=ramp(.21+.43*f+.18*lit+.192*z,[(47,59,43),(80,87,42),(133,141,51),(178,181,71),(230,204,98)])
            col*=1-.22*exp(-((z-level-.048)/.079)**2)[:,None]
            col=mix(col,moss,smooth(.05,-.032,z-level))
            col=mix(col,[186,191,115],.86*smooth(.19,-.08,z))
            col=mix(col,[255,234,182],smooth(-.07,-.35,z))
        return col
    # Illumination stays in object space on the crowns and the return around the lip.
    little=tag.startswith('little')
    if tag in ('farleaf','fartop'):
        f=foliage(x*.317+.045*y+.525,.88-(z-4.1)*.438)
        low=smooth(-.41,-.85,x)
        rim=5.62-.61*low-.241*sat((x-1.36)/1.4)
        value=.183+.521*smooth(-1.,.102,z-rim)+.076*l+.53*(f-.38)
        value-=.19*exp(-((x+.42+.34*(z-4.94))/.245)**2)
        value+=.09*exp(-((x+1.3)/.54)**2-((z-4.735)/.22)**2)
        col=ramp(value,pinePalette)
        w=smooth(.21,.075,abs(z-(3.938+.34*abs(x)+.107*smooth(-.05,.1,x))))
        w*=smooth(1.17,.64,abs(x))
        # The reflected warm light and blue shadow under the fork are kept on this LOD.
        col=mix(col,[62,88,72],smooth(4.64,4.38,z)*smooth(.87,.26,abs(x+.22))*smooth(3.91,4.17,z))

        return mix(col,ramp(.279+.12*l+.11*f,woodPalette),w)
    if tag in ('little','leaves'):
        u=(S-6)/(282 if little else 500)
        t=(T-(160 if little else 6))/(94 if little else 144)
        f=foliage((u*1.81 if little else u*3.11)+.013*sin(6*t),.098+t*(.58 if little else .83)+.043*sin(u*18))
        f=f*(1-smooth(.94,1.,u))+foliage(.013*sin(6*t),.098+t*(.58 if little else .83))*smooth(.94,1.,u)
        f2=foliage(3.1*u+.17,t*1.5+.24)
        f=f*.94+f2*.06
        amp=.58*(.72+.28*smooth(-.87,.08,l))
        edge=np.minimum(smooth(0.,.15,t),smooth(1.,.87,t))
        grain=(f-.39)*amp*edge+(foliage(.25+x*.195+.029*cos(6*y),y*.265+.46)-.39)*.31*(1-edge)
    else:
        f=foliage(.25+x*.195+.029*cos(6*y),y*.265+.46)
        grain=.31*(f-.39)
    lit=.442+.256*l+.104*nz
    if little:
        lit-=.19*smooth(-1.48,-.49,x)*smooth(4.27,4.94,z)
    else:
        lit-=.164*exp(-((x-1.79+.26*y)/.22)**2-((y+.5)/.92)**2)
        lit-=.135*smooth(.11,-.63,x)*smooth(5.43,4.95,z)
        lit+=.044*sin(4*x+2*y)-.112*exp(-((x-.29-.4*y)/.27)**2-((y+.69)/.62)**2)
    col=ramp(lit+grain,pinePalette)
    if tag in ('under','little_under'):
        # Hand drawn branchlets splay into the shaded underside.
        ox,oy=(-1.112,-.251) if little else (.891,.022)
        s=.64 if little else 1.
        dx,dy=(x-ox)/s,(y-oy)/s
        rad=np.hypot(dx,dy)
        twigs=[(-1.28,-.14,.111),(-.65,.82,.107),(.84,.64,.082),
               (1.58,.09,.115),(.35,-.93,.102),(-.54,-.71,.063)]
        ink=dx*0
        for i,(a,b,w) in enumerate(twigs):
            q=(dx*a+dy*b)/(a*a+b*b)
            r=(dx*b-dy*a)/np.hypot(a,b)+.058*sin(q*6+i)*q
            ink=np.maximum(ink,smooth(.025,-.019,np.abs(r)-w*sat(1.-q))*smooth(-.2,.1,q))
        ink=np.maximum(ink,smooth(.29,.14,rad))
        col*=1-.44*exp(-rad[:,None]**2/.29)
        col=mix(col,ramp(.16+.13*f+.036*sin(46*rad),woodPalette),ink)
    return col

def near_colour(near,pixels,P,N):
    """Project the close crown and bough colours onto the distance shell."""
    # Project each texel onto the closest visible pad. Breaking ties with
    # surface orientation keeps the side light away from downward faces.
    coords=np.zeros((len(P),2))
    best=np.full(len(P),100.)
    for tag,f,uv in zip(near.tags,near.F,near.U):
        if tag in ('bark','sole'):continue
        a,b,c=near.P[f]
        normal=np.cross(b-a,c-a)
        normal/=np.linalg.norm(normal)
        A,B=b-a,c-a
        H=np.stack([A,B],axis=1)
        v=(P-a)@np.linalg.pinv(H).T
        outer=np.any(v<0,axis=1)|(v.sum(1)>1.)
        # Clamp exterior points to the nearest edge.
        if outer.any():
            d=P[outer]
            e=np.array([a,b,c])
            l=np.array([b-a,c-b,a-c])
            t=sat(np.einsum('ijk,jk->ij',d[:,None,:]-e,l)/(l*l).sum(1))
            r=e+t[:,:,None]*l-d[:,None,:]
            edge=np.argmin((r*r).sum(2),axis=1)
            t=t[np.arange(len(d)),edge]
            v[outer]=np.column_stack([np.where(edge==0,t,np.where(edge==1,1-t,0)),
                                       np.where(edge==1,t,np.where(edge==2,1-t,0))])
        delta=P-a-v@H.T
        cost=(delta*delta).sum(1)+.044*(1-N@normal)
        indices=(cost<best)
        best[indices]=cost[indices]
        coords[indices]=uv[0]+v[indices]@(uv[1:]-uv[0])
    # A short box filter consolidates needles into the colour read at 60 m.
    X,Y=np.rint(coords-.5).astype(int).T
    taps=np.array([pixels[Y+j,X+i] for j in (-1,0,1) for i in (-1,0,1)])
    # Padding is filled after projection. Exclude empty texels at UV seams.
    c=taps.sum(0)/np.maximum((taps[:,:,0]>0).sum(0),1)[:,None]
    return c,smooth(.23,.025,best)

def bake(models,brushwork):
    global brush
    brush=brushwork
    pine=next(m for m in models if m.name=="m3-pine")
    size=512
    pix=np.zeros((size,size,3))
    mask=np.zeros((size,size),bool)
    # Rasterise triangles by array operations on their bounding rectangles.
    for m in models:
        for tag in sorted(set(m.tags)):
            chunks=[]
            for i,(idx,uv) in enumerate(zip(m.F,m.U)):
                if m.tags[i]!=tag:continue
                a,b,c=uv
                x,y=uv.min(0).astype(int)
                X,Y=uv.max(0).astype(int)
                t,s=np.mgrid[y:Y+1,x:X+1]+.5
                st=np.stack([s.ravel(),t.ravel()],axis=-1)
                vw=(st-a)@np.linalg.inv(np.array([b-a,c-a]))
                bary=np.c_[1-vw.sum(1),vw]
                k=(bary>=-1.e-6).all(axis=1)
                if k.any():
                    chunks.append(np.c_[st[k],bary[k]@m.P[idx],bary[k]@m.N[idx]])
            if not chunks:continue
            a=np.concatenate(chunks)
            s,t=a[:,0],a[:,1]
            P,N=a[:,2:5],a[:,5:]
            N=N/np.maximum(1.e-6,np.linalg.norm(N,axis=1)[:,None])
            if m.name.startswith('m3-pine'):
                col=tree(tag,s,t,P,N)
                if tag in ('farleaf','fartop'):
                    src,amount=near_colour(pine,pix,P,N)
                    col=mix(col,src,amount*.56)
            else:
                col=blade(tag,s,t,P,N)
            ix,iy=s.astype(int),t.astype(int)
            mask[iy,ix]=True
            pix[iy,ix]=col
    print('Atlas coverage',mask.mean())
    # Expand hue and value across the gutters before JPEG encoding.
    for i in range(28):
        if mask.all():break
        around=np.zeros_like(pix)
        den=np.zeros_like(mask,dtype='f')
        for axis in (0,1):
            for step in (-1,1):
                around+=np.roll(pix,step,axis)
                den+=np.roll(mask,step,axis)
        k=(~mask)&(den>0)
        pix[k]=around[k]/den[k,None]
        mask[k]=True
    return np.clip(pix,0,255)

def blade(tag,S,T,P,N):
    k=int(tag[-1])
    from coast import swatches
    start,width=swatches[k]
    u=(S-start)/width
    t=(506-T)/154
    x,y,z=P.T
    dry=k<4
    r=u+.012*sin(t*18+k)+.023*sin(9*t+3*k)
    # Broken grooves, occasional fine fibres with the stroke following the midrib.
    fleck=(sin(r*94+t*23)+sin(43*r-4*t)+cos(72*r+13*t))*.017
    edge=exp(-((u-.047)/.044)**2)+exp(-((u-.952)/.046)**2)
    ridge=.158*exp(-((r-.456)/.048)**2)-.15*exp(-((r-.536)/.056)**2)
    if dry:
        v=.118+.68*t+.10*cos((r-.23)*7.4)+ridge+.14*edge+fleck
        v+=.071*sin(r*36+sin(t*7))+.087*sin(t*8.6-1.88*k)
        v-=.09*exp(-((r-.83)/.065)**2)
        shade=[(61,76,41),(89,112,48),(136,160,66),(186,192,91),(226,213,129),(255,241,175)]
        gold=[(90,75,36),(142,118,44),(190,150,61),(221,180,80),(249,209,117),(255,244,180)]
        if k==1:shade=[(42,77,48),(71,112,62),(128,161,83),(164,193,109),(217,215,128),(254,241,174)]
        if k==2:shade=gold
        if k==3:
            stem=.195+t*.61+.11*cos((r-.3)*7.0)+fleck
            # Paired overlapping spikelets picked out against the amber stem.
            a=(t-.47-.085*abs(r-.5))*15
            v=.415+.24*t+.121*cos(6.28*a)+.122*sin(6.28*a)+fleck+.094*edge+.094*sin(13*r)+.065*cos((r-.29)*6.28)
            b=smooth(.441,.493,t)
            v=v*b+stem*(1-b)
            shade=[(76,83,39),(126,118,52),(185,126,46),(231,161,61),(255,210,111),(255,240,169)]
        col=ramp(v,shade)
        col=mix(col,[169,189,106],.94*smooth(.127,-.014,t))
        return mix(col,[255,234,182],.96*smooth(.042,0,t))
    # Thin luminous outer membrane, undulating shading and raised central rib.
    v=.124+.534*t+.107*sin(16*t-6+k*.4)+.084*cos(6.2*r+3*sin(8*t))
    v+=fleck+.14*edge+1.14*ridge+.045*cos(31*r+sin(t*8)*2)+.032*sin(77*t+9*abs(r-.5))
    v+=.11*exp(-((r-.39-.095*sin(t*12))/.19)**2)
    wine=[(38,26,38),(73,32,50),(127,41,57),(166,54,54),(215,86,62),(241,136,77),(255,190,99)]
    olive=[(30,47,40),(52,72,37),(96,104,34),(148,140,38),(194,168,56),(235,191,78),(255,229,130)]
    if k==6:
        olive=[(33,46,43),(53,76,45),(73,103,47),(116,140,58),(173,164,52),(213,188,71),(254,227,124)]
    col=ramp(v,wine if k==5 else olive)
    if k in (4,5):
        for i,(c,d,w,h) in enumerate([(.39,.338,.204,.059),(.656,.438,.177,.049)] if k==4 else [(.415,.493,.219,.054)]):
            a=(r-c)/w
            b=(t-d)/h
            a=a+b*(.27 if not i else -.29)
            rad=sqrt(a*a+b*b)
            shine=.347-.17*a+.221*b+.16*(1-rad)+.79*exp(-((a+.31)**2+(b-.445)**2)*21)+.32*exp(-((rad-.85)/.133)**2)
            jewel=ramp(shine,[(94,45,26),(163,81,25),(223,132,30),(253,185,55),(255,219,122),(255,249,195)])
            col=col*(1-.51*exp(-.69*((a-.2)**2+(b+.38)**2)))[:,None]
            col=mix(col,jewel,smooth(1.09,.86,rad))
    col=mix(col,[52,72,43],.72*smooth(.22,.07,t))
    return mix(col,[149,155,88],smooth(.085,.008,t))
