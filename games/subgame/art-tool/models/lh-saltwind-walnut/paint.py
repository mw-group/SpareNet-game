import form as g
from details import *
ivory=col('ffedbe')
blue=col('1d687e')
gold=col('dc9a39')
wood=col('964c28')
def paint(name,F):
    X,y,z,nx,ny,nz,A,B,ao=F.T
    x=abs(X)
    H=abs(nx)
    # Large painted value shapes. Overhead soft box, warm sky and cool water fill
    l=sat(.748+.217*nz-.089*ny)
    occ=1-ao*.77
    light=0
    spec=0
    u,v=y,z
    c=ivory
    if name=='body' or name=='apron':
        # sweeping stripe on the hull
        b=-.615+1.73*smooth((y-.18)/6.38)+.508*smooth((-y-1.61)/3.55)
        t=.111+1.05*smooth((y-.225)/6.59)-.347*smooth((-y-2.27)/2.94)
        b=b-.029*gauss(y+4.18,.51)-.085*smooth((y-4.6)/1.31)
        b-=.067*smooth((-y-3.83)/1.04)
        t+=.162*smooth((-y-4.06)/1.03)
        t=mx(t,b+.048)
        # the stripe flows to the point of the bow
        b+=.041*gauss(y+4.95,.31)
        c=mix(wood,blue,step(z-b))
        c=mix(c,ivory,step(z-t))
        c=mix(c,gold,.94*line(z-t-.025,.019))
        light=.049*gauss(z-t,.31)
        spec=23*gauss(nz-.49,.105)*H+18*gauss(H,.27)*sat(nz*2)
        if name=='body':
            u,v=y,B*.331
            spec=spec+16*gauss(B-4.42,.8)+14*gauss(B-2.55,.20)+10*gauss(B-7.7,.23)
            light+=.097*gauss(B-3.54,1.32)
            # plane-cut planks, color and grain varying with growth rings
            timber=step(b-z)
            w=v+.021*sin(y*2.97)+.02*noise(y,v*2.7)
            stria=(noise(y*.7,w*25)*19+noise(y*2,w*81)*11+noise(y*1.02,w*8)*13)
            c+=timber[:,None]*stria[:,None]*np.array([1,.84,.61])
            c=add(c,.063*timber*gauss(z-b,.105))
            # aft seat and wing occlusion
            occ*=1-.333*gauss(y+.12,1.4)*gauss(z-1.28,.48)
            occ*=1-.183*gauss(y-5.76,.87)*gauss(z-1.035,.175)
            c=mix(c,ivory,step(y-4.93)*step(z-1.019))
            occ*=1-.17*gauss(x-.27,.16)*gauss(y-5.9,.88)
            occ*=1-.22*gauss(y+.102,.312)*gauss(B-9,1.46)
            spec+=19*gauss(B-1.57,.307)*gauss(y-3.44,2.91)
    if name.startswith('wing') or name.startswith('tail'):
        wing=name.startswith('wing')
        f=x if wing else x*1.49+4.48
        u,v=x,y
        d=f-7.68
        c=mix(ivory,blue,step(d))
        c=mix(c,gold,line(d+.223,.122))
        c=mix(c,gold,line(d+.414,.023))
        spec=39*gauss(B-.098,.049)+12*gauss(B-.063,.016)+16*gauss(B-.817,.06)
        if name.endswith('1'):spec*=.14
        if wing:
            R=abs(x-2.7)
            taper=sat((y-.025)*.67)
            # Wrap the engine shoulders onto the wing
            cuff=.55-.299*taper-.032*gauss(y+1.2,.39)
            if name=='wing1':cuff=.574-.294*taper
            delta=R-cuff
            c=mix(c,blue,step(-delta))
            occ*=1-.35*gauss(delta,.064)-.11*gauss(delta,.19)
            spec=spec*(.58+.42*step(delta))+step(-delta)*16*gauss(R-.29,.121)
        else:
            occ*=1-.32*gauss(x-2.87,.18)-.33*gauss(x-.31,.22)
            c=mix(c,gold,step(.548-x))
            c=mix(c,blue,step(.48-x))
        light=0 if name.endswith('1') else -.046+.047*gauss(B-.26,.23)
        spec=spec+19*gauss(B-.124,.014)*step(nz)
    if name in ('fin','rim'):
        d=z-2.331-.173*(y-5.95)
        c=mix(ivory,blue,step(d))
        c=mix(c,gold,line(d+.127,.083))
        light=.063+.055*gauss(ny+.35,.2)
        spec=30*gauss(ny+.493,.174)+14*gauss(nz-.532,.20)
        occ*=1-.23*step(2.97-x)*gauss(z-1.10,.16)
        light+=.073*gauss(z-2.09,.59)
        band=box(y-5.948,z-1.067,.774,.219,.097)
        inside=step(2.963-x)
        c=mix(c,blue,step(-band)*inside)
        occ*=1-.31*gauss(band,.027)*inside
    if name=='motor':
        u,v=y,B*.231
        c=mix(blue,ivory,step(-1.625-y))
        c=mix(c,gold,line(y+1.91,.053))
        spec=34*gauss(nz-.65,.096)+23*gauss(nz-1,.078)
        spec+=18*gauss(nz-.77,.22)
        light=.073+.113*gauss(nz-.59,.24)
        occ*=1-.24*gauss(z-1.375,.32)*gauss(y,.9)
    if name=='radial':
        u=x;v=z
        r=hypot(x-2.7,z-1.24)
        c=mix(col('272331'),gold,step(A-4.8))
        c=mix(c,gold,step(3.01-A))
        spec=62*gauss(nz-.58,.17)
    if name=='bezel':
        return mix(col('8b501e'),col('ffdb75'),sat(.51+nz*.61-.27*ny))
    if name=='lamp':
        return mix(np.where((X<0)[:,None],col('00de69'),col('ff190e')),col('fffbd6'),.77*sat(.7*nz+.36*(A-1)))
    if name=='strut':
        c=mix(blue,col('8190a1'),line(A-.35,.075))
        c=mix(c,ivory,line(A-.62,.026))
        spec=29*gauss(ny+.914,.15)
    # ambient bounce
    C=c*((l+light)*occ)[...,None]+(1-l)[:,None]*col('241d2c')
    C+=((spec+brush(u,v)*1.05)*occ)[:,None]*np.array([1,.92,.77],np.float32)
    if name=='body':
        D=nearest(y,[-4.48,-3.806,-3.497,-1.714,-.731,.224,1.16,2.105,3.32,4.55,5.171,6.339])
        C=joint(C,D,v,.73)
        C=seam(C,z-b,.98)
        C=rivet(C,z-t-.093,tile(y,.19),.68)
        C=seam(C,z-t-.055,.52)
        C=seam(C,tile(v-.12,.22),.68*step(b-z))
        C=add(C,.133*gauss(z-b+.042,.019))
        C=seam(C,B*.33-.53,.57*step(-y-3.13))
        C=seam(C,B*.33-.88,.56*step(y-2.1))
        C=cabin(C,x,y,z,B,ao,X)
        # brass lip around the prow and keel

        C=add(C,.275*gauss(y+4.837,.012))
        C=seam(C,y+4.856,.86)
        trim=mix(col('93421d'),col('e9a84e'),sat(.57+.44*nz))
        trim=add(trim,.34*gauss(nz-.33,.22)+.186*gauss(y+4.912,.024))
        C=mix(C,trim,step(-y-4.856))
        C=mix(C,mix(col('0d3243'),col('297b8e'),sat(.75+.71*nz)),step(-y-4.904,.006))
        C=add(C,.438*gauss(nz-.206,.223)*step(-y-4.895))
        C=seam(C,x-.079,.83*step(-y-3.42)*step(y+4.849)*step(z-.13))
        # cargo door & recessed latch
        a=y-1.599
        h=z-.204-.055*a
        D=box(a,h,.468,.785,.153)
        C=seam(C,D,1.31,.012)
        C=add(C,.154*gauss(D+.035,.014))
        C=seam(C,box(a+.368,abs(h)-.496,.093,.04,.022),.79,.018)
        H=box(a-.254,h-.097,.112,.045,.039)
        C=mix(C,col('282430'),step(-H))
        C=mix(C,col('f0aa50'),step(-H-.019))
        C=add(C,.32*gauss(H+.03,.012)*step(h-.1))
        # service cover, club flashes
        C=hatch(C,y+2.73,z+.103,.333,.138,.08)
        C=hatch(C,y-.642,z+.85,.315,.126,.061)
        flash=mx(abs(y-2.669-.5*(z-.68))-.102,abs(z-.693)-.154)
        flash=mn(flash,mx(abs(y-2.396-.5*(z-.68))-.075,abs(z-.693)-.154))
        C=mix(C,col('cb492d'),step(-flash)*.967)
        # modelled bronze tail boot
        C=mix(C,mix(col('0e394b'),col('308598'),sat(.55+.56*nz)),step(y-6.526))
        C=mix(C,gold,line(y-6.503,.036))
        C=seam(C,y-6.47,1)
        # catches along each lacquered chine
        C=add(C,.193*gauss(B-6.595,.154)*gauss(y+.246,3.288))
        C=add(C,.126*gauss(B-2.614,.173)*gauss(y-3.267,1.782))
        C=dark(C,.18*gauss(z-b+.143,.197))
    elif name.startswith('wing') or name.startswith('tail'):
        if wing:
            D=nearest(x,[.972,1.129,1.925,3.518,4.302,6.185,7.11,7.225,8.187])
            C=joint(C,D,B*2.26,.75)
            C=seam(C,(B-.196)*2.42,.57)
            C=rivet(C,(B-.175)*2.42,tile(x,.157),.62)
            C=hinge(C,box(x-5.943,(B-1.03)*2.45,2.214,.591,.065),.93)
            C=joint(C,x-5.56,B*2.2,.82*step(B-.75))
            # Sunlit enamel, little service hinges, inspection disk
            C=add(C,.116*gauss(B-.135,.021)*step(nz))
            C=add(C,.054*gauss(B-.329,.132)*step(nz))
            C=dark(C,.088*gauss(B-.027,.039)*step(nz))
            hingeX=nearest(x,[4.224,6.315,7.896])
            C=seam(C,box(hingeX,(B-.787)*2.2,.094,.035,.02),.93)
            if name=='wing0':
                R=hypot(x-1.538,y+.385)
                C=seam(C,R-.113,1.12)
                C=dark(C,.11*step(.101-R))
                C=seam(C,box(x-1.538,y+.385,.059,.015,.011),.91)
            # the anodised wingtip light ferrule
            C=mix(C,gold,step(x-8.966))
            C=seam(C,x-8.965,1)

            # scuffed leading edges in the salt air
            daubs=sat(2.58*(noise(x*17,B*139)+.5*noise(x*43,B*232)-.674))
            C=add(C,.424*daubs*gauss(B-.059,.064))
            C=add(C,.241*gauss(B-.148,.015)*gauss(x-6.88,1.716))
            C=add(C,.173*gauss(B-.08,.014)*gauss(x-1.52,.48))
            C=add(C,.156*gauss(B-.132,.018)*gauss(x-4.15,.729))
            if name=='wing0':C=badge(C,x-5.23,y+.225,.744)
        else:
            C=joint(C,nearest(x,[.623,1.489,2.336,2.739]),B*1.5,.69)
            C=hinge(C,box(x-1.635,(B-.977)*1.52,.958,.414,.05),.86)
        C=seam(C,d,.82)
        C=seam(C,d+.355,.47)
        C=add(C,.138*gauss(d+.14,.03))
    elif name=='fin':
        C=joint(C,y-6.479,z,.88)
        C=hinge(C,y-6.57,step(z-.62)*.76)
        C=seam(C,z-1.034,.84)
        C=seam(C,d,.71)
        C=seam(C,band,inside*1.17)
        C=rivet(C,band+.046,tile(y,.146),inside)
        C=add(C,.158*gauss(ny+.282,.069))
        C=badge(C,y-5.973,z-1.631-.074*inside,.483-.125*inside)
    elif name=='motor':
        C=joint(C,nearest(y,[-1.813,-1.585,-1.405,-.525,.456,1.244]),v,.95)
        C=seam(C,tile(v,.667),.60)
        C=add(C,.195*gauss(y+1.855,.017))
    elif name=='radial':
        C=radial(C,x,z,r,A,nz)
    elif name=='strut':
        C=seam(C,A-.27,1.4)
        C=seam(C,A-.52,1.5)
        r=hypot(y+np.where(y<-2,3.5,.1),z+np.where(y<-2,1.76,1.72))
        C=mix(C,col('2c2830'),step(.083-r))
        C=mix(C,col('e4bf88'),step(.061-r))
        C=mix(C,col('55434a'),step(.031-r))
    if name in ('motor','wing0','wing1'):
        # Shared shading function on the engine bonnet & both wing roots
        e=abs(x-2.7)
        w=np.interp(y,[-1.61,-1.325,-.774,-.121,.61,1.135,1.7],[.599,.602,.572,.521,.403,.265,.015])
        d=e-w-.044
        s=sat((z-1.255)*2+.123)
        alpha=1.0 if name=='motor' else step(-d)
        blend=step(y+1.383,.03)
        surface=mix(col('133342'),col('21758a'),sat(.35+.61*nz-.08*ny))
        spec=gauss(e-.57*w,.064)*s*.194+gauss(nz-.63,.144)*.096
        surface=add(surface,spec+brush(y,x+z)/210,'c9efff')
        surface=dark(surface,.27*gauss(z-1.415,.21)*gauss(y,.843)+.126*gauss(d,.057))
        panel=nearest(y,[-1.394,-.576,.389,1.245])
        surface=joint(surface,panel,e+z*.227,.96)
        surface=seam(surface,e-w*.67,.68*step(z-1.532))
        C=mix(C,surface,alpha*blend)
        C=seam(C,d,blend*step(1.164-y))
        C=rivet(C,d+.043,tile(y,.164),.97*blend*step(1.164-y))
    if name in ('body','strut'):
        # sockets for the main wheel fairings
        r=box(y+.10,z+.904,.304,.369,.171)
        if name=='body':
            C=dark(C,.32*gauss(r,.096))
            C=mix(C,col('534235'),step(-r))
            C=seam(C,r-.019)
            C=rivet(C,r+.067,tile(y-.024,.131),.76)
        if name=='strut':
            C=mix(C,col('534235'),step(.075-A)*step(y+2))
            C=seam(C,A-.104,.96)
            C=add(C,.217*gauss(A-.142,.018)*step(y+2))
    if name=='apron':
        C=dark(C,.29*gauss(abs(y)-1.275,.171))
    return C
