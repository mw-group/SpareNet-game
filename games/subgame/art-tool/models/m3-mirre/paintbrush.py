"""Decorative and light passes evaluated in surface space. Swatches and portrait are sampled in sRGB."""
import numpy as np
from numpy import sin,cos,pi,exp,sqrt,abs
def sources(a,b):
    global concept,study,rng
    concept=a;study=b;rng=np.random.default_rng(117)
def sample(pic,x,y):
    h,w=pic.shape[:2]
    x=np.clip(x,0,w-1.1);y=np.clip(y,0,h-1.1)
    i=x.astype(int);j=y.astype(int)
    a=(x-i)[...,None];b=(y-j)[...,None]
    return pic[j,i]*(1-b)*(1-a)+pic[j+1,i]*b*(1-a)+pic[j,i+1]*(1-b)*a+pic[j+1,i+1]*b*a
def curve(x,p):
    a,b=zip(*p)
    return np.interp(x,a,b)
def sat(a):return np.clip(a,0,1)
def smooth(a,lo,hi):
    t=sat((a-lo)/(hi-lo));return t*t*(3-2*t)
def mix(a,b,f):
    f=sat(f)[...,None]
    return np.array(a)*(1-f)+np.array(b)*f
def tint(a,f):return a*f[...,None]
def gauss(a):return exp(-a*a)
def rgb(a):return np.array(a,dtype='f')
def fract(x):return x-np.floor(x)
def woven(u,v):
    return 1+.019*sin(u*.84)*cos(v*.145)+.014*sin(.63*v)+.018*sin(.32*u+.12*sin(v*.1))*cos(.28*v)
def hair(u,v,shine,phase=0):
    # comb marks nest into broad undulating clumps
    w=u+.024*sin(v*5+phase+6.283*u)+.01*sin(v*6-u*pi*4)
    a=w*pi*2
    p=.45+.25*sin(4*a)+.14*sin(8*a-v)+.09*sin(15*a+2*v)+.055*sin(31*a-v*2)+.039*sin(58*a+3*v)+.036*sin(79*a)
    t=p*.53+.74*shine
    col=mix([64,19,15],[179,62,22],t*1.33)
    return mix(col,[255,145,56],(t-.63)*1.67)
def portrait(x,y,z):
    X=abs(x);h=770-(z-801)*2.00
    mid=514+9*gauss((h-628)/89)+5*gauss((h-546)/38)
    a=mid+x*1.997
    for xc,q in [(414,1),(615,-1)]:
        d=a-xc
        a+=q*12*gauss((d-q*4)/56)*gauss((h-488)/49)
    a-=np.tanh((a-525)*.36)*4.5*smooth(h,622,630)*smooth(h,658,651)*gauss((a-525)/34)
    rad=curve(h,[(80,335),(336,280),(480,250),(593,211),(632,205),(675,183),(708,150),(731,113),(749,75),(766,22)])
    rad+=smooth(h,555,465)*20
    # cheek colour and reflected light across the mandible. Clamp the projection
    # to the inside of the painted face and hand off to the side before that limit.
    base=sample(study,np.clip(a,mid-rad,mid+rad),np.minimum(763,h))*[1.01,1.035,1.04]
    sx=curve(y,[(0,1474),(43,1480),(70,1493),(94,1510),(120,1547),(147,1582)])
    sy=np.clip(h-7,535,712)
    side=sample(study,sx,sy)*[1,1.04,1.065]
    skin=mix([188,91,58],[249,166,111],smooth(y,28,107))
    side=mix(skin,side,smooth(h,525,565)*smooth(h,774,675)*smooth(y,29,83))
    side=mix(side,[250,113,88],.36*gauss((h-586)/59)*gauss((y-102)/40))
    f=smooth(y,130,89)*smooth(h,528,563)
    f=np.maximum(f,smooth(X*2,rad-47,rad-7)*smooth(h,511,565))
    base=mix(base,side,f)
    # Short, upswept temporal curl from the profile painting.
    px=1312+1.91*y
    py=h+9
    edge=curve(h,[(345,94),(402,91),(470,73),(523,63),(546,67),(576,79),(591,94),(604,68),(612,38),(620,20)])
    line=smooth(y,edge+3,edge-3)*smooth(h,618,606)*smooth(h,296,365)
    strand=sample(study,np.clip(px,1369,1499),np.clip(py,350,608))
    base=mix(base,strand,line)
    return base
