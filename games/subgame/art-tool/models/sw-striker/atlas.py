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
    global picture,study,cast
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
            if k in ('shirt','armL','armR','throat','face','crown'):
                X,Y,Z=g.T
                d=top(X)-Z
                other=np.stack([fn(a*X+b*Y)-Z for fn,(a,b) in zip(guides,angles)])
                worst=np.max(other,axis=0)
                brush=noise(83*X,41*Y)+.44*noise(370*X,107*Y)
                if k in ('face','crown'):
                    amount=S((.0038+.0012*brush-d)/.0028)*S((Z-1.715)/.017)
                    amount*=S(.61+.63*np.cos(95*X+.8)+.38*brush)
                    amount*=S((.004-worst)/.003)
                    tone=mix(tone,134+9*brush,amount)
                else:
                    amount=S((.0053+.0017*brush-d)/.004)*S((abs(X)-.091)/.024)
                    amount*=S((Z-1.406)/.039)*S(.53+.59*np.sin(45*X+.6)+.39*brush)
                    # On a shoulder the forward-sunk head eclipses the inside of
                    # the ridge, so shade the brush back there.
                    amount*=.24+.76*S((.011-np.min(other,axis=0))/.009)
                    amount*=S((.118-worst)/.057)
                    tone=mix(tone,np.maximum(tone,191+9*brush),amount)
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
    if k in ['face','chin','crown','throat']:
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
        # Matte shorn crown meets the lead in a rough edge at the temples and nape.
        hairline=1.759-.069*S((.175-y)/.11)-.034*S((.086-y)/.046)+.009*nib+.006*grain-.029*line(y-.095,.026,.047)*S((ax-.055)/.02)
        scalp=38+17*nib+8*grain+7*nx-4*ny+8*nz
        scalp+=11*noise((x+.24*z+.56*y)*68,(z-.31*x)*21)
        val-=13*line(z-hairline+.011,.015,.032)
        val=mix(val,scalp,S((z-hairline+.004*nib)/.013))
        if k=='crown':val=scalp
        if k=='throat' or k=='chin':
            base=47+14*nib+8*nx-12*ny
            val=mix(base,nape+5*nib-27,S((.077-y)/.073))
            if k=='throat':val=mix(val,mantle(base),S((1.561-z)/.032))
            val-=14*S((y-.075)/.041)
            if k=='throat':
                val=mix(mantle(61+11*nib),val,S(h/.71))
            return val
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
        # hide reference straps in plate texture, repaint straps as a continuous pair over shoulders
        spine=ink(1280+np.clip(369*x,-100,100),np.clip(sy,183,515))
        base=mix(base,levels(spine,1.29,0),back*.58*S((1.1-z)/.07)*S((z-.89)/.04))
        for t in [-1,1]:
            path=.077+.21*(z-1.32)
            fold=abs(t*x-path+.012*nib)
            base-=line(fold,.01,.009)*11
        base=mix(base,14+8*nib,line(z-.967+.017*np.sin(14*x),.012,.019)*S((.02-y)/.07))
        for s in [-1,1]:
            d=x-s*mix(np.minimum(.133,(z-1.296)*.57),.121+.04*(z-1.43),S((y+.13)/.091))
            w=.027+.002*nib
            gate=S((z-1.058)/.012)*S((-.033-y)/.035)
            base=mix(base,19+6*nib,gate*line(d+.003,w+.009,.009))
            strap=92+17*nib+9*grain+10*nx-12*ny-13*line(d,w,.006)*S((abs(d)-.016)/.006)
            strap+=19*line(d-.023,.002,.004)
            strap+=9*line(d+.021,.0018,.003)*S(2*np.sin(470*(z+.6*y)))
            base=mix(base,strap+12*nib,gate*line(d,w))
        # waist binding and the two ends of the knot on back
        for s in (-1,1):
            d=x-.026-s*(1.085-z)*.38
            end=.88+s*.046
            gate=back*S((1.082-z)/.01)*S((z-end+.2*d)/.003)
            base=mix(base,10,gate*line(d,.046,.01))
            base=mix(base,84+14*nib+11*grain-24*line(d+.023,.009,.016),gate*line(d,.034))
        b=z-1.071+.069*x+.003*nib
        base=mix(base,11,line(b,.052,.012))
        base=mix(base,79+17*nib+10*grain-12*nz+32*line(b-.03,.003),line(b,.037))
        base=mix(base,ink(1295+(x-.026)*530,407+(1.072-z)*534),back*circle(x-.026,z-1.072,.045))
        base=np.clip(base,8,116)
        base=mix(base,mantle(base),S((z-1.29)/.06))
        # A little of the pale casting disappears down the two straps.
        line_end=1.418+.039*np.sin(43*x+4.35)+.011*nib
        groove=ax-.105-.28*(z-1.471)+.009*nib
        g=back*line(groove,.019,.019)*S((z-line_end)/.012)*S((1.472-z)/.035)
        return mix(base,113+14*nib+21*line(groove,.006,.014),g)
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
        # gathered gaiters, upper, welt, and unfinished wood
        gait=ink(311-w*26,np.clip(sy,856,903))
        base=mix(base,levels(gait,1.23)+7*nib, S((.303-z-.008*w)/.008))
        boot=ink(847+fr*(34+35*S((.124-z)/.04)),np.clip(990-531*z,904,964))
        boot=np.minimum(boot,67+8*nib)
        base=mix(base,levels(boot,1.24)+9*nib+6*fr,S((.18-z-.007*fr)/.008))
        base-=14*line(z-.173,.007,.008)
        base+=23*line(z-.092-.02*(1-fr),.006,.009)*S((fr-.16)/.56)
        base=mix(base,9+3*nib,line(z-.049,.008))
        sole=99+27*noise((a+.13*z)*12,z*165)+10*nib+10*grain+9*np.sin(z*540+3*np.sin(37*a)+nib)
        base=mix(base,sole+51*line(z-.036,.004)-42*line(z,.009),S((.041-z)/.003))
        # Dry felt. Keep light in a broad grey plane on the bunched cloth only.
        a=S((z-.308)/.025)*S((.815-z)/.044)
        base+=a*(11*w+4)*S((w+.39)/.7)
        base=np.minimum(base,79+9*nib+56*S((.047-z)/.01))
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
            # Turn the longitudinal root round the outer elbow. The strong
            # silvery stream sits just below the high plane of the radius.
            yy=np.interp(dist,[.26,.325,.42,.52,.61],[354,404,498,621,752])
            mid=np.interp(yy,[342,406,534,610,711,785],[127,132,114,106,105,111])
            width=np.interp(yy,[342,406,534,610,711,785],[57,76,92,86,54,48])
            ring=np.sin((u-.498)*tau+.18*np.sin(dist*25))
            front=stamp(cast,mid-width*ring,yy+4*ring)
            back=stamp(cast,1533-mid+width*ring*.90,yy+22)
            skin=mix(back,front,S((c+.41)/.92))
            skin=levels(skin,1.19,-21)+6*nib
            skin-=26*line(dist-.338-.016*c,.017,.035)
            skin+=7*noise(34*dist,(c+.22*dist)*6)
            r=(u-.508)*.62-.027*np.sin(dist*28+.23)+.003*nib
            g=S((h-.437)/.089)*S((.798-h)/.072)
            skin+=g*(36*line(r,.006,.008)-29*line(r-.016,.011,.015))
            skin+=g*(29*line(r-.142+.022*np.sin(dist*31),.013,.014))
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
        skin+=5*grain-13*nz+8*c
        skin-=54*S((.495-h)/.08)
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
