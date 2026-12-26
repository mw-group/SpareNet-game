from sculpt import *
from pathlib import Path
def pack(ms):
    sizes={k:(w,h) for m in ms for k,(w,h) in m.sizes.items()}
    def layout(scale,mode):
        bins=[(0,0,1024,1024)];r={}
        # Preserve the original hammer UVs and source texel density exactly.
        fixed={'billet':(245,458,251,398,1),'peen0':(893,161,129,122,1),
               'peen-1':(866,283,129,122,1),'haft':(0,913,379,94,1),
               'butt':(951,980,39,39,0),
               'shirt':(0,0,272,458,1),'face':(0,458,245,455,1),
               'legR':(272,0,226,395,0),'legL':(498,0,395,226,1),
               'armR':(498,226,368,238,1),'armL':(496,464,368,202,1),
               'lead1':(496,667,226,308,0),'lead0':(722,666,204,168,0)}
        for key in [*fixed,*sorted(sizes.keys()-fixed.keys(),key=lambda k:(-max(sizes[k])**mode*min(sizes[k])**(1-mode),k))]:
            if key in fixed:
                x,y,w,h,f=fixed[key]
            else:
                w,h=sizes[key]
                w,h=int(w*scale)+10,int(h*scale)+10
                options=[(min(W-a,H-b),max(W-a,H-b),x,y,a,b,f) for x,y,W,H in bins for a,b,f in [(w,h,0),(h,w,1)] if W>=a and H>=b]
                if not options:return
                _,_,x,y,w,h,f=min(options)
            r[key]=(x+5,y+5,w-10,h-10,f)
            free=set()
            for X,Y,W,H in bins:
                if X>=x+w or Y>=y+h or X+W<=x or Y+H<=y:free.add((X,Y,W,H));continue
                if X<x:free.add((X,Y,x-X,H))
                if Y<y:free.add((X,Y,W,y-Y))
                if X+W>x+w:free.add((x+w,Y,X+W-x-w,H))
                if Y+H>y+h:free.add((X,y+h,W,Y+H-y-h))
            bins=[b for b in free if not any(b!=(X,Y,W,H) and X<=b[0] and Y<=b[1] and X+W>=b[0]+b[2] and Y+H>=b[1]+b[3] for X,Y,W,H in free)]
        return r
    for scale in np.arange(1.12,.85,-.005):
        for mode in [.78,1,.62,.5]:
            res=layout(scale,mode)
            if res:break
        if res:break
    assert res
    print('uv scale',scale)
    rects=[]
    for x,y,w,h,_ in res.values():
        assert x>=5 and y>=5 and x+w<=1019 and y+h<=1019
        for l,t,r,b in rects:
            assert max(x-r,y-b,l-x-w,t-y-h)>=10
        rects.append((x,y,x+w,y+h))
    for m in ms:
        m.UV=np.empty_like(m.U)
        for key in m.sizes:
            x,y,w,h,f=res[key]
            q=m.tags==key;u=m.U[q].copy()
            # Reserve more of the shirt for the long runs and the much
            # taller right side. The anterior cloth sits under the apron.
            if key=='shirt':
                u[:,:,0]=np.interp(u[:,:,0],[0,.0625,.125,.375,.5,.5625,.625,.875,.9375,1],
                                          [0,.052,.084,.179,.262,.327,.407,.818,.907,1])
                u[:,:,1]=np.interp(u[:,:,1],[0,.28,.54,.75,.855,.927,1],
                                          [0,.206,.426,.624,.769,.873,1])
            if key=='throat':
                u[:,:,0]=np.interp(u[:,:,0],[0,.0625,.125,.1875,.3125,.5,.8125,1],
                                          [0,.112,.244,.373,.535,.636,.85,1])
            if f:u=np.stack([u[:,:,1],1-u[:,:,0]],axis=-1)
            m.UV[q]=[x,y]+u*[w,h]
            assert u.min()>=-1e-6 and u.max()<=1.00001,(key,u.min(),u.max())
def pixels(uv):
    a,b,c=uv-.5
    x,y=np.ceil(np.min([a,b,c],axis=0)).astype(int)
    X,Y=np.floor(np.max([a,b,c],axis=0)).astype(int)
    u,vv=a-c,b-c;det=u[0]*vv[1]-u[1]*vv[0]
    if abs(det)<1e-7:raise ValueError(uv)
    iy,ix=np.mgrid[y:Y+1,x:X+1].reshape(2,-1)
    r=ix-c[0];s=iy-c[1];A=(r*vv[1]-s*vv[0])/det;B=(s*u[0]-r*u[1])/det
    W=np.column_stack((A,B,1-A-B));q=(W>=-1e-7).all(1)
    return iy[q],ix[q],W[q]
def samples(m,k,Q):
    YY=[];XX=[];L=[];N=[];P=[];U=[];G=[]
    for i in np.where(m.tags==k)[0]:
        y,x,w=pixels(m.UV[i]);tri=m.F[i]
        if not len(x):continue
        YY.extend(y);XX.extend(x);L.append(np.repeat(m.fn[i:i+1],len(w),axis=0))
        N.append(w@m.N[tri]);P.append(w@m.P[tri]);U.append(w@m.U[i]);G.append(w@Q[tri])
    n=np.vstack(N);n/=np.maximum(1.e-7,np.linalg.norm(n,axis=1)[:,None])
    return YY,XX,np.vstack(P),n,np.vstack(L),np.vstack(U),np.vstack(G)
def stamp(a,x,y):
    x=np.clip(x,0,a.shape[1]-1.001);y=np.clip(y,0,a.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(a[j,i],a[j,i+1],x-i),mix(a[j+1,i],a[j+1,i+1],x-i),y-j)
def load(name):
    try:
        import bpy
        im=bpy.data.images.load(str(Path(name).absolute()))
        a=np.empty(im.size[0]*im.size[1]*4,'f');im.pixels.foreach_get(a)
        return 255*(a.reshape(im.size[1],im.size[0],4)[::-1,:,:3]@[.3,.59,.11])
    except ImportError:
        from PIL import Image
        return np.asarray(Image.open(name).convert('L'),float)