def bend(X,values):
    # Cubics on evenly spaced guides, softened at both ends.
    r=np.clip(X/20,0,len(values)-1.001)
    i=r.astype(int)+1
    a=np.pad(np.array(values,dtype=np.float32),(1,2),mode="edge")
    f=fract(r)
    return a[i]+.5*f*((a[i+1]-a[i-1])+f*(2*a[i-1]-5*a[i]+4*a[i+1]-a[i+2]+f*(3*(a[i]-a[i+1])+a[i+2]-a[i-1])))

def scalp(x,y,z,nx,ny,nz,L,oc):
    # A continuous fan converging on each braid, with a shallow countercurve
    # close to the part and a tighter turn as the hair passes behind the ear.
    offset=9*smooth(y,48,165)*smooth(z,1155,1093)+2*smooth(y,0,110)
    X=abs(x-offset)
    s=np.tanh((x-offset)*.17)
    back=smooth(y,39,-119)
    sweep=smooth(X,25,184)
    q=np.arctan2(y+5+(.60-.105*sweep)*X,z-991+(.50+.20*sweep-.62*back*(1-sweep))*X)
    # Sculpt the lower arcs asymmetrically in the same coordinates as the
    # crown. Keep the stroke coordinate increasing across the whole lock.
    left=(1-s)*.5
    hi=bend(X,[.746,.762,.799,.877,.95,.987,.994,.962,.896,.855,.83])
    hi+=left*bend(X,[0,.025,.056,.070,.052,.021,.009,.003,0,0,0])
    hi-=.025*s
    w=1.015-.36*smooth(X,32,150)
    q+=.035*sin(X*.021+q*1.41+.59*s)*smooth(X,0,92)*smooth(q,.89,.23)
    q+=.023*s*gauss((q+.3)/1.3)
    blend=smooth(q,.06,hi)
    d=q-hi
    q=q+(.72-hi)*blend
    q+=np.maximum(d,0)*(1.0/w-1)
    # Warm shadow, copper and sunlit ginger, with combed brushwork.
    stops=[-3.15,-2.56,-2.11,-1.46,-1.015,-.45,-.16,.265,.72,1.265,2.0,3.15]
    t=np.interp(q,stops,np.arange(len(stops)))
    f=fract(t)
    b=t*2*pi
    along=X*.006+smooth(z,1120,925)
    fine=b+.17*sin(b+along*1.7)+.085*sin(4*along+1.7*t)
    # Drag a bristled brush with tapering tips in the direction of the hair.
    bristles=np.random.default_rng(117).normal(0,1,2048)
    def rake(phase):
        x=phase*114
        i=np.floor(x).astype(int)
        return bristles[i%2048]*(1-fract(x))+bristles[(i+1)%2048]*fract(x)
    brush=.041*rake(fine/30)+.046*rake(fine/14+.002*sin(3*along))+.043*rake(fine/7-.006*cos(2.7*along))
    brush+=.032*cos(3.6*fine+2*along)*(.48+.52*sin(b*.77+along*3))
    edge=gauss(f/.084)+gauss((f-1)/.065)
    ridge=.039*sin(pi*f)**.55-.074*cos(b+.81)-.12*edge
    ridge-=.146*gauss((q-.72)/.032)
    ridge+=.066*gauss((q-.81)/.09)
    # Lower locks sit in reflected amber light from the neck.
    occ=.31*oc
    base=.385+.19*L+.105*nz+.061*smooth(z,874,1041)-occ
    base=base+.109*smooth(z,966,846)-.07*smooth(nz,.19,-.5)
    base+=.015*gauss((z-939)/50)*smooth(y,-44,71)
    # A broken highlight moves across the strands in the key light.
    h=gauss((nz*.65+ny*.48-nx*.55-.83-.048*sin(b+1))/.105)
    high=h*(.74-.34*cos(b+1))+.47*gauss((nz-.49)/.18)*smooth(z,947,1090)
    groove=gauss(X/(5+3*smooth(y,64,157)))
    val=base+ridge*(.66+.34*smooth(z,860,1028))+brush+.146*high
    val+=.045*sin(b*.42+.45*along)-.232*groove-.115*gauss(X/24)
    # Tuck the ends into the band at the temples. Round the painted lip.
    drop=bend(X,[1069,1049,1041,1030,1024,1022,996,971,966,945,919])
    drop-=left*bend(X,[0,26,36,28,18,11,10,6,3,0,0])
    lip=(z-drop)
    front=smooth(y,22,105)
    val-=.063*smooth(q,1.01,1.26)
    val-=front*(.143*gauss(lip/12)+.092*smooth(lip,16,-4))
    val+=front*.060*gauss((lip-30)/14)
    val+=.054*gauss((y-73)/50)*gauss((z-1008)/42)
    val-=.107*gauss((z-948)/24)*smooth(y,-31,71)
    val-=.055*smooth(z,900,810)
    val+=.075*gauss((z-1064)/71)*gauss((q-.85)/.22)
    # A band of light on the leading face, then a soft occlusion line
    # between the rolled edge and the temple lock.
    val-=.080*gauss((q-.65)/.114)*front
    val+=.073*gauss((lip-51)/17)*front*gauss((q-.95)/.29)
    val-=.037*smooth(z,1072,1162)
    val-=.064*smooth(q,.72,.049)*smooth(y,-41,130)
    val+=.020*sin(1.6*fine+along)*smooth(z,1011,1145)
    val+=.069*gauss((nz-.26)/.20)*smooth(y,-54,-141)
    colour=mix([64,17,12],[173,54,18],val*1.96)
    colour=mix(colour,[252,144,58],(val-.51)*2.03)
    return colour