def raster(S=2):
    P=np.array(g.pts)
    N=np.load('tmp/normal.npy')
    samples={}
    for name,f in g.faces:
        a=np.array(f)
        ij=a[:,0].astype(int)
        uv=a[:,1:3]*S-.5
        (u0,v0),(u1,v1)=np.ceil(uv.min(0)).astype(int),np.floor(uv.max(0)).astype(int)
        if u0>u1 or v0>v1:continue
        yy,xx=np.mgrid[v0:v1+1,u0:u1+1]
        inv=np.linalg.inv(np.vstack([uv.T,np.ones(3)]))
        k=inv@np.array([xx.ravel(),yy.ravel(),np.ones(xx.size)])
        mask=(k.min(axis=0)>-1e-6)
        z=np.column_stack([P[ij],N[ij,:3],a[:,3:5],N[ij,3]])
        row=(k[:,mask].T@z).astype(np.float32)
        samples.setdefault(name,[]).append(((yy.ravel()[mask]*1024*S+xx.ravel()[mask]).astype(np.int32),row))
    out=np.zeros((1024*S*1024*S,3),np.float32)
    cov=np.zeros(len(out),bool)
    for name,r in samples.items():
        a,b=map(np.concatenate,zip(*r))
        b[:,3:6]/=np.linalg.norm(b[:,3:6],axis=1)[:,None].clip(.001)
        for i in range(0,len(a),100000):
            k=slice(i,i+100000)
            out[a[k]]=paint(name,b[k])
        cov[a]=1
    # box filter and mask-aware padding
    cov=cov.reshape(1024,S,1024,S).sum(axis=(1,3))
    out=out.reshape(1024,S,1024,S,3).sum(axis=(1,3))/mx(cov,1)[:,:,None]
    fill=cov>0
    for i in range(13):
        border=np.zeros_like(cov)
        for ax in (0,1):
            for s in (-1,1):
                mask=~fill&np.roll(fill,s,axis=ax)
                yy,xx=np.where(mask)
                out[yy,xx]+=out[(yy-s*(ax==0))%1024,(xx-s*(ax==1))%1024]
                border[yy,xx]+=1
        ind=border>0;fill|=ind
        out[ind]/=border[ind,None]
    out[~fill]=[129,104,83]
    return out.clip(0,255)