def bake(ms):
    global picture,study,cast,pourStudy
    pourStudy=load("concept-pour.png")
    picture=load('concept.png');study=load('portrait-lead.png');cast=load('chest-lead.png')
    pack(ms)
    a=np.full((1024,1024),-1.)
    for m in ms:
        Q=deform(m,stands(0))
        # Guides from the real contour in the rest action. They are only used
        # to limit the width of a painted stroke. All lighting stays in the UVs.
        def envelope(A,B):
            bins=np.linspace(-.6,.6,2401)
            high=np.full_like(bins,-5)
            for t in m.F:
                for i,j in zip(t,np.roll(t,1)):
                    if A[i]>A[j]:i,j=j,i
                    l,r=np.searchsorted(bins,[A[i],A[j]])
                    if l==r:continue
                    w=(bins[l:r]-A[i])/(A[j]-A[i])
                    high[l:r]=np.maximum(high[l:r],mix(B[i],B[j],w))
            return lambda q:np.interp(q,bins,high)
        top=envelope(Q[:,0],Q[:,2])
        # Check the same trace from both quarters and profile. At glancing
        # angles a projected rim can land well inside a face of the model.
        angles=[(cos(radians(t)),sin(radians(t))) for t in (45,90,135)]
        guides=[envelope(a*Q[:,0]+b*Q[:,1],Q[:,2]) for a,b in angles]
        for k in m.sizes:
            y,x,p,n,l,uv,g=samples(m,k,Q)
            tone=paint(k,p,n,l,uv)
            if k in ('throat','chin','face','shirt'):
                # A single plane of lead continues down behind the jaw without
                # picking up the line between the portrait and collar charts.
                xx,yy,zz=p.T
                sw=noise((xx-.64*yy+.31*zz)*39,(yy-.12*zz)*23)
                scuff=noise((xx-.66*yy+.35*zz)*142,(yy+.15*zz)*93)
                mineral=stamp(pourStudy,403+np.abs((xx*515-yy*292)%110-55),
                             521+np.abs((zz*506+yy*84)%191-95))
                val=122+13*sw+5*scuff+.79*(mineral-127)+15*n[:,0]-7*n[:,1]-15*n[:,2]
                val+=17*S((zz-1.641)/.088)
                v=zz-1.608-.52*yy+.14*xx+.006*sw
                val+=28*line(v-.016,.013,.023)-28*line(v+.005,.016,.025)
                val+=12*line(v-.04,.016,.021)
                val=mix(58+11*sw+6*scuff,val,S((zz-1.529-.54*(yy-.05))/.067))
                w=S((.17-yy)/.06)*S((yy+.125)/.05)*S((zz-1.469)/.097)
                w*=S((1.761-zz)/.064)
                # Preserve the runnels of the mask at the temples.
                w*=1-S((yy-.117)/.034)*S((zz-1.58)/.042)
                tone=mix(tone,val,w)

            if k in ('armR','shirt','armL'):
                u,h=uv.T
                xx,yy,zz=p.T; ax=abs(xx)
                # Turn the same pool of grey onto both sides of the arm seam.
                stain=noise((xx+.38*zz)*62-yy*29,zz*21)+.52*noise((xx-.72*yy)*129,zz*135)
                cape=125+15*stain+13*n[:,0]-14*n[:,2]
                cape-=25*line(zz-1.415+.39*ax+.53*yy+.006*stain,.026,.045)
                cape+=29*line(zz-1.462+.57*ax+.63*yy+.004*stain,.017,.024)
                grains=stamp(pourStudy,414+np.abs((xx*545+yy*338)%103-51),
                             536+np.abs((zz*612+yy*148)%168-84))
                cape+=grains-131
                edge=zz-1.346+.063*np.sin(16*xx+3.1)+.44*yy+.031*stain
                edge+=.09*S((xx-.06)/.08)
                if k=='armL':edge-=.04
                cape=mix(32+16*stain,cape,S((edge+.021)/.036))
                if k=='shirt':
                    q=S((ax-.143)/.048)*S((zz-1.23)/.12)*S((1.581-zz)/.107)
                    q*=S((yy+.17)/.047)
                else:q=S((.094-h)/.083)
                tone=mix(tone,cape,q)
                # A single scallop over the seam on the burdened shoulder.
                d=zz-1.427+.29*(xx-.227)-.14*yy+.031*np.cos(28*xx+25*yy-.6)+.004*stain
                glint=44*line(d-.006,.012,.018)-28*line(d+.015,.014,.026)
                brush=S((xx-.126)/.11)*S((.41-xx)/.055)
                tone+=glint*brush


            # Carry a single continuous brushstroke across chart boundaries.
            # Use the geometry of the outer plane, not a contour around each fold.
            if k in ("shirt","armR","armL","legR","legL"):
                X,Y,Z=g.T
                x0,y0,z0=p.T
                streak=noise(32*X+18*Z,24*Y-40*Z)
                dry=.7*streak+.3*noise(105*X-132*Y,230*Z)
                if k=='shirt':
                    t,h=uv.T
                    # Underlight only on the break where the shirt reaches
                    # the hip. Edge falls rapidly to charcoal in profile.
                    ry=y0+.009+.12*(z0-.961)
                    rim=line(ry+.002*dry,.011,.015)*S((abs(x0)-.20)/.032)
                    rim*=S((.996-z0)/.037)*S((z0-.877)/.04)
                    tone=mix(tone,79+8*dry,rim*S(.37+dry))
                if k.startswith('leg'):
                    # Skim the tops of the turned-out folds, leaving the
                    # vertical stretches of cloth in broad unbroken ink.
                    u,h=uv.T
                    o=(u-.51)*.59
                    lip=np.minimum(abs(h-.309-.026*o),abs(h-.573+.065*o))
                    rim=S((.068+.02*dry-abs(o))/.035)
                    rim*=S((.012-lip+.004*dry)/.012)*S(.62+.6*dry+.48*np.cos(88*o))
                    tone=mix(tone,156+18*dry,rim)
                    # Narrow falling wash, short enough to sit entirely on
                    # the upper ridge. Leave an open break at the knee.
                    o=(u-.504)*.59
                    zfold=np.minimum(abs(h-.292-.14*o),abs(h-.558+.14*o))
                    rise=S((.031-zfold+.004*dry)/.018)
                    pool=S((.022-abs(o+.007*streak))/.016)
                    tone+=rise*pool*(18+11*dry)
                    tone=mix(tone,219+16*dry,rise*pool*S(.16+dry+.42*streak))
                if k.startswith('arm'):
                    t,h=uv.T
                    o=(t-.63)*.71
                    rim=S((.012-abs(o+.064*(h-.165)+.003*streak))/.009)
                    rim*=S((h-.089)/.069)*S((.32-h)/.074)*S(.57+.71*dry)
                    tone=mix(tone,212+14*dry,rim*(.73 if k=='armL' else .96))
            if k in ('shirt','armL','armR','throat','face','crown'):
                X,Y,Z=g.T
                d=top(X)-Z
                other=np.stack([fn(a*X+b*Y)-Z for fn,(a,b) in zip(guides,angles)])
                worst=np.max(other,axis=0)
                brush=noise(83*X,41*Y)+.44*noise(370*X,107*Y)
                if k in ('face','crown'):
                    amount=S((.011+.0035*brush-d)/.006)*S((Z-1.654)/.02)
                    amount*=S(.61+.63*np.cos(95*X+.8)+.38*brush)
                    amount*=S((.082-worst)/.034)
                    tone=mix(tone,245+9*brush,amount)
                else:
                    amount=S((.014+.003*brush-d)/.007)*S((abs(X)-.091)/.024)
                    amount*=S((Z-1.406)/.039)*S(.72+.48*np.sin(45*X+.6)+.39*brush)
                    # On a shoulder the forward-sunk head eclipses the inside of
                    # the ridge, so shade the brush back there.
                    amount*=.62+.38*S((.015-np.min(other,axis=0))/.012)
                    amount*=(.23+.77*S((.189-worst)/.113))
                    tone=mix(tone,np.maximum(tone,246+9*brush),amount)
                    if k in ('shirt','armR','armL'):
                        shoulder=S((abs(X)-.227)/.044)*S((Z-1.387)/.055)
                        lip=S((.014+.004*brush-d)/.011)*S((.055-other.min(0))/.053)
                        lip*=shoulder*S(.55+.54*np.cos(54*X+.43)+.33*brush)
                        tone=mix(tone,np.maximum(tone,213+9*brush),lip)
            # The pool catches the upper facets of the frozen splashes
            # and the broken outer contour at waist and elbow.
            if k.startswith('leg'):
                u,h=uv.T
                lobe=.935+.004*np.sin(27*u)+.001*dry
                lip=line(h-lobe,.004,.004)*S(.25+.62*np.sin(32*u)+.45*dry)
                tone=mix(tone,232+7*streak,lip*.87)
            if k.startswith('arm'):
                u,h=uv.T
                wave=.44+.024*np.sin(27*h)+.006*dry
                lip=line(.61*(u-wave),.009,.009)
                lip*=S((h-.424)/.045)*S((.79-h)/.059)*S(.59+.61*np.sin(43*h)+.39*dry)
                tone=mix(tone,234+11*streak,lip*.79)
            a[y,x]=np.clip(tone,4,254)
    mask=a>=0
    print('coverage %.2f%%'%(mask.mean()*100))
    for _ in range(10):
        count=np.zeros_like(a);acc=np.zeros_like(a)
        for d in (-1,1):
            for i in [0,1]:
                count+=np.roll(mask,d,i);acc+=np.roll(a*mask,d,i)
        a=np.where(mask,a,acc/np.maximum(1,count));mask|=count>0
    a[~mask]=65
    # Keep the historic paper outside the UV edges of the shared hammer.
    # JPEG encodes 8x8 tiles. Changing even one background texel can change
    # values across the entire tile, including pixels inside the island.
    y,x=np.mgrid[0:1024,0:1024]
    band=np.zeros(a.shape,bool)
    for l,t,r,b in [(250,463,491,851),(898,166,1017,278),(871,288,990,400),
                    (5,918,374,1002),(956,985,985,1014)]:
        band|=((x>=(l-1)//8*8)&(x<(r//8+1)*8)&(y>=(t-1)//8*8)&(y<(b//8+1)*8)&
               ((x<l+7)|(x>=r-7)|(y<t+7)|(y>=b-7)))
    a[band]=np.load('hammer-bleed.npy',allow_pickle=False)
    return np.rint(a).astype(np.uint8)
def sat(x):return np.clip(x,0,1)
def S(x):x=sat(x);return x*x*(3-2*x)
def line(d,r,soft=.003):return S((r-abs(d))/soft+.5)
def circle(x,y,r):return line(np.hypot(x,y),r)
def noise(x,y):
    def hash(a,b):
        t=np.sin(a*125.342+b*53.878)*42837.128
        return 2*(t-np.floor(t))-1
    i=np.floor(x);j=np.floor(y)
    return mix(mix(hash(i,j),hash(i+1,j),S(x-i)),mix(hash(i,j+1),hash(i+1,j+1),S(x-i)),S(y-j))
def ink(x,y):return stamp(picture,x,y)
def port(x,y):return stamp(study,x,y)
def levels(x,d=1.22,b=0):return (x-90)*d+90+b
def paint(k,p,n,f,uv):
    x,y,z=p.T;nx,ny,nz=n.T;u,h=uv.T
    ax=abs(x)
    a=x-.57*y;b=z+.32*y
    grain=noise((a+.38*b)*230,b*54)*.65+.35*noise(a*476,b*310)
    nib=.44*noise((a+.32*b)*76,b*23)+.56*noise(a*23,b*11)
    dry=grain*.43+nib*.57
    def crest(base,off,gate,width=.010,light=211):
        # A single pass of the brush across the top tangent only.
        t=abs(off+.0025*nib)
        stroke=S((width-t+.002*dry)/.005+.5)*gate
        return mix(base,np.maximum(base,light+15*nib+8*grain),stroke)
    def mantle(base):
        # Map the shoulder paintings into a common surface parameterization.
        # The top of each section falls from the nape to the acromion.
        rise=S((ax-.12)/.18)
        end=1.553-.23*np.minimum(.18,ax)-.13*np.maximum(0,ax-.18)-.31*np.maximum(0,ax-.315)
        dy=end-z
        front=S((y+.052)/.119)
        top=np.interp(ax,[0,.08,.14,.177,.236,.31,.41],[77,62,90,112,139,171,221])
        tx=404-x*(946-165*rise)
        ty=top+dy*(1020-127*rise)
        fy=np.clip(ty,53,402)
        fx=np.clip(tx,56,699)
        breast=stamp(cast,fx,fy)
        backx=1132+x*(944-113*rise)
        backy=top+dy*950-15-36*S((.19-ax)/.128)
        nape=stamp(cast,backx,np.clip(backy,2,385))
        wax=mix(nape,breast,front)
        # Broad turn at the side of the throat. Keep the planes on either
        # side of the neck continuous where the head sinks into the mantle.
        fold=z-1.504+.42*(ax-.121)+.23*y+.006*nib
        side=S((.086-abs(y-.014))/.058)*S((.186-ax)/.056)
        wash=122+13*nib+12*nx+4*grain-27*line(fold-.028,.018,.028)
        wash+=23*line(fold+.004,.013,.016)-17*line(fold+.029,.017,.021)
        wax=mix(wax,wash,.76*side)
        wax-=23*S((y-.085)/.051)*S((1.552-z)/.086)*line(ax-.032,.044,.069)
        # Avoid projecting the edge of the drawn silhouette back onto the other view.
        wax=mix(wax,130+11*nib,S((.021-abs(y))/.037)*S((.031-dy)/.039))
        wax=levels(wax,1.16,-9)+7*nib+5*grain
        wax-=14*S((ax-.195)/.12)
        # The same black fold runs into the nape as at the roots of the sleeves.
        wax-=29*line(ax-.084+.38*y,.032,.046)*S((z-1.483)/.075)*front
        wax-=11*S((ax-.178)/.042)
        wax+=6*np.sign(noise((x+.63*z)*54,(y-.46*x+z)*27))
        wide=S((.145-dy)/.051)
        center=S((.173-ax)/.043)*front
        side=S((-.072-y)/.055)*S((.213-ax)/.055)
        # Follow the scalloped tips of the mantle past the shoulders.
        gate=mix(wide,S((.215-dy)/.044),center)
        gate=mix(gate,S((.158-dy)/.034),side)
        gate*=1-S((.045-abs(y))/.042)*S((dy-.064)/.056)
        base=mix(base,wax,gate)
        return base
    def brush(a,b):
        # Broken blocks of gouache sampled from the new casting study. Mirror
        # the interior passage of the apron to keep it seamless in object space.
        i=406+np.abs((a*524+101)%114-57)
        j=528+np.abs((b*511+124)%230-115)
        return (stamp(pourStudy,i,j)-126)*.88
    def wax():
        wash=brush(x+.29*z-.48*y,z+.33*y)
        val=119+wash+12*nib+6*grain+11*nx-15*nz-9*ny
        return val
    def cascade(base):
        upper=S((z-1.431)/.17)*S((.18-y)/.118)
        # Swing across the high shoulder, from crown down towards the triceps.
        u0=x+.43*(1.59-z)+.59*y
        curve=z-1.615+.52*(x-.158)-.51*y+.036*np.sin(20*x-10*y)+.006*nib
        flow=wax()+9+22*S((z-1.65)/.13)
        flow-=29*line(u0-.128+.01*nib,.035,.047)
        flow+=18*line(u0-.17,.021,.033)
        flow+=19*line(z-1.715+.40*(x-.142)-.67*y+.006*nib,.019,.028)
        flow+=14*line(x+.52*(z-1.641)-.117-.42*y+.009*nib,.021,.029)
        flow-=14*line(curve+.037,.037,.048)
        flow+=23*line(curve-.016,.014,.022)-24*line(curve+.009,.014,.019)
        flow+=6*np.sign(noise((x-.9*y+.32*z)*64,(z-.32*x)*17))
        flow+=20*line(x+.55*(z-1.62)+.33*y-.064+.007*nib,.013,.022)
        flow-=21*line(x+.33*(z-1.65)+.3*y-.031+.005*nib,.017,.033)
        return mix(base,flow,upper)
    def poured(base,d,metal,flare=1):
        # d is the distance above the lower edge of a flow. Roll the lip
        # towards the pool light, leaving an occlusion under the thick return.
        d=d+.003*nib+.001*grain
        base=base-32*line(d+.009,.015,.023)-21*line(d+.005,.007,.009)
        light=flare*(39*line(d-.010,.011,.012)+33*line(d-.003,.003,.004))
        metal=metal+light-15*line(d-.027,.008,.014)
        return mix(base,metal,S((d+.002)/.005))
    if k in ['face','chin','crown','throat']:
        ox,oy,oz=x,y,z
        cap=169+brush(x+.2*z-.32*y,z-.53*y)*.69+9*nib+4*grain+14*nx+10*ny-7*nz
        cap-=38*S((.126-y)/.14)
        cap+=14*line(z-1.744+.055*nx,.013,.020)*S((y-.087)/.074)
        cap+=12*line(y+.53*x-.107+.009*nib,.013,.035)*S((.128-y)/.067)
        if k=='crown':return cap
        if k in ('throat','chin'):
            base=40+11*nib+7*nx-13*ny
            lower=115+brush(x+.3*z-.43*y,z-.29*y)+8*nib+5*grain+8*nx-24*ny
            flow=lower+18*line(ox-.147+.41*(oz-1.581)+.19*oy,.026,.041)
            flow=mix(flow,cap,S((oz-1.585)/.145))
            d=oz-1.535-.56*(oy-.075)+.014*np.cos(42*ox+13*oy)
            val=mix(base,flow,S((d+.016)/.044))
            val=mix(val,62+9*nib+7*grain,S((oy-.065)/.067)*S((1.597-oz)/.038))
            return cascade(val)
        # Inverse of the head sculpture at the mouth and eye basins. The
        # upper vault is a completely new painting, down through the temples.
        x=(ox+.007)/.91
        z=1.8-(1.774-oz)/.859
        y=.111+(oy-.143-.004*S((1.786-oz)/.202))/.925
        ax=abs(x)
        xp=376-x/.000335;yp=32+(1.80-z)*3030
        xs=1170-(y-.111)/.000335
        # Register the two painted views along the edge of the same wax run.
        # Level out the hollows so they never suggest a frowning brow.
        mask=S((z-1.617)/.027)*S((1.704-z)/.027)
        tilt=(ax-.038)*.37*3030*mask
        front=port(np.clip(xp,135,615),np.clip(yp-tilt,55,793))
        front+=2*line(ax-.039,.034,.031)*mask
        sx=xs-np.interp(xs,[780,875,1000,1130,1360],[15,36,15,0,0])*S((yp-503)/92)
        side=port(np.clip(sx,776,1428),np.clip(yp+14,49,915))
        q=S((ax-.053)/.025)*S((.209-y)/.032)
        q=np.maximum(q,S((.162-y)/.033))
        val=mix(front,side,q)
        nape=stamp(cast,1133+x*917,np.clip(88-816*(z-1.533),2,140))
        val=mix(val,nape+5*nib-21,S((.069-y)/.043))
        lead=S((val-107)/44)
        val=levels(val,1.16,-5)+lead*(11+12*S((1.705-z)/.048))+5*nib
        val-=15*S((1.62-z)/.031)
        # Leave a narrow lip of pale unpainted paper where the lead turns under.
        up=port(np.clip(xp,135,615),np.clip(yp-tilt+16,55,793))
        sideup=port(np.clip(sx,776,1428),np.clip(yp+29,49,915))
        diff=lead*S((117-mix(up,sideup,q))/41)*S((y-.084)/.035)
        val+=diff*38*S((1.663-z)/.046)
        val-=14*S((z-1.681)/.069)
        # Lead is cool and opaque. The eye basins remain soft, with no focal dots.
        val+=5*line(z-1.653+.16*ax,.018,.024)*S((y-.15)/.04)
        val-=7*S((z-1.672)/.068)*S((y-.148)/.021)
        gate=np.maximum(S((z-1.692)/.055),S((.171-y)/.089)*S((z-1.60)/.048))
        gate=np.maximum(gate,S((.107-y)/.049))
        val=mix(val,cap,gate)
        x,y,z=ox,oy,oz
        val=mix(val,cascade(val),S((.109-oy)/.069))
        val=mix(val,83+9*nib+7*grain+14*nx,S((.169-y)/.047)*S((1.612-z)/.058))
        return val
    if k.startswith(('yoke','lapel')):
        if k=='yoke1':return 62+14*nib
        coat=mantle(59+14*nib)
        if k.startswith('lapel'):coat=np.maximum(coat,87+8*nib+5*grain)
        return coat
    if k=='shirt':
        sy=990-533*z
        # large interlocking folds, yoke and collar in black wash
        shirt=ink(863+np.clip(y*166,-22,28),np.clip(sy,217,372))
        shirt=np.minimum(shirt,55+11*nib)
        side=ink(890+np.clip(135*y,-16,19),np.clip(sy,442,502))
        side=np.minimum(side,62+9*nib)
        base=mix(shirt,side,S((1.08-z)/.03))
        base=levels(base,1.28,1)+7*nib-9*nz
        # radiating cloth tension, pooling above the waist
        fabric=ink(861+36*np.sin(x*8+3*z),np.clip(746-266*(z-1.05)+70*abs(x),579,821))
        fabric=np.minimum(fabric,64+10*nib)
        base=mix(base,levels(fabric,1.3)+8*nib,S((-.025-y)/.086)*.87)
        for i in range(4):
            d=z-1.15-.09*i-ax*(.32+i*.18)-.012*nib
            base+=(-15*line(d,.021,.023)+13*line(d-.038,.025,.032))*S(-y/.06)
        
        base-=15*line(ax-.118+.44*(z-1.16),.021,.018)
        back=S((-y-.03)/.034)
        # The shirt runs plain into the waist and underneath the pouring.
        base=np.clip(base,8,78)
        base-=11*line(z-.941+.025*np.sin(15*x),.015,.019)
        base+=12*line(z-.912+.032*np.sin(13*x),.021,.035)
        base=mix(base,mantle(base),S((z-1.29)/.06)*S((y+.065)/.163))
        base=mix(base,62+9*nib+7*grain,S((z-1.503)/.039)*S((y-.059)/.072)*S((.125-ax)/.049))
        base+=9*nib
        # Parameterise along the sculpted valleys (four unequal runs).
        c=16*u-10
        back=S((.034-y)/.107)
        lead= wax()+8-12*S((1.52-z)/.25)
        lead+=24*S((z-1.505)/.205)
        lead-=20*line(x-.03+.32*(z-1.6),.026,.051)*S((z-1.481)/.092)
        lead+=14*line(x-.104-.43*(z-1.67),.042,.057)
        home=h-.818+.04*np.sin(c*3+.4)+.011*nib
        # The scallops are drawn continuously down the actual geometric flutes.
        contour=home*.73
        second=home*.75-.086
        valley=np.zeros_like(x)
        for i,(off,end,rad,bend,step) in enumerate([
            (.48,.532,.375,.074,.703),(.5,.275,.456,-.048,.507),
            (.47,.099,.471,.073,.376),(.49,.389,.386,-.043,.632)]):
            q=c-i-off+bend*np.sin(10*(h-end)+.3)+.025*nib
            w=rad+.071*np.sin(17*(h-end)+.4)+.011*grain+.12*S((h-.55)/.27)
            w*=.85+.15*S((h-end)/.08)
            dx=q*.102
            r=w*.102
            dy=(h-end)*.69
            # Rounded terminal drips. Fade the upper sides into the shoulder.
            drop=r-np.hypot(dx,np.minimum(dy-r,0))
            drop+=.077*S((h-.626+.057*i)/.214)
            contour=np.maximum(contour,drop)
            dx2=(q+.18*np.cos(11*h+i*3))*.098
            r2=.029+.007*np.sin(29*h+2*i)
            d2=r2-np.hypot(dx2,np.minimum((h-step)*.62-r2,0))
            second=np.maximum(second,d2+.068*S((h-.743+.044*i)/.158))
            groove=(.58*line(dx-.051,.022,.034)+.42*line(dx+.051,.024,.03))
            valley+=groove*S((h-end)/.10)*S((.925-h)/.206)
            lead+=13*line(dx+.013,.014,.023)*S((h-end)/.045)*S((.877-h)/.16)
        lead-=34*valley
        lead-=21*S((1.28-z)/.23)
        lead+=14*S((.98-z)/.08)
        # A second wave catches the peaks above the deeper passages.
        lead=poured(lead,second,lead+6,.53*S((.857-h)/.116))
        lead+=5*np.sign(noise((x-.34*z)*49,(y+z)*25))
        # Blend to the same wax on the neck, with darker tension in the armpit.
        side=S((ax-.146)/.055)
        front=S((y+.13)/.11)
        shoulder=S((z-1.357)/.146)
        gate=np.maximum(back,shoulder*S((.092-y)/.067))
        d=mix(contour,z-1.446+.045*np.cos(30*x-18*y),side*front)
        d=np.maximum(d,(z-1.432+.074*x+.048*np.cos(29*x-16*y)+.013*nib)*.65)
        d+=.084*S((z-1.494)/.13)
        shoulderLead=123+8*nib+7*grain+9*nx-13*ny-18*nz+brush(x+.29*z-.48*y,z+.33*y)
        lead=mix(lead,shoulderLead,front*side)
        lead=mix(lead,wax()+18,S((z-1.644)/.09))
        val=poured(base,d,lead,1.07)
        val=mix(base,val,gate)
        return cascade(val)
    if k.startswith(('leg','sole')):
        if k.startswith('sole'):return 45+11*nib-30*line(y+.025,.024)
        # u starts on inseam, back at .25, outside at .5, front at .75
        t=(10*u-5)*pi/5;w=-np.cos(u*tau);fr=-np.sin(u*tau)
        sy=990-533*z
        # Reproject into each leg independently, away from the background silhouette.
        cx=np.interp(z,[.29,.39,.49,.61,.75,.87],[1169,1167,1170,1186,1194,1201])
        wd=np.interp(z,[.29,.39,.52,.7,.88],[34,49,43,49,51])
        ink1=ink(cx-w*wd,np.clip(sy,522,848))
        ink2=ink(868+fr*66,np.clip(sy,538,840))
        ink3=ink(825+np.clip(w*23,-35,30),np.clip(sy,538,828))
        base=mix(ink1,ink2,.9*S((abs(w)-.63)/.33))
        base=mix(base,ink3,S((fr-.32)/.51)*.8)
        base=levels(np.minimum(base,64+13*nib),1.32,2)+7*nib-11*nz+6*w
        base=mix(base,27+14*nib+8*grain+7*nx,S((z-.756+.012*nib)/.044))
        base-=17*S((z-.71)/.14)*S((-w+.2)/.54)
        base-=13*line(z-.538+.042*w+.012*nib,.028,.026)
        base+=12*line(z-.488-.044*w,.028,.034)
        # Loose overlapping linen, stained down to the pooled lead.
        turn=(z+.029*np.sin(u*tau+.64)+.009*nib)*17.9
        turn+=.28*np.sin(10*z+u*tau)+.07*np.cos(33*u+31*z)
        bands=turn%1
        wrap=69+12*nib+9*grain+11*w-13*nz+brush(x+y,z)*.69
        wrap+=19*np.sin(19*u+23*z)*np.sin(tau*u)
        wrap-=29*line(bands-.09,.12,.13)+18*line(bands-.90,.10,.19)
        wrap+=27*line(bands-.28,.087,.16)+9*line(bands-.73,.097,.23)
        cross=z-.193-.069*fr+.007*nib
        wrap-=21*line(cross+.031,.009,.014)
        wrap=mix(wrap,85+14*nib+12*grain+18*w+26*line(cross-.016,.007,.008),line(cross,.023,.009)*S((z-.131)/.044))
        wrap-=31*line(z-.288+.023*w,.015,.031)
        base=mix(base,wrap,S((.304-z+.006*nib)/.023))
        q=1 if k=='legR' else -1
        height=.12+.022*fr+.016*np.sin(4*pi*u+q*1.21)+.008*nib
        height+=.046*line(w+.49,.24,.29)*S((fr-.2)/.42)+.035*line(fr+.59,.21,.29)
        lead=wax()-6+17*np.sin(17*u+16*z)+17*fr
        lead+=18*line(z-.059+.014*np.sin(18*u),.013,.017)
        lead-=23*line(z-.038+.015*np.sin(29*u),.010,.012)
        lead+=27*line(h-.946,.004,.007)
        lead+=24*line(h-.961+.004*nib,.005,.007)
        base=poured(np.maximum(base,(45+8*nib)*S((.173-z)/.03)),height-z,lead,.78)
        wood=61+17*noise((a+.13*z)*12,z*165)+11*nib+9*grain
        base=mix(base,wood-27*line(z,.009),S((h-.964)/.016))
        # Dry felt. Keep light in a broad grey plane on the bunched cloth only.
        a=S((z-.308)/.025)*S((.815-z)/.044)
        base+=a*(11*w+4)*S((w+.39)/.7)
        base=np.minimum(base,79+9*nib+168*S((.304-z)/.037))
        # Grey wash runs out to the very top of the folded outer ridges.
        edge=(u-.552)*.65
        lip=line(h-.305,.013,.018)+line(h-.569,.013,.022)
        base+=23*line(edge,.049,.049)*lip
        base+=16*line(edge+.005,.025,.045)*a*S(.37+.56*np.sin(39*z+1.62))
        return base
    if k.startswith(('arm','fist','thumb','palm')):
        hand='R' if 'R' in k else 'L'
        D=direct('arm'+hand);B=np.cross(D,Y)*sides[hand];dist=(p-origin('arm'+hand))@D
        w=(p-origin('arm'+hand))@B
        l=p[:,1]
        c=-np.cos(u*tau);fr=np.sin(u*tau)
        sleeve=ink(900+37*c+18*fr,np.clip(153+dist*479,158,251))
        sleeve=levels(sleeve,1.31)+12*nib+9*nib+8*c-10*nz
        sleeve-=17*line(dist-.112-.046*c,.019,.026)*S((.16-fr)/.46)
        # diagonal rolled cuff, dark underside
        sy=np.interp(h,[.182,.28,.34,.388,.413],[239,265,289,310,324])
        roll=ink(897+35*c+8*fr,sy-23*c+12*fr)
        sleeve=mix(sleeve,levels(roll,1.2)+9*nib,S((h-.224+.009*nib)/.018))
        sleeve+=27*line(h-.275-.042*fr+.012*nib,.01,.015)
        sleeve-=32*line(h-.363+.022*fr,.016,.018)
        sleeve-=44*line(h-.411,.015,.018)
        # Direct brush reference along the length of each forearm. Wrap the valleys
        # around the arm in the same direction as the three swollen ridges.
        sleeve=np.clip(sleeve,9,78+7*nib)
        sleeve=mix(sleeve,mantle(sleeve),S((.21-h)/.075)*S((z-1.31)/.047))
        # Cast brushwork follows the length, bend and taper of the forearm.
        if hand=='R':
            # Layered pours turn around the arm. Leave a few shreds under
            # the root of the deltoid. No rolled cuff on the heavy arm.
            skin=122+brush(.45*w+.82*l-.21*dist,dist+.21*l)+9*nib+5*grain
            skin+=16*c-11*nz-12*fr-31*S((-c-.51)/.42)
            skin-=16*S((h-.474)/.29)
            skin-=18*line(h-.501+.034*c,.025,.053)
            skin+=15*line(c-.18*np.cos(19*h),.19,.39)
            # Turn the painting around the flanks of the casting. Project the
            # gouache along the curving axis of the arm rather than up the UV.
            H=np.interp(h,[0,.10,.22,.33,.44,.60,.71,.811],[168,205,260,313,356,422,481,533])
            ctr=np.interp(H,[167,213,255,312,379,450,507,542],[338,305,277,267,247,234,229,232])
            span=np.interp(H,[167,213,254,308,377,456,514],[34,43,46,55,56,47,42])
            curve=np.sin(tau*u-1.72+h*1.71)
            pigment=stamp(pourStudy,ctr+span*curve,H-14*curve)
            armwash=levels(pigment,1.17,-5)+11*nib+4*grain+14*c-12*nz
            skin=mix(skin,armwash,S((c+.82)/.66)*.74)
            rings=[(.195,.055,1.5,.043),(.342,.043,2.7,.028),(.597,.079,1.2,.04),(.733,.056,-.7,.029)]
            for j,(r,amp,phi,span) in enumerate(rings):
                # A biased tongue runs over the return in each layer.
                ang=tau*u+phi
                wave=r+amp*np.sin(ang)+span*np.cos(2*ang+.9)+.008*np.sin(5*ang+.6)
                if j==2:wave-=.039
                drip=(.047 if j<2 else .07)*S((np.cos(ang-2.39)-.72)/.26)
                dd=(wave+drip-h)*.796+.002*nib
                gate=S((.95+np.sin(ang-.43))/.54)
                gate*=S((h-.036)/.069)*S((.809-h)/.069)
                dab=39*line(dd-.012,.014,.018)+33*line(dd-.003,.004,.005)
                dab-=48*line(dd+.009,.011,.012)+19*line(dd+.023,.024,.032)
                dab+=13*line(dd-.031,.034,.043)
                skin+=dab*gate*(.59 if j in (0,1) else .76)
            rag=.125+.043*np.sin(2*tau*u+1.4)+.032*np.cos(5*tau*u+.81)+.019*nib
            scraps=S((rag-h)/.021)*S((.13-c)/.38)*S((h-.05)/.035)
            skin=mix(skin,47+17*nib+18*np.sin(54*u)**2+7*grain,scraps)
            skin=mix(skin,83+19*nib+16*c-12*nz,S((h-.723)/.097)*.57)
            # A broken wave just beneath the shoulder, trailing down the front.
            d=.176-h+.063*np.sin(2*tau*u+.6)+.062*np.cos(tau*u-.7)+.043*np.sin(3*tau*u+1.4)
            skin=poured(skin,.75*d,wax()+4,.72)
            skin=np.maximum(42+11*nib,skin)
            # Dry cloth caught in a trailing tongue along the triceps.
            fold=.158+.061*np.cos(67*u+.5)-h+.017*nib
            gate=S((.076-abs(u-.749+.088*h))/.021)*S((h-.032)/.06)*S(fold/.02)
            rag=30+13*nib+7*grain+24*line(u-.75+.35*(h-.117),.015,.015)
            rag+=16*line(u-.695+.14*(h-.117),.011,.024)
            skin=mix(skin,rag,gate*.93)
            coat=52+9*nib+3*grain
            before=mix(coat,wax()+7,S((z-1.295+.046*np.cos(32*x-26*y))/.143))
            skin=mix(before,skin,S((h-.006)/.077))
            sleeve=skin
        else:
            yy=np.interp(dist,[.26,.325,.42,.52,.61],[430,479,562,690,786])
            mid=np.interp(yy,[418,484,566,685,778],[661,666,668,678,680])
            width=np.interp(yy,[418,484,566,685,778],[35,44,48,39,35])
            front=stamp(cast,mid+width*c,yy-11*c)
            inside=np.interp(yy,[430,478,562,665,778],[900,903,892,870,870])
            outside=np.interp(yy,[430,478,562,665,778],[840,813,802,811,815])
            back=stamp(cast,mix(inside,outside,.5+.5*c),yy+5-9*c)
            skin=mix(back,front,S((fr+.51)/1.02))
            skin=levels(skin,1.14,-17)+5*nib
            skin+=15*line(dist-.392-.081*c,.028,.047)
            skin-=21*line(dist-.452-.078*c,.017,.031)
        if hand=="L":skin+=5*grain-13*nz+8*c
        if hand=="L":skin-=54*S((.495-h)/.08)
        skin=mix(skin,60+13*nib+5*grain+9*c-9*nz,S((dist-.548-.013*np.sin(tau*u*3))/.067))
        base=mix(sleeve,skin,S((h-.409+.003*nib)/.01))
        # One smooth lead grip; no painted separations between fingers.
        t=dist-.711
        collar=np.hypot(t,w)-.028
        grainwash=stamp(cast,124+w*920+l*302,810+(t+.044)*340+l*92)
        palm=126+10*nib+6*grain+12*nx-14*nz+4*ny+.73*(grainwash-152)
        palm+=26*line(w-.023+.2*l-.004*nib,.028,.042)
        palm+=10*noise((w-l*.17)*74,(t+l)*29)
        palm+=15*line(t-.035+.5*w-.007*nib,.012,.017)
        palm-=11*line(t+.023+.52*w-.007*nib,.012,.017)
        palm-=12*S((-l-.004)/.041)
        palm+=13*S((t-.027+.53*l+.008*nib)/.022)
        palm-=51*S((-.007-t-.18*l)/.107)
        palm+=17*S((t+.028)/.06)
        palm-=32*S((abs(l)-.022)/.043)
        palm-=66*S((.026-collar)/.022)
        palm+=23*line(collar-.024+.004*nib,.006,.011)
        if k.startswith('palm'):return 28+8*nib
        if k.startswith('thumb'):palm-=22*h
        base=mix(base,palm,S((dist-.595)/.066))
        if not k.startswith('arm'):return palm
        # broken high edge on the outside of the forearm
        gate=S((h-.51)/.055)*S((.762-h)/.061)*S(.49+np.sin(42*h)+.3*nib)
        return crest(base,(u-.403)*.54,gate,.009,174)
    if k.startswith('hide'):
        return 77+15*nib+10*grain+16*np.sin(4*pi*u)+28*line(u%.25-.21,.013,.02)
    if k.startswith('stop'):return 33+7*grain
    if k.startswith('lead'):
        # cast satin face. Stroke damage works from both edges into the sheet.
        px=432-x*490;py=990-z*534
        px=np.clip(px,434-78-np.maximum(0,py-236)*.095,432+77+np.maximum(0,py-236)*.095)
        raw=ink(px,np.clip(py,241,797))
        raw=np.where(abs(py-407)<26,ink(px,np.clip(py-63,257,390)),raw)
        base=levels(raw,1.22,8)+9*nib+5*grain
        base-=24*S((z-1.18)/.24)
        base+=18*S((.67-z)/.26)
        edge=np.interp(z,[.354,.387,.641,1.005,1.054,1.064,1.114,1.211,1.399,1.416],[.222,.254,.243,.223,.213,.214,.216,.179,.154,.148])-ax
        # peppered dents and lip of frozen lead
        rng=np.random.default_rng(453)
        for i in range(82):
            a,b,r=rng.uniform([-.229,.387,.003],[.226,1.373,.0125])
            d=np.sqrt(((x-a+.55*(z-b))/.88)**2+((z-b)*1.1)**2)+nib*.003
            base-=S((r-d)/.003)*(42-22*grain)
            base+=line(d-r,.002,.003)*S((z-b)/.004)*57
        base+=29*line(edge-.014+.005*nib,.004,.005)
        base-=45*line(edge,.007,.005)
        base+=62*line(edge,.003,.003)
        if k=='lead0':
            # Hide the old straps in the inherited dent wash, then grow the lip upward.
            neutral=stamp(cast,404-x*871,np.clip(233+984*(1.40-z),213,452))
            base=mix(base,levels(neutral,1.16,-8)+10*nib,S((z-1.307)/.025))
            base=mix(base,mantle(65+12*nib),S((z-1.377-.006*nib)/.032))
            base=mix(base,85+14*nib+10*grain,S((1.118-z)/.003))
            base-=51*line(z-1.117,.005)
            base+=51*line(z-1.109,.003)

        else:
            base-=61*S((z-1.026)/.029)
            base+=49*line(z-.36+.003*nib,.005)
        return base
    if k=='hinge':return 50+9*nib+8*grain-14*h
    if k.startswith('lining'):return 61+22*nib+11*grain-11*(z-.5)
    if k.startswith('edge'):
        edge=89+25*nib+11*grain+134*S((.25-h)/.18)-42*f[:,2]
        if k.startswith('edge0'):
            edge=mix(edge,mantle(98+15*nib),S((z-1.32)/.09))
        return edge
    # Long tapered ash handle, polished square head, two mushroomed striking faces.
    D=direct('handR');a=p-origin('gripR');t=a@D;r=a@Y;o=a@np.cross(D,Y)
    if k=='billet' or k.startswith('peen'):
        if k.startswith('peen'):
            polish=242+13*nib+7*grain
            lip=maxarr(abs(u-.5),abs(h-.5))+.022*nib
            polish-=63*S((lip-.44)/.045)
            polish+=24*line(lip-.426,.014,.019)
            polish-=15*line(u+.76*h-.42,.059,.083)
            return polish
        val=ink(120+np.clip(303*t,-82,82),165+np.clip(268*(1.11-r)*(abs(o)>.115)+265*o*(abs(o)<=.115),-37,41))
        val=levels(val,1.31,1)+16*nib+8*grain
        val+=21*(f@D)+15*(f@np.cross(D,Y))
        val+=61*line(abs(t)-.273+.006*nib,.006,.007)
        val=mix(val,189+32*nib+18*grain,S((abs(t)-.276)/.003))
        val+=43*line(abs(t)-.297,.004)
        socket=np.hypot(o,t)+.0045*nib
        val=mix(val,35+13*nib,S((r-1.24)/.015)*line(socket,.066))
        val=mix(val,112+16*nib,S((r-1.24)/.015)*line(socket,.046))
        val+=53*line(socket-.057,.004)*S((r-1.24)/.015)
        val=mix(val,48+25*nib+15*grain+73*line(t+o*.36,.007),line(socket,.034)*S((r-1.24)/.015))
        val+=37*line(abs(t)-.246-.32*o+.013*nib,.009,.014)
        val-=24*line(t-.073+.28*o+.022*nib,.026,.022)
        val+=19*grain
        return val
    if k=='haft':
        col=ink(120+10*np.sin(tau*u),np.clip(887-642*r,231,968))
        col=levels(col,1.29,6)+17*nib+8*np.sin(61*u)
        col+=32*line(u-.46,.035,.06)+28*line(u-.941,.024,.052)
        wrap=(r-.02*u+.003*nib)*32
        col=mix(col,62+18*nib-37*line(wrap%1-.15,.13,.15)+26*line(wrap%1-.38,.08,.14)+9*np.cos(u*tau),S((.335-r)/.007))
        col=mix(col,86+26*nib+18*grain+72*np.sin(tau*u),S((r-.867)/.01))
        col+=111*(line(r-.893,.006)+line(r-.918,.005)+line(r+.107,.005))
        return col
    return 98+22*nib
maxarr=np.maximum
if __name__=='__main__':
    from PIL import Image
    ms=body(),hammer()
    Image.fromarray(bake(ms)).save('tmp/atlas.jpg',quality=98)