def paint(k,x,y,z,nx,ny,nz,oc,u,v):
    if k.startswith("nape"):k="nape"
    n=np.maximum(.02,sqrt(nx*nx+ny*ny+nz*nz))
    nx=nx/n;ny=ny/n;nz=nz/n
    L=-.45*nx+.46*ny+.765*nz
    light=1+.19*L+.085*nz-.55*oc
    A=2*pi*u;X=abs(x)
    noise=rng.normal(0,1.9,len(x))
    if k in ['portrait','jaw','nape','under','crown','fringe']:
        h=portrait(x,y,z)
        if k=='jaw':
            col=tint(mix([173,81,52],h,smooth(v,.45,1)),.74+.25*v)
        else:
            back=scalp(x,y,z,nx,ny,nz,L,oc)
            col=back
            if k=='portrait':
                side=smooth(y,63,39)*smooth(z,903,939)
                low=smooth(z,864,823)*smooth(y,78,36)
                # Restore a softly lit forehead in the space under the new part.
                cut=curve(x,[(-109,972),(-89,998),(-58,1006),(-44,1005),(-27,996),(-18,988),(0,988),(15,997),(37,1017),(60,1030),(84,1018),(102,1001)])
                forehead=sample(study,593+x*.63,308-(z-1000)*.7)*[1.,1.045,1.075]
                forehead=mix(forehead,[255,187,130],np.full_like(x,.59))
                forehead=tint(forehead,1.018-.051*smooth(z,997,1058))
                h=mix(h,forehead,smooth(z,cut-2,cut+11)*smooth(X,103,86))
                side=np.maximum(side,smooth(y,112,85)*smooth(z,957,990))
                # The shorter locks cast a warm shadow on the wisps at the ears.
                wisp=smooth(X,83,110)*smooth(z,969,1008)
                side=np.maximum(side,wisp)
                back=tint(back,1-.29*wisp)
                member=np.maximum.reduce([side,low,smooth(v,.955,.996)])
                col=mix(tint(h,1-(.36-.33*smooth(z,987,1018))*oc+.045*smooth(z,895,964)),back,member)
                lip=bend(X,[1060,1035,1014,1003,1003,1010,992,956,950])*(x<0)+bend(X,[1060,1058,1046,1037,1028,1024,1005,973,950])*(x>=0)
                shade=smooth(z,lip-25,lip+8)*smooth(y,80,130)
                col=tint(col,1-.166*smooth(v,.86,.994)-.209*shade)
                # strand shadow along the curve of the temples
                col=tint(col,1-.11*smooth(y,102,69)*gauss((z-906)/46))
                noise*=.52
            if k=='under':col=tint(col,.57+.32*v)
    elif k.startswith('arch'):
        strap=tint(rgb([136,63,36]),.88+.28*L-.42*oc+.053*sin(u*61))
        strap=mix(strap,[231,152,84],.66*gauss((abs(X-76)-13)/1.4)*(fract(y/9)<.64))
        col=mix(tint(rgb([169,91,39]),light),strap,smooth(abs(X-76),22,16))
    elif k.startswith('ear'):
        sx=1311-2.12*((y-20)*.78-(X-147)*.61)
        sy=605-(z-886)*2
        a=sample(study,np.clip(sx,1248,1377),np.clip(sy,538,670))
        skin=mix([191,79,48],a,smooth(v,.04,.42))
        skin=mix(skin,[240,134,91],.65*smooth(y,28,51)*smooth(v,.51,.07))
        back=scalp(x,y,z,nx,ny,nz,L,oc)
        col=mix(back,tint(skin,1.05+.09*L-.32*oc),np.maximum(smooth(v,.05,.24),smooth(y,3,27)*smooth(z,930,916)))
    elif k.startswith('plait'):
        # alternating slant of each interlaced lobe
        d=(v-.12)*5.02
        phase=2*pi*(d+.27*cos(A+.77))
        stripe=.5+.5*cos(phase)
        sh=sat(.46+.27*L+.12*nz-.56*oc-.24*smooth(stripe,.54,.95))
        main=hair(u+.13*sin(d*pi)+.03*sin(phase),v,sh)
        main=tint(main,.94+.13*sin(phase))
        # Interlocking tufts, painted over the alternating swell of the plait.
        b=fract(v*4.48+.14)
        yy=314+np.clip(-cos(A-.8)*22+6*(b-.5),-22,22)
        patch=sample(concept,114+b*40,yy)
        patch=tint(patch,1.04+.28*L+.11*nz-.48*oc)
        mask=smooth(v,.05,.16)*smooth(v,.627,.55)*smooth(abs(ny),.05,.58)
        main=mix(main,patch,.84*mask)
        # Carry the gathered hair right into the first crossover.
        main=mix(scalp(x,y,z,nx,ny,nz,L,oc),main,smooth(v,.005,.126))
        tip=hair(u,v,sat(sh+.1),1.4)
        ribbon=mix([121,30,29],[255,116,88],.62+.39*L+.1*sin(A*7)+.08*sin(v*195))
        col=mix(mix(main,tip,smooth(v,.62,.71)),ribbon,smooth(v,.611,.619)*smooth(v,.767,.759))
    elif k.startswith('bow'):
        col=mix([137,31,34],[255,122,90],.64+.35*L+.09*sin(A*3+6*v)-.41*oc+.12*v)
        col=tint(col,woven(u*109,v*91)*(.97+.1*sin(u*pi*4+v*2)))
    elif k=='linen' or k.startswith('sleeve'):
        col=outfit(k,x,y,z,u,v,L,nx,ny,nz,oc,light)
    elif k=='collar':
        green=tint(rgb([55,142,124]),light*.81+.13*sin(v*20) +.12)
        skin=tint(rgb([242,147,99]),light*.9)
        opening=smooth(y,18,42)*smooth(X,44,34)
        col=mix(green,skin,np.maximum(opening,smooth(v,.28,.32)))
    elif k=='lining':
        col=tint(rgb([174,71,45]),.89-.53*v+.1*L)
    elif k in ('wicker','base'):
        col=wicker(k,x,y,z,u,v,light,L,oc)
    elif k.startswith('glass'):
        col=glass(k,u,v,L,nz,oc)
    else:
        skin=rgb([241,157,106]) if k.startswith(('leg','sole','foot')) else rgb([253,172,121])
        hue=.92+.19*L+.07*nz-.5*oc
        if k.startswith(('digit','thumb','palm')):hue+=.01
        col=tint(skin,hue)
        if k.startswith(('palm','thumb','digit')):
            col=mix(col,[234,99,64],.19*smooth(v,.1,.8))
            b=smooth(v,.02,.59) if k.startswith('palm') else np.ones_like(v)
            col=tint(col,1+b*(-.057*smooth(ny,.35,-.55)+.05*L))
            if k.startswith('palm'):
                col=tint(col,1-.22*gauss((v-.99)/.135)*(.62+.38*cos(10*A)))
        col=mix(col,[198,75,55],.26*(1.32*gauss((z-239)/32)+gauss((z-423)/36)))
        if k.startswith('fore'):
            col=tint(col,1-.22*gauss(v/.27))
            freckles=.24*smooth(sin(y*.94)*sin(1.38*x+z*.67)*sin(.72*z),.64,.92)
            col=mix(col,[173,80,46],freckles)
        if k.startswith(('leg','foot')):
            col=tint(col,1-.48*smooth(z,190,335))
            col=mix(col,[208,94,65],.2*gauss((z-85)/25))
            sc=smooth(z,139,52)*smooth(nz,-.55,.39)
            sand=(sin(1.006*x+y)*sin(1.18*y+z)*cos(1.45*z+x))
            col=mix(col,[255,227,151],sc*smooth(sand,.33,.55))
        if k.startswith('foot'):
            # Toe fan. The nail and joints follow the actual outline around to the small toe.
            t=u*15
            x0=curve(t,[(0,350),(1,354),(2,364),(3,377),(4,396),(5,417),(6,433),(7,445),(8,451)])
            X0=curve(v,[(0,884),(.265,907),(.44,916),(.60,926),(.735,938),(.94,949),(1,951)])
            Y0=X0+2*sin(u*2*pi)
            toes=sample(concept,x0,np.minimum(Y0,954))
            j=smooth(t,.0,1.55)*smooth(t,7.85,6.75)*smooth(v,.34,.62)*smooth(toes[:,2],163,115)
            col=mix(col,tint(toes,.973+.126*L),j)
            col=tint(col,1-.18*smooth(v,.81,.99))
        if k.startswith('sole'):col*=.82
        if k.startswith('digit'):
            nail=(((u-.127)/.098)**2+((v-.72)/.151)**2)
            col=mix(col,[255,201,159],.65*smooth(nail,1.3,.65))
            col=tint(col,1-.11*gauss((v-.42)/.047)-.14*gauss(v/.19))
    if k.startswith('fore') or k.startswith('leg'):
        col=tint(col,1+.026*L)
    return np.clip(col+noise[:,None],2,255)
