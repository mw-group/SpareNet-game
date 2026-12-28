from build import *
def sat(x):return np.clip(x,0,1)
def mix(x,y,f):
    f=sat(f)[:,None];return (1-f)*x+f*y
def fill(data,portrait,res=1):
    P,T,N,n=data
    import ambient
    occ,mids=ambient.bake(data)
    D=1024*res
    buf=np.zeros((D,D,3),np.float32)
    valid=np.zeros((D,D),bool)
    for p in patches:
        name=p['name'];sharp=p['sharp']
        values=[];coords=[]
        for k in p['f']:
            tri,uv,st,_=F[k]
            a,b,c=uv*res
            det=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
            if abs(det)<1e-6:continue
            (x0,y0)=np.floor(uv.min(0)*res).astype(int)
            (x1,y1)=np.ceil(uv.max(0)*res).astype(int)
            Y,X=np.mgrid[y0:y1,x0:x1]
            x=X+.5-a[0];y=Y+.5-a[1]
            B=(x*(c[1]-a[1])-y*(c[0]-a[0]))/det
            C=(y*(b[0]-a[0])-x*(b[1]-a[1]))/det
            A0=1-B-C
            inside=(B>=-1e-7)&(C>=-1e-7)&(A0>=-1e-7)
            bar=np.stack((A0[inside],B[inside],C[inside]),1)
            normmix=N[T[k]]*(1-sharp)+sharp*n[k]
            pos=bar@np.column_stack([P[T[k]],normmix,st])
            # quadratic contact occlusion across each triangle
            occv=occ[T[k]]
            ao=bar@occv + (4*bar*np.roll(bar,-1,axis=1))@(mids[k,:3]-(occv+np.roll(occv,-1))*.5)
            ao+=27*bar.prod(1)*(mids[k,3]-(4*mids[k,:3].sum()-occv.sum())/9)
            pos=np.column_stack((pos,ao))
            coords.append((Y[inside],X[inside]));values.append(pos)
        Y,X=np.column_stack(coords)
        d=np.vstack(values).astype(np.float32)
        x,y,w,h,rot=p['box']
        uv=np.column_stack([((X+.5)/res-x)/w,((Y+.5)/res-y)/h])
        if rot:uv=uv[:,::-1]
        normal=d[:,3:6]
        normal/=np.linalg.norm(normal,axis=1,keepdims=True).clip(1.e-6)
        col=color(name,d[:,:3],normal,d[:,6:8],uv,portrait,sat(d[:,8]))
        valid[Y,X]=True;buf[Y,X]=col
    print('UV fill',valid.mean())
    for _ in range(6*res):
        keep=valid.copy()
        for dy,dx in [(0,-1),(0,1),(-1,0),(1,0),(-1,-1),(1,1),(-1,1),(1,-1)]:
            ii,jj=np.nonzero(~keep & np.roll(valid,(dy,dx),(0,1)))
            buf[ii,jj]=buf[(ii-dy)%D,(jj-dx)%D];keep[ii,jj]=True
        valid=keep
    return buf.reshape(1024,res,1024,res,3).mean((1,3)).clip(0,255)
def sq(x):return x*x
def glow(z):return np.exp(-z*z)
def smooth(a,b,t):
    q=sat((t-a)/(b-a))
    return sq(q)*(3-2*q)
def line(d,w,soft=.5):return smooth(w+soft,w-soft,np.abs(d))
def band(d,a,b,w=.02):return smooth(a-w,a+w,d)*smooth(b+w,b-w,d)
def dist(s,i,n):return abs((s-i+n/2)%n-n/2)
def tri(x,y,a,b,c):
    def side(p,q):
        dx=q[0]-p[0];dy=q[1]-p[1]
        return ((y-p[1])*dx-(x-p[0])*dy)/np.hypot(dx,dy)
    d,e,f=side(a,b),side(b,c),side(c,a)
    return np.maximum(np.minimum(d,np.minimum(e,f)),np.minimum(-d,np.minimum(-e,-f)))