def outfit(k,x,y,z,u,v,L,nx,ny,nz,oc,light):
    d=abs(u-.5)*2
    t=2*pi*u
    X=abs(x)
    panel=k=='linen'
    sh=sat(.48+.37*L+.12*nz-.54*oc+.094*sin(t*4+1.5*sin(v*7))+.047*cos(t*7+7*v))
    if not panel:
        sh+=.18*gauss((v-.745)/.07)-.34*gauss((v-.565)/.057)-.47*gauss((v-.96)/.07)
    shirt=mix([14,52,52],[52,149,127],sh*1.29)
    shirt=mix(shirt,[164,214,163],(sh-.68)*1.82)
    shirt=tint(shirt,woven(u*520,v*180))
    if not panel:
        folds=.075*cos(22*u+7*v)+.11*sin(40*u-9*v)+.049*cos(26*u+v*15)
        shirt=tint(shirt,1+folds*gauss((v-.48)/.18))
        shirt=tint(shirt,1-.19*gauss((v-.59)/.026))
    ang=np.arctan2(X*.828,y)
    ar=np.minimum(ang,pi-ang)
    if not panel:
        col=mix(shirt,[190,222,165],.68*gauss((v-.8)/.008)*(fract(u*28)<.61))
        col=tint(col,1+.08*gauss((v-.842)/.016)-.13*gauss((v-.886)/.022))
    else:
        h=curve(v,[(0,788),(.04,777),(.162,709),(.38,612),(.51,560),(.66,493),(.76,455),(.86,416),(.95,390),(1,378)])
        val=.954+.163*L+.04*nz-.51*oc+.068*sin(t*12+v*1.02)+.061*cos(t*8+v*4.2)+.022*sin(t*19+v*7)
        bg=tint(rgb([244,188,121]),val*woven(u*1140,v*555))
        seam=ar-1.1
        bg=mix(bg,[95,44,25],.45*gauss(seam/.022))
        bg=mix(bg,[163,74,37],.8*gauss((seam-.062)/.012)*(fract(z/16)<.63))
        # Front panel. The shell strand crosses the shirt opening.
        a=curve(h,[(370,35),(415,41),(450,53),(490,58),(518,63),(560,73),(580,93),(600,115),(635,133),(668,147),(700,166)])
        k0=curve(h,[(380,302),(499,298),(563,289),(588,332),(664,390),(719,408)])
        sx=296+np.sign(x)*k0*d
        dx=abs(sx-296)
        front=sample(concept,296+np.sign(x)*np.minimum(dx,a),h)
        green=smooth(h,447,436)*smooth(front[:,0]-front[:,1],31,-1)
        front=mix(front,front*[.58,1.31,1.46],green)
        f=smooth(dx,a+3,a-6)*smooth(h,706,669)*smooth(h,378,390)
        front=tint(front,.992+.04*L-.21*oc+.02*sin(11*t+v))
        armscye=smooth(z,639,648)*smooth(ar,.64,.84)
        bg=mix(bg,shirt,np.maximum(armscye,smooth(z,693,722)))
        col=mix(bg,front,f)
        neck=smooth(z,730,764)*smooth(y,18,42)*smooth(X,44,34)
        col=mix(col,tint(rgb([242,147,99]),light*.90),neck)
        # A repeat of the wave embroidery, both ends meeting halfway between crests.
        q=fract(u*11-.17)
        bend=3*sin(2*pi*q)
        Y=709+(1-sat((v-.035)/.16))*64+bend
        border=sample(concept,212+q*80,np.clip(Y,713,770))
        hem=smooth(v,.203,.194)
        border=mix(border,[216,77,48],smooth(Y,720,713)*.87)
        col=mix(col,tint(border,val+.04),hem)
        col=tint(col,1-.36*smooth(v,.045,0))
    # A turned edge between the shirt and the pinafore.
    if panel:
        bib=647+72*smooth(ar,1.32,.73)
        near=gauss((z-bib-3)/10)*smooth(ar,.76,1.13)
        col=tint(col,1-.21*near)
        col=mix(col,[246,195,121],.92*gauss((z-bib)/3)*smooth(ar,.81,1.06))
    # Shoulder leather wraps from front to back, returning below the arm.
    dz=z-(514+67*(ar-1.57)**2)
    center=curve(z,[(510,1.57),(530,1.12),(565,.854),(605,.742),(658,.687),(709,.668),(748,.72)])
    q=(ar-center)*104
    q=q*(1-smooth(z,689,749))+(X-75)*smooth(z,689,749)
    q=q*(1-smooth(z,573,538))+dz*.86*smooth(z,573,538)
    f=smooth(z,486,498)*(1 if panel else smooth(z,648,705)*smooth(X,122,101))
    # a fine bevel, interrupted saddle stitches, darkened edges, stamped holes
    t=np.hypot(y,z-720)*.065+ar
    strap=tint(rgb([135,64,36]),.81+.19*L-.26*oc+.12*gauss(q/17)+.057*sin(q*1.9+z*.16))
    strap=mix(strap,[55,20,15],.82*smooth(abs(q),14,17.9))
    strap=mix(strap,[242,158,86],.46*gauss((q+14.8)/1.6))
    strap=mix(strap,[219,144,81],.84*gauss((abs(q)-11.4)/1.1)*(fract((z+.46*y)/11)<.56))
    strap=mix(strap,[53,21,10],smooth((q*q+(fract((z-600)/29)*29-14)**2),11,4)*smooth(z,561,588))
    buckle=sample(concept,239+q*.91,473-(z-632)*.83)
    strap=mix(strap,buckle,smooth(np.maximum(abs(q),abs(z-632)*.85),22,16)*smooth(y,0,41))
    col=tint(col,1-.32*gauss((q-15)/9)*f)
    # Hand-picked edge and running stitch around the hem
    if panel:
        col=mix(col,[255,208,135],.84*gauss((v-.179)/.0032)*(fract(u*83)<.64))
        col=tint(col,1-.09*gauss((v-.202)/.009))
    return mix(col,strap,smooth(abs(q),18+4*gauss((z-632)/20),16+4*gauss((z-632)/20))*f)
def wicker(k,x,y,z,u,v,light,L,oc):
    # weave a new repeat from natural warm reed swatches
    if k=='base':return tint(rgb([129,66,32]),.81+.085*sin(u*64)+.05*sin(v*32))
    d=abs(u-.5)*2
    row=v*12
    count=34
    ph=u*count+.48*np.floor(row)
    edge=fract(row)
    col=sample(concept,1216+fract(ph/2)*50,564+edge*15)
    shade=.91+.12*L-.37*oc+.11*sin(edge*pi)+.06*cos(ph*2*pi)
    alt=fract(ph)
    warp=sample(concept,1184+alt*16,563+edge*24)
    col=mix(col,warp,smooth(alt,.68,.77))
    col=tint(col,shade)
    # hanging tabs against the back and the plaited rolled rim
    q=fract(u*33-v*.69)
    lip=sample(concept,1311+q*26,473-(v-.797)*113)
    lip=tint(lip,.95+.09*L-.31*oc+.04*sin(q*6.28)-.23*smooth(v,.941,1))
    lip=tint(lip,1+.185*gauss((v-.915)/.038))
    col=mix(col,lip,smooth(v,.786,.803))
    X=1251+(u-.5)*1084
    Y=630-(v-.07)*212
    rear=sample(concept,X,np.minimum(Y,613))
    mask=smooth(d,.277,.22)*smooth(v,.08,.33)*smooth(Y,430,457)
    return mix(col,tint(rear,.97+.083*L-.21*oc),mask)