def box(x,y,w,h,r):
    a,b=abs(x)-w+r,abs(y)-h+r
    return r-(np.sqrt(np.maximum(0,a)**2+np.maximum(0,b)**2)+np.minimum(0,np.maximum(a,b)))
def color(name,xyz,normal,st,uv,portrait,ao):
    X,y,z=xyz.T;x=abs(X)
    s,t=st.T;u,v=uv.T
    nx,ny,nz=normal.T
    ax=abs(nx)
    sun=.75*nz-.37*ny-.28*nx
    key=sat(.52+.49*sun)
    high=sat(.12+.87*nz-.18*ny)
    sky=sat(.58*nz+.28*ax+.14-.21*ny)
    bounce=glow((nz+.64)/.23)*.58*ax+.4*sat(-nz)
    spec=glow((sun-.88)/.12)
    h=sat(.51+.58*(.89*nz+.17*ax-.22*ny-.12*nx))
    # Layered cel ramps and broad sky reflections
    def ramp(lo,med,hi,q=h):
        return mix(mix(lo,med,q*1.62),hi,smooth(.44,1,q))
    ink=[24,18,43];lilac=[118,127,179];peach=[255,175,107];ivory=[255,244,207];white=[255,255,242];deep=[107,19,37]
    red=ramp([126,17,50],[241,54,37],[255,107,65])
    red+=bounce[:,None]*[32,11,25]+(spec*high)[:,None]*[12,29,21]
    red+=glow((nz-.69)/.064)[:,None]*[6,19,15]
    cream=ramp([163,94,78],[248,198,146],[255,249,215])
    navy=ramp([16,15,35],[39,39,75],[75,78,130])
    navy+=(spec*high)[:,None]*[9,9,20]+bounce[:,None]*[8,9,20]
    coal=ramp([14,12,26],[33,29,44],[67,66,85])
    steel=ramp([50,41,66],[149,146,169],[238,242,251])
    gold=ramp([143,58,15],[238,143,13],[255,230,89])
    col=navy.copy()
    def put(c,alpha):
        nonlocal col
        col=mix(col,c,alpha)
    def gleam(f,c=(38,39,38)):
        nonlocal col
        col+=f[:,None]*c
    def seam(d,w=.04,feather=.022,amount=.72):
        put(ink,line(d,w*1.25,feather)*amount)
        put([192,182,228],line(d-w*1.38,w*.32,feather)*amount*.65)
    def bevel(d,width=4,clr=red):
        put(deep,smooth(-width*1.5,-width*.2,d))
        put(clr,smooth(-width*.1,width*.2,d))
        put(peach,glow((d-width*.68)/(width*.56))*.84)
        put(white,glow((d-width*.81)/(width*.24))*.53)
        gleam(glow((d-3*width)/(width*2.25))*sky,[8,16,11])
    def plane(x,y,size=1):
        # folded dart, upper and lower wings project to the same point
        x=x/size;y=y/size
        a=tri(x,y,(-102,53),(-55,13),(108,65))
        b=tri(x,y,(-55,10),(-85,-19),(104,63))
        c=tri(x,y,(-48,3),(-34,-72),(108,65))
        q=np.maximum(np.maximum(a,b),c)
        put(deep,.51*glow((q+3)/6))
        put([126,33,36],smooth(-2,0,q))
        put([221,137,77],smooth(-1,1,b))
        put([255,230,154],smooth(0,1.6,b))
        put([255,217,151],smooth(-.5,1.3,np.maximum(a,c)))
        put(cream*.28+[185,178,156],smooth(1.3,4,np.maximum(a,c)))
        put(white,glow((np.maximum(a,c)-1.8)/1.3))
        for k in [0,1]:
            put(cream, smooth(-1,1,tri(x,y,(-112+20*k,-32-13*k),(-54,-27-9*k),(-55,-19-9*k))))
    def bolt(x,y,r):
        d=np.hypot(x,y)/r
        put(ink,smooth(1.24,1.03,d));put(steel,smooth(.99,.81,d))
        put([83,75,94],smooth(.69,.58,d));put(ink,smooth(.4,.29,d))
        put([255,251,232],glow((d-.86)/.1)*sat(y/r*2))
    if name=='face':
        h0,w0=portrait.shape[:2]
        pix=portrait[((1110-v*820)*h0/1254).astype(int),((627+(u-.5)*1000)*w0/1254).astype(int)]
        edge=sat((abs(u-.5)-.32)/.18)
        return pix*[1.04,.99,.97]*(1-.36*edge-.095*glow((v-.92)/.17))[:,None]
    if name in ('lid','crown'):
        col=red.copy()
        # enamel crown, two inlaid pinstripes and cut vents
        r=dist(s,0,20)
        if name=='lid':
            put(coal,smooth(1.22,1.1,t))
            put(ink,line(t-1.31,.073,.034))
            put(peach,line(t-1.44,.05,.038)*.9)
            d=t-1.75-.27*glow((r-5.9)/1.5)
            put(cream,band(d,-.04,.39,.033)*smooth(2.6,4.5,r))
            put(white,line(d-.34,.032,.028)*smooth(2.6,4.5,r))
            put(deep,line(d-.47,.035,.028)*smooth(2.6,4.5,r))
            # surround the opening in a swept ivory gasket
            d=np.minimum(np.minimum(abs(t-3),abs(t-4)),abs(r-4))
            front=smooth(4.6,3.4,r)
            put(cream,smooth(2.14,2.98,t)*smooth(3.98,3.7,t)*front)
            put([255,231,182],band(t,2.8-.32*front,3.1,.025)*front)
            put(cream,smooth(.42,.09,np.abs(t-4))*front)
            put(ink,line(t-4,.056,.015)*front)
            put(peach,line(t-4.28,.05,.032)*front)
            # visor pivots
            pivot=np.hypot(y+196,z-1580)
            put(cream,smooth(39,34,pivot));put(deep,smooth(29,25,pivot))
            bolt(y+196,z-1580,22)
            # pair of lower cheek intakes
            x1=r-.78
            vent=tri(r*49,t*39,(15,69),(77,87),(37,86))
            put([255,148,78],smooth(-4,-1,vent));put(deep,smooth(-1,.5,vent))
            d=box(x,z-1458,35,8,5)
            put(deep,smooth(-2,1,d)*front)
            # arcs over helmet top and rear
            ribbon=t-5.4-.62*np.cos((r-4.7)*.72)
            put(deep,glow(ribbon/.11)*smooth(1.5,4,r)*.58)
            put(peach,glow((ribbon-.18)/.07)*smooth(1.5,4,r)*.91)
            for dr,alpha in ((0,.24),(.23,.85)):
                q=abs(r-1.52+.08*(t-5))-dr
                put(white,glow(q/(.25 if not dr else .034))*band(t,4.4,6.9,.18)*alpha)
            put(peach,line(r-(1.46+.19*(t-4)),.031,.024)*band(t,4.4,7,.14))
            put(peach,line(r-(1.38+.19*(t-4)),.038,.019)*band(t,4.4,7,.14))
            # aft vents
            q=tri((10-r)*47,t*40,(64,141),(137,154),(112,138))
            put(peach,smooth(-4,-2,q));put(ink,smooth(-1,.8,q))
            put([64,62,89],smooth(2.5,5,q))
            put(cream,line(t-2.75-.035*(10-r),.051,.024)*smooth(6.1,8.8,r))
            d=box(x,z-1665,36,5,4)
            put(deep,smooth(-2,1,d)*smooth(-320,-354,y))
        gleam(glow((nz-.64)/.078)*(.46+.54*ax),[11,33,18])
        put(white,glow((nz-.75)/.034)*sat((-ny-.1)*1.8)*.92)
        put([255,240,187],glow((ny-.3)/.07)*smooth(.29,.7,nz)*.65)
    if name in ('crest','crestcap'):
        col=navy*1.03
        if name=='crest':
            put([168,170,215],line(abs(s-1.5)-.43,.047,.026)*.95)
            put(ink,line(abs(s-1.5)-1.31,.13,.062))
            gleam(glow((s-1.55)/.3)*glow((t-3.4)/1.9))
    if name=='liner':
        col=coal*.68
        put([131,82,64],glow((v-.05)/.08))

    if name=='visor':
        col=cream
        put(white,smooth(.46,.17,v));put(coal,smooth(.59,.84,v))
    if name=='pack':
        col=red.copy()
        a=(u-.5)*196;b=(.5-v)*260
        d=box(a,b,86,104,19)
        put(deep,glow(d/3)*.72)
        put(peach,glow((d-4)/2.6))
        gleam(glow((b-81)/23),[18,27,18])
        plane(-a,b-10,.71)
        put(cream,line(b+78-.19*a,2.5,1.3)*smooth(61,41,abs(a)))
        put([255,154,84],glow((b+90)/4)*.65)
    if name=='packrim':
        col=coal.copy()
        put(ink,band(t,.77,1.82))
        put(lilac,glow((t-1.84)/.077))
        bevel((t-2)*25,3.3)
        gleam(glow((t-3.82)/.133),[14,68,43])
        put(white,glow((t-3.84)/.072)*sat(nz+.55))
        put([38,34,49],band(t,1,2.38)*band(dist(s,7,12),1.3,1.83))
    if name=='body':
        t=np.where(t>=3,t-1,np.where(t<=1,t,.5*(t+1)))
        # fitted leathers with raised side panels and cinched waist
        a=dist(s,0,12);b=6-a
        seam(a-1.06-.17*np.cos(1.25*t),.032,.016)
        put(coal,band(a,1.5,2.6)*band(t,3.2,8.77))
        put(lilac,line(a-1.61,.022,.013)*band(t,3.5,8.74)*.65)
        d=t-3.15-.15*np.cos(a*2.1)
        put(coal,band(d,-.36,.16))
        seam(d-.15,.042);seam(d+.4,.04)
        put(cream,line(d-.075,.027,.014)*band(a,1,3.6))
        # shaped hip yoke
        hip=t-1.3+.19*np.cos((6-a)*2.5)
        seam(hip,.052,.018,.67)
        put([188,161,152],line(hip-.11,.021,.014)*band(a,3.2,5.8)*.55)
        seam(a-5.88,.032,.016,.6)
        put(cream,line(d-.057,.03,.015)*band(a,4.24,5.73))
        # slanted compression folds
        for i,k in enumerate([1.76,3.67,4.23,4.75,5.66]):
            e=(t-k+(.11 if i%2 else -.26)*np.sin(a*2.3+.7*i))
            m=glow((a-(4.8 if i%2 else 1.39))/1.28)
            put(ink,glow(e/.12)*m*.85)
            gleam(glow((e-.16)/.13)*m,[29,28,39])
        q=t-6.37+.64*np.cos(a*1.64)
        put(cream,band(q,.04,.43,.034)*band(a,.14,1.62))
        put(red,band(q,.51,.68)*band(a,.14,1.62))
        seam(a-.03,.035,.015)
        put([166,160,174],line(a,.018,.009)*smooth(2.7,3.2,t))
        # pack harness wrapping shoulders
        strap=a-1.46+.18*np.sin(t*1.71)
        put(ink,band(strap,-.32,.31)*band(t,5.8,10))
        put(coal,band(strap,-.25,.25)*band(t,5.8,10))
        put([156,125,109],line(abs(strap)-.22,.016,.012)*band(t,5.86,10))
        put(coal,band(t,9.72,12.5))
        for i in (9.84,10.47,11.4):seam(t-i+.16*np.cos(a*3),.071)
        put(cream,line(t-10.21,.056,.03))
    if name=='arm':
        a=dist(s,4,8)
        d=t-2.31+.22*np.cos(2.8*s)
        seam(d-1.27,.06)
        put(coal,band(a,1.26,2.4)*band(t,3.3,8.45))
        seam(a-1.37,.039)
        put(cream,line(a-1.28,.033,.017)*band(t,3.5,6.17))
        for i in range(6):
            q=t-(3.49+.84*i)+.43*np.cos(s*1.72+i*.91)
            k=glow((a-1.45)/1.54)*(.95-.26*np.sin(s*2+i*3))
            put(ink,glow(q/.178)*k*.79)
            gleam(glow((q-.20)/.16)*k,[22,23,37])
        badge=box((s-4)*51,(t-1.98)*57,94,77,47)
        put(ink,smooth(-13,-6,badge))
        bevel(badge,5)
        put(deep,glow((badge-12)/2.2)*.56)
        put(peach,glow((badge-16)/2.1))
        gleam(glow((badge-30)/23)*smooth(.1,1,nz),[7,31,21])
        put(white,line(badge-5,1.3,1.4)*smooth(.0,.68,nz))
        guard=box((s-3.28)*47,(t-10.42)*40,119,74,23)
        bevel(guard,5)
        seam(t-8.45,.065);seam(t-12.39,.053)
        put(cream,band(t,11.79,12.11)*band(s,1.05,5.51))
        put(white,glow((s-3.54+.16*(t-10))/.063)*band(t,9.37,11.64)*.83)
        put(deep,band(t,9.8,11.55)*line(s-4.72,.066))
        put(ink,smooth(12.46,12.61,t))
    if name in ('fingers','web','glove','palm','sole'):
        col=navy*.74
        if name=='glove':
            put(ink,band(s,5,7))
            seam(t-.56,.058)
            put(red,band(t,.1,.39)*band(s,.69,3.56))
            d=box((dist(s,0,8)-.12)*26,(t-2.47)*27,16,32,12)
            seam(d/25,.07)
            gleam(smooth(0,9,d),[25,26,48])
        if name=='fingers':
            d=dist(s,1,2)
            col=navy*1.19
            put(ink,smooth(.54,.94,d))
            put([17,14,29],line(t-2.39,.087,.056))
            put([31,25,44],line(t-1.16,.09,.06))
            gleam(glow((d-.39)/.18)*(glow((t-1.43)/.17)+glow((t-.5)/.35)+glow((t-2.76)/.36)),[52,55,78])
            put(lilac,glow((t-.75)/.074)*glow(d/.49))
        if name=='sole':put(ink,band((y%27),0,8,1))
    if name=='leg':
        a=dist(s,1,8);b=dist(s,3,8)
        put(coal,band(a,2.36,3.99)*band(t,1.7,9.1))
        pipe=s-2.13-.27*np.cos(t*2)
        seam(pipe-.11,.042)
        put(cream,line(pipe,.045,.018)*band(t,.08,4.3))
        seam(s-3.87+.21*np.sin(t*1.7),.036)
        for i in range(6):
            d=t-2.87-i*.91+.26*np.cos(s*2.5+i*.83)
            k=glow((a-2.51)/1.19)
            put(ink,glow(d/.136)*k*.8)
            gleam(glow((d-.168)/.16)*k,[24,22,34])
        # knee slider front and outer face
        a1=dist(s,1.54+.17*glow((t-5.1)/.85),8)
        q=box(a1*59,(t-4.99)*50,104,92,65)
        put(ink,smooth(-19,-12,q))
        bevel(q,6)
        put(deep,glow((q-15)/2.51)*.61)
        put(peach,glow((q-19)/2.82))
        put(white,glow((q-7)/2.1)*sat(nz+.18))
        put(cream,band(t,4.1,4.38)*band(s,1.42,2.27))
        # tall protective boot
        d=t-7.95+.14*np.cos(s*2.35)
        put(coal,smooth(-.27,-.13,d))
        put(navy*1.04,band(d,.11,.93))
        seam(d,.074)
        put([152,151,192],line(d-.23,.042,.026))
        seam(d-.94,.07)
        f=box((s-1.87)*49,(t-9.8)*65,77,89,25)
        put(navy,smooth(0,6,f));seam(f/61,.052)
        put([131,141,197],glow((s-2.52+.13*t-1.21)/.048)*band(t,9.11,10.91))
        put(navy,band(t,11.15,15.25)*band(a,1.04,3.88))
        bolt((s-3.18)*41,(t-11.92)*37,19)
        for c in (11.45,12.14,12.58,13.15):seam(t-c+.19*np.cos(2*s),.063)
        put([20,18,33],smooth(14.17,14.35,t));put(lilac,line(t-14.13,.052,.043)*.77)
        gleam(glow((t-13.41)/.32)*glow(a/1.21),[35,38,59])
    if name=='flank':
        col=red.copy()
        a=(y+322); b=z-739
        # lower folded-in red and plum air scoop
        vane=tri(y,z,(-368,565),(-81,671),(-262,390))
        put(deep,glow(vane/8)*.71)
        put(red*[.82,.64,.71],smooth(-2,3,vane))
        gleam(smooth(0,9,vane)*smooth(-146,-284,y),[26,27,15])
        ch=z-578-.37*(y+334)
        gleam(glow((ch-12)/7)*band(y,-329,-127,28),[12,74,42])
        put(white,glow((ch-13)/3.2)*band(y,-329,-144,23)*.81)
        gleam(glow((z-864-.115*a)/12)*band(y,-479,-170,47),[11,51,27])
        gleam(glow((y+433+.5*(z-648))/12),[15,42,22])
        plane(a,b,1.53)
    if name=='flankedge':
        col=red.copy()
        put(deep,smooth(1.24,-.5,t)*.74)
        put(peach,glow((t-1.91)/.16))
        gleam(glow((t-2.22)/.11),[17,47,24])
        put(white,glow((t-2.02)/.108)*sat(nz+.43))
        put(cream,band(s,3.52,4.45)*band(t,1.25,1.68))
    if name in ('flankback','grille','plateback','rack','plateedge','peg','drop','bar','stalk','barend','swingend'):
        col=coal*.98
        if name in ('barend','swingend','drop'):bolt((u-.5)*2,(.5-v)*2,.61)
        if name=='bar':
            put(steel*.7,band(t,3.37,3.64))
            put(ink,line((t*12)%1-.3,.14)*band(t,3.7,4.9))
            gleam(glow((s-.72)/.11))
        if name in ('stalk','rack'):put([132,131,160],glow((s-.6)/.18)*.65)
    if name in ('peg','pegend'):
        col=steel*.72
        if name=='peg':put(coal,band(t,.09,.82))
        else:bolt(u-.5,.5-v,.32)
    if name=='core':
        a=dist(s,0,12)
        col=coal.copy()
        # Engine casting
        d=box(y+36,z-527,196,161,58)
        put(ink,smooth(-8,0,d))
        put([50,48,64],glow((d-8)/6))
        put(coal*1.29,smooth(14,25,d))
        for i in range(4):
            b=z-425-66*i
            axis=box(y+68,b,165,16,11)
            put(ink,smooth(-8,-2,axis))
            put(steel*(.88 if i>0 else .61),smooth(3,6,axis))
            gleam(glow((b-7)/4)*smooth(1,14,axis),[123,117,124])
            bolt(y-77,b,7.5)
        # tank
        d=z-754+.15*(y+243)
        mask=smooth(-9,6,d)*smooth(206,169,y)
        put(deep,smooth(-22,0,d)*smooth(205,183,y));put(red,mask)
        gleam(glow((a-1.41)/.13)*mask,[19,57,30])
        put(peach,line(a-1.96,.03,.033)*mask)
        put(navy*.81,smooth(48,40,x)*mask*smooth(895,956,z))
        put(cream,band(x,31,37,2)*mask*smooth(940,982,z))
        bolt(X,y+179,36)
        # underseat rail
        trim=z-742-.28*(y-285)
        put(red,band(trim,-43,54,4)*band(y,137,666,7))
        put(cream,band(trim,10,24,2)*band(y,227,632,8))
        # seat with edge binding
        d=2.86-a-.19*np.cos((y-132)/84)
        seat=smooth(135,178,y)*smooth(584,544,y)*smooth(-.19,.13,d)
        put(ink,seat)
        put(coal*.88,seat*smooth(.08,.19,d))
        put([139,127,146],seat*line(d-.31,.031,.025))
        put([174,146,122],seat*line(d-.51,.022,.016)*band(y%21,3,14,1.2))
        put(coal,band(y,138,204,6)*band(z,824,951,6))
        # illuminated tail
        tail=smooth(531,578,y)
        put(red,tail)
        gleam(glow((a-1.05)/.14)*tail,[10,53,38])
        gleam(glow((a-2.18)/.115)*tail,[15,36,28])
        put(white,line(a-1.06,.045,.021)*tail*.88)
        put(deep,band(a,2.32,2.68)*tail*.71)
        stripe=tri(y,z,(599,882),(690,886),(939,1046))
        put(deep,smooth(-5,0,stripe));put(cream,smooth(0,3,stripe))
        put(white,line(stripe-3,2,1.7))
        put(coal,smooth(4,5.18,a)*tail)
        put([38,25,47],line(a,.45,.1)*tail)
        put(cream,line(a-.43,.039,.021)*tail)
    if name in ('brakeLight','headLight'):
        f=(name=='brakeLight');a=51 if f else 72
        d=box(X,z-(1039 if f else 950),a,21 if f else 30,13)
        col=np.tile([107,19,43] if f else [182,226,255],(len(x),1))
        put([255,47,40] if f else [255,255,229],smooth(-1,4,d))
        put([255,209,128] if f else white,glow((d-5)/3.5))
        gleam(glow((z-(1043 if f else 953))/9)*sat(d*.24),[52,87,52])
    if name=='plate':
        col=cream.copy()
        a=(z-663)*1.17
        d=box(x,a,68,70,6)
        put(coal,smooth(3,-2,d))
        put([29,38,77],smooth(46,52,a))
        put(red,line(a-42,4,1.9))
        put(ink,line(a+46,3,1.9)*band(x,0,46))
        bolt(x-46,a-60,6)
        # an enamel badge matches the pod
        q=tri(-X,a,(-45,28),(-6,11),(49,26))
        put(navy,smooth(-2,1,q))
        put(red,smooth(-2,2,tri(-X,a,(-9,6),(-18,-31),(47,24))))
    if name=='nose':
        a=dist(s,0,9)
        col=red.copy()
        d=z-891+(y+777)*.22
        put(deep,.36*glow((a-2.13)/.39))
        # faceted intake under the brow
        q=tri(y,z,(-854,950),(-550,1022),(-693,943))
        put(deep,smooth(-10,8,q)*.72)
        put(ink,smooth(10,15,q)*.55)
        gleam(glow((z-962-(y+854)*.244)/5)*band(y,-841,-554,28),[12,81,41])
        gleam(glow((a-1.10)/.12),[13,61,27])
        put(white,glow((a-1.13)/.036)*smooth(6.1,4.1,t)*.87)
        gleam(glow((a-3.21)/.078),[13,48,25])
        put(coal,smooth(3.29,3.59,a)*smooth(-928,-861,y)*.81)
        put(cream,line(a-3.39,.05,.035)*smooth(-952,-902,y))
        put(deep,glow((t-5.74)/.078))
        # swept split wings
        q=tri(x,y,(4,-811),(34,-761),(85,-748))
        put(cream,smooth(-2,1,q)*smooth(2,1,a))
        put(white,smooth(3,6,q)*smooth(2,1,a))
        put(cream,smooth(-2,2,tri(x,y,(0,-787),(9,-750),(51,-736)))*smooth(2,1,a))
    if name=='dash':
        col=coal.copy()
        put(ink,smooth(8,0,box(X,z-991,70,44,12)))
        q=np.hypot(x,z-980)
        put(steel,line(q-34,4,2))
        put([116,218,255],line(q-27,2,1))
        put(red,line(z-980-X,4)*line(q,27))
    if name=='rim':col=coal*.7
    if name in ('glass','glassedge','silver'):
        if name!='silver':
            depth=(z-1090)/182
            col=ramp([30,69,124],[72,164,218],[183,244,255],sat(depth*.72+ax*.34))
            gleam(glow((x-84-21*depth)/9),[23,48,34])
            put([214,248,255],smooth(93,114,x+14*depth)*.81)
            gleam(glow((x-28+39*depth)/2.6),[43,34,30])
            put([226,253,255],smooth(1245,1264,z))
            put([56,122,170],smooth(1269,1274,z))
            put(white,line(t-2.36,.071,.033))
            if name=='glassedge':col[:]=[200,248,255]
        else:
            col=ramp([101,148,190],[189,220,236],[249,255,235],sat(.47+(z-1155)/63))
            put(white,line(x-406+(z-1156)*.73,9,4)*.78)
    if name in ('mirror','mirrorgloss'):
        col=red.copy()
        if name=='mirror':
            put(cream,glow((t-1.1)/.082))
            put(coal,smooth(2.18,2.81,t))
            gleam(glow((s-2.49)/.27),[19,49,24])
        else:gleam(glow((z-1167)/6),[24,77,53])
    if name in ('mud','mudend'):
        col=cream.copy()
        if name=='mud':
            put(white,glow((dist(s,2,8)-.88)/.13))
            put([230,141,65],glow((dist(s,2,8)-1.38)/.085)*.87)
            put(red,band(t,.57,.79))
            put([255,161,67],band(t,.82,.89))
    if name=='fork':
        a=(s+.15)/7*2*np.pi
        k=np.cos(a)
        # painterly mirrored strips on polished fork tubes
        val=np.sin(2.6*np.cos(a+.28))*.37+.52
        col=ramp([126,48,15],[245,145,13],[255,225,83],val)
        gleam(glow((k-.64)/.19),[37,80,145])
        put([136,61,16],band(t,1.09,1.24))
        put([255,241,157],band(t,1.46,1.56))
        put(ink,band(t,2.46,2.99))
        put(ramp([64,55,86],[135,135,166],[255,247,230],val),band(t,3,4.6))
        put(coal,smooth(4.15,4.41,t))
        bolt(y+740,z-330,20)
    if name=='swing':
        col=coal*1.11
        put(steel*.73,band(dist(s,0,6),.43,.8))
        put(ink,band(dist(s,0,6),.86,1.6))
        bolt(y-680,z-332,21)
    if name=='exhaust':
        # warm road, blue horizon and brush of white sky
        a=dist(s,6,8)
        col=ramp([65,57,83],[162,145,153],[244,233,216],sat(.91-a*.26+.19*np.sin(a*3.1)))
        put([75,69,91],glow((a-2.08)/.27)*.97)
        gleam(glow((a-1.28)/.23),[82,87,94])
        put([253,239,215],glow((a-1.26)/.088))
        put([134,144,175],glow((a-.5)/.26))
        for j in [4.98,5.32,6.93,7.26]:
            put(ink,line(t-j,.026,.015)*.77)
            put(white,line(t-j-.063,.023,.014)*.85)
        put(coal,smooth(7.35,7.64,t))
        put(steel,band(t,8.87,9.62))
        put([20,16,31],smooth(9.65,10.16,t))
        put(ink,smooth(-.14,.05,tri(s,t*2.5,(6.24,13.55),(5.14,13.61),(5.83,14.29))))
    if name=='pipeend':col=coal*.42

    return col*(1-.6*ao[:,None]*[.95,1,.77])