def glass(k,u,v,L,nz,oc):
    i=int(k[-1])
    phase=u+.035*i
    a=2*pi*phase
    shine=sat(.46+.34*L-.34*oc+.18*cos(a*3)+.07*sin(a*6)+.18*nz)
    c=mix([11,51,54] if i in [1,3] else [22,49,23],[47,196,183] if i in [1,3] else [124,180,44],shine)
    # the curled note seen through the bottle
    w=fract(phase*2+.23*v+.06)
    roll=smooth(abs(w-.5),.264,.206)*smooth(v,.2,.27)*smooth(v,.57,.518)
    letter=mix([108,75,27],[253,224,139],.66+.23*sin(w*12)+.11*L)
    letter=tint(letter,1-.16*gauss((v-.451-.04*w)/.017)-.18*gauss((w-.66)/.022))
    line=(v-.494-.023*sin(w*10))
    letter=mix(letter,[100,65,29],.66*gauss(line/.013))
    letter=mix(letter,[255,246,166],.83*gauss((line-.018)/.014))
    letter=mix(letter,[130,87,38],.65*gauss((v-.36)/.016))
    c=mix(c,letter,.88*roll)
    c=mix(c,[243,255,251],.23*gauss((w-.47)/.023)*gauss((v-.39)/.15))
    high=gauss((fract(phase*2-.07)-.5)/.063)*(.11+.62*gauss((v-.446)/.046)+.45*gauss((v-.69)/.08))
    c=mix(c,[255,255,228],high*1.7+.5*gauss((v-.785)/.015)+.2*gauss((v-.548)/.025))
    c=tint(c,1-.52*gauss((v-.723)/.023)-.63*smooth(v,.256,.04))
    c=mix(c,[84,40,21],smooth(v,.156,.112))
    cork=tint(rgb([189,117,57]),.86+.29*L+.08*sin(a*12)+.26*smooth(v,.91,.94))
    cork=tint(cork,1-.25*gauss((v-.914)/.015)+.1*sin(33*a+v*117))
    c=mix(c,[255,252,202],.6*gauss((v-.81)/.009)+.33*gauss((v-.45)/.019)*gauss((w-.364)/.095))
    c=tint(c,1-.38*gauss((v-.717)/.013)+.15*gauss((v-.763)/.028))
    glint=fract(u*2+(.055 if i%2 else .12))
    c=mix(c,[246,255,210],.63*gauss((glint-.3)/.04)*gauss((v-.55)/.19))
    return mix(c,cork,smooth(v,.813,.834))
