"""Layered colour and light painting in rest-space. All distances in mm."""
import numpy as np
from numpy import sin,cos,exp,pi,abs,sqrt,maximum as mx,minimum as mn,arctan2 as angle
def sat(x):return np.clip(x,0,1)
def smooth(x):
    x=sat(x)
    return x*x*(3-2*x)
def S(d,w=2):return smooth(.5+d/w)
def G(x):return exp(-x*x)
def dot(x,y,rx,ry):return G(x/rx)*G(y/ry)
def rgb(col):
    if isinstance(col,str):return np.array(list(bytes.fromhex(col)),dtype='f')
    return np.array(col,dtype='f')
def mix(c1,c2,t):return rgb(c1)+(rgb(c2)-rgb(c1))*sat(t)[...,None]
def tint(c,n):return rgb(c)+np.asarray(n)[...,None]
def shift(c,t,col):return rgb(c)+rgb(col)*np.asarray(t)[...,None]
def arr(c):return np.array(c).T
def stroked(q):
    return .54*sin(q)+.27*sin(q*2+.7)+.19*sin(q*4+1.3)
def paint(A,px,py,what):
    x,y,z,nx,ny,nz,ao,h=A.T
    n=sqrt(nx*nx+ny*ny+nz*nz);nx=nx/n;ny=ny/n;nz=nz/n
    a=abs(x);t=angle(x,-y);b=abs(t)
    rng=np.random.default_rng(321)
    noise=rng.normal(0,1,len(x)).astype('f')
    d=-.27*nx-.27*ny+.76*nz
    key=sat(.57+.56*d-.97*ao)
    glow=sat((d-.25)*1.4)
    def palette(dark,mid,light,k=key):
        return mix(mix(dark,mid,sat(k*1.73)),light,sat(k*2.18-1.18))
    skin=palette('863e39','de8456','ffbd7d')
    skin=shift(skin,ao,[-26,-24,-11])
    skin=tint(skin,glow**4*9)
    ivory=palette('a85841','f4c999','ffefcf')
    def towelling(u,p,dist):
        c=tint(ivory,4*sin(u*2)+5*noise+1.9*cos(p*3))
        return tint(c,-25*G(dist/4)+17*G((dist-6)/2.6)-11*G((dist-10)/1.9))
    if what=='head':
        # flushed cheeks and the warm plane underneath the eyebrows
        f=S(1.24-b,.22)
        c=skin
        c=shift(c,f*dot(a-96,z-1473,56,29),[28,-30,-22])
        c=shift(c,f*dot(a-87,z-1485,48,11),[20,17,10])
        c=shift(c,f*dot(a-64,z-1532,58,35),[-19,-31,-22])
        c=tint(c,11*f*dot(a-58,z-1546,34,9))
        c=shift(c,f*G((z-1577)/11),[-38,-43,-34])
        for u,v,r in [(94,1475,2.8),(116,1469,2.1),(106,1466,2.6),(103,1479,1.6)]:
            c=mix(c,'a6442b',f*.67*S(r-sqrt((a-u)**2+(z-v-.02*x)**2),2))
        # sideburns and nape
        foot=1406+66*G((b-1.64)/.55)+5*sin(13*t)+4*sin(20*t+1)
        side=1.105+.044*sin((z-1450)/27)-.23*S(z-1551,62)
        fuzz=S(b-side,.028)*S(z-foot,6)
        fringe=16*t+.045*(z-1452)+.75*sin(6*t+.018*z)
        streak=stroked(fringe*3)+.52*stroked(fringe*7)
        lob=cos(fringe)
        hair=tint(palette('200f1a','492527','8c4d32'),12*lob+6*streak+9*G((z-foot-32)/18)-13*G((z-foot)/12))
        c=tint(c,-25*G((z-foot)/14)*S(b-side,.12))
        c=mix(c,hair,fuzz)
        # Shaped beard, slightly scalloped edge, and carved tufts.
        line=1376+17*G(a/27)+101*(mn(1.2,a/159)**3.5)
        line+=1.5*sin(a*.23)+1*sin(.52*a)
        low=1331+mx(0,b-1.11)**2*134
        be=S(line-z,5)*S(z-low,6)*S(1.68-b,.31)
        q=x*.142+sin(x*.06+z*.047)*.54+np.sign(x)*(z-1400)*.039
        tuft=cos(q)+.38*cos(q*2+.5)
        threads=4*stroked(3*q)+2*stroked(7*q+sin(z*.06))
        beard=palette('210d16','4e2623','85432a')
        beard=tint(beard,8*tuft+threads+G((z-1374-a*.28-4*sin(q))/16)*(10+6*tuft)-13*G((z-1345)/13))
        c=shift(c,G((z-line)/14)*f,[1,-19,-14])
        be*=S(1.51-b+(z-1400)*.0025,.17)
        c=mix(c,beard,be)
        # upturned smile, rim, teeth, tongue and corner creases
        u=a/86
        top=1430+8*u*u
        bottom=1394+44*u**2.42
        edge=mn(top-z,z-bottom)
        c=shift(c,f*S(edge+4,13),[-24,-62,-43])
        c=mix(c,'ff9166',f*dot(a,z-bottom+4,44,4))
        mouth=mix('9d352b','300e19',S(edge+3,12)*.8+.2)
        mouth=mix(mouth,'fa6b5c',S(1401-z-u*u*14,3))
        teeth=mn(z-(1408+22*u**2.1),1436-z)
        white=mix('ce947d','fffae8',sat(.24+.92*G((z-1414-14*u**2)/11)-.55*u**3))
        white=tint(white,-14*(G((a-21)/1.6)+G((a-43)/1.6)+G((a-59)/1.9)))
        mouth=mix(mouth,white,S(teeth,2)*S(74-a,5))
        c=mix(c,mouth,f*S(edge,2.6))
        c=mix(c,'703025',f*dot(a-83,z-1435,8,6))
        # bright open eyes with a deep upper lash and reflected sky
        dx=(a-67)/42
        mid=1511+4.6*dx
        eye=sqrt(sat(1-dx*dx))
        up=mid+27*eye
        lo=mid-18*eye+4*dx*dx
        dist=mn(mn(up-z,z-lo),(1-abs(dx))*40)
        c=shift(c,f*S(dist+5,18),[-41,-55,-37])
        c=tint(c,15*f*S(1-abs(dx),.26)*G((z-lo+7)/4))
        c=mix(c,'a14b2d',.7*f*G((z-up-9)/2)*S(.98-abs(dx),.32))
        whites=mix('fef6e1','b87766',sat(.7*G((z-up)/8)+.55*abs(dx)**3))
        ex=(a-61)/22.4;ey=(z-1512)/23.4;r=sqrt(ex*ex+ey*ey)
        pupil=mix('351616','ef8926',sat(.32-.77*ey))
        pupil=tint(pupil,8*sin(25*angle(ex,ey))*r)
        pupil=mix('33131a',pupil,S(.88-r,.12))
        pupil=mix(pupil,'1a101b',S(.621-r,.08))
        pupil=mix(pupil,'96789a',.42*dot(ex,ey-.43,.68,.33))
        lights=sqrt(((x-np.sign(x)*61+7)/5.8)**2+((z-1521)/5.9)**2)
        pupil=mix(pupil,'fffef7',S(1-lights,.27))
        pupil=mix(pupil,'fff3c1',S(3-sqrt((x-np.sign(x)*61-8)**2+(z-1503)**2),2))
        whites=mix(whites,pupil,S(1-r,.09))
        c=mix(c,whites,S(dist,2)*f)
        line=S(3.5+1.1*dx-abs(z-up-1),1.9)*S(1.01-abs(dx),.05)
        line=mx(line,S(1.5-abs(z-lo),1.5)*S(.99-abs(dx),.08)*(.58+.3*dx))
        c=mix(c,'2d1217',line*f)
        # plush eyebrows
        v=(a-67)/47
        brow=1555+11*(1-v*v)-1.2*v+2.1*x/100
        thick=(10-4*v)*sqrt(sat(1-v**6))
        mask=mn(thick-abs(z-brow),47*(1-abs(v)))
        c=tint(c,-34*S(mask+4,9)*f)
        c=mix(c,tint('40201d',G((z-brow-4)/4)*24+3*cos(a*.69-z*.42)),S(mask,2.4)*f)
        # curled, swept moustache
        v=a/106
        hmid=1439+7*G((a-32)/25)-3*G((a-76)/24)+19*mn(1.2,v)**11
        width=(11+4*sin(v*pi)-4*G(a/9))*sqrt(sat(1-v**7))
        edge=mn(width-abs(z-hmid),106-a)
        c=tint(c,-33*S(edge+4,12)*f)
        moust=tint('381817',G((z-hmid-3)/7)*(29+8*cos(v*6))+3.5*sin(z*1.24+v*9-sin(v*5)*5))
        c=mix(c,moust,S(edge,2.2)*f)
        # nose, nostril wings and painted specular accents
        cover=dot(a,z-1472,39,20)*f
        c=shift(c,cover,[29,-20,-12])
        c=shift(c,f*G((a-26)/8)*G((z-1461-a*.065)/3.4),[-99,-78,-50])
        c=tint(c,f*dot(a,z-1457-.1*a,19,3)*-33)
        c=mix(c,'ffdfab',.92*f*dot(x+6,z-1481,10,4.3))
        c=tint(c,23*f*dot(a-27,z-1473,6,4))
        # elastic headband and hair swept into large ridged waves
        band=towelling(t*181,z,mn((h-15.56)*35,(17.68-h)*35))
        band=tint(band,-34*G((h-17.65)/.32))
        c=mix(c,band,S(h-15.55,.13))
        crown=(h-17.6)/6.4
        w=t+.91*crown**2-.11*sin(crown*pi*2)
        q=8*w+.6*sin(3*w)+.6
        split=sin(q)
        fibers=stroked(q*3+.4*sin(q))+.5*stroked(q*6+.2*sin(5*t))
        sh=G((crown-.48-.13*sin(3*w)-.05*sin(q))/ .17)
        locks=palette('25111a','492424','84422c')
        locks=tint(locks,split*15-13*G((split+1)/.22)+11*sh+sh*12*split+fibers*6-17*G(crown/.14))
        lockedge=17.94+.22*sin(t*8+.63)-1.25*G((t+.48)/.32)
        kc=crown-.09*sin(4*t)
        valley=G((split+1)/.27)
        shine=G((kc-.53+.065*cos(q))/ .117)
        locks=shift(locks,shine*(1-valley),[31,19,11])
        locks=tint(locks,(7*stroked(q*2)+5*stroked(q*4))*G((crown-.58)/.46)-14*valley-10*G((h-lockedge)/.63))
        c=tint(c,-29*G((h-lockedge+.06)/.25))
        c=mix(c,locks,S(h-lockedge,.16))
        return c
    if what=='ear':
        r=sqrt(((a-204-5*(z-1483)/48)/23)**2+((z-1483)/48)**2)
        c=shift(skin,G((z-1480)/48),[16,-12,-9])
        c=shift(c,S(-y-11,12)*G(r/.69),[-91,-73,-37])
        c=tint(c,S(-y-15,11)*G((r-.78)/.17)*27)
        c=tint(c,S(-y-13,8)*dot(a-198,z-1471,9,14)*39)
        c=shift(c,S(-y-9,7)*G((z-1498+.14*(a-202))/7)*G((a-202)/17),[-19,-14,-6])
        c=tint(c,27*dot(a-198,z-1478,8,10)*S(-y,11))
        c=mix(c,'51282a',S(181-a,13))
        c=tint(c,30*dot(a-195,z-1475,8,16)*S(-y,15))
        return c
    if what in ('body','arm'):
        # curved neck opening and narrow ivory piping at the armholes
        collar=1253-49*S(-y,54)
        radius=np.where(y<0,111,70)
        neck=(sqrt((a/100)**2+((z-collar-radius)/radius)**2)-1)*mn(100,radius)
        neck=neck*(1-S(z-1295,20))+(a-101)*(S(z-1295,20))
        neck=mn(neck,1310-z+.30*mx(0,a-100))
        side=a-146+.032*(z-1200)+.033*(abs(y)-80)-mx(0,1172-z)**2*.016
        if what=='arm':
            side=mx(side,h*38-14)
        margin=mn(neck,-side)
        frontal=abs(cos(t))
        # Shapes of clavicles and tendon insertions
        c=skin
        c=shift(c,dot(a-52,z-1259-a*.18,61,10)*S(-y,36),[-13,-23,-16])
        c=tint(c,10*dot(a-54,z-1248-a*.16,55,8)*S(-y,34))
        c=tint(c,-24*G((margin+4)/7))
        if what=='arm':
            # cast shadows and warm light on deltoid, biceps and elbow
            u=angle(a-250,-y)
            c=shift(c,G((z-1127+22*cos(2*u))/19)*sat(sin(u)+.15),[-16,-23,-15])
            c=tint(c,16*dot(a-256,z-1204,59,54))
            c=tint(c,17*G((z-1064)/47)*G((u+.12)/.57))
            c=tint(c,15*G((z-926)/60)*G((u-.67)/.48))
            c=shift(c,G((z-981)/37),[0,-15,-8])
            c=tint(c,-11*G((z-982-5*sin(u*4))/6)*G(u/.8))
            c=tint(c,-22*G((z-740)/14)-17*G((z-798)/14))
            c=tint(c,6*G((z-900)/62)*sin(4*u+.025*z))
            dist=mn((h-10.42)*35,(12.57-h)*35)
            c=mix(c,towelling(angle(a-302,-y)*49,z,dist),S(dist,3.4))
        # Weight of fabric stretched across chest, gathering above hip
        cloth=palette('902031','ec4832','ff8048')
        creases=np.zeros(len(a))
        def fold(u,v,span,depth,strength):
            return strength*(G((v-13)/depth)*.74-G(v/depth))*G(u/span)
        sign=np.where(y<0,1,-1)
        creases+=fold(a-139,z-1137-(a-130)*1.2,48,8,21)
        creases+=fold(a-110,z-1075+.16*a,73,14,13)
        creases+=fold(a-126,z-1034+.41*(a-72),88,10,22)
        creases+=fold(x*sign+95,z-978+.42*(x*sign+70),84,14,25)
        creases+=fold(x*sign-106,z-971-.37*(x*sign-78),96,12,25)
        creases+=fold(x*sign+14,z-935+.31*x*sign+sin(t*3)*6,123,12,24)
        creases+=fold(x*sign+130,z-911-.21*x*sign,72,11,24)
        creases+=fold(a-134,z-906+.16*(a-125),88,9,18)
        creases*=.4+.6*frontal
        creases+=6*cos(t*12)*G((z-919)/65)+noise*1.35
        cloth=tint(cloth,creases)
        cloth=tint(cloth,14*dot(a-83,z-1137,75,58)*frontal-13*G(x/29)*G((z-1168)/52))
        # hand-set woven bands, piping and shadow at raised edges
        hem=z-886-4*cos(t*2)-4*sin(3*t+.8)
        stripe=24-abs(z-1054-7*cos(2*t))
        rim=mx(mx(stripe,-hem),14-margin)
        cloth=tint(cloth,-31*G((rim+2)/6))
        binding=tint(ivory,creases*.38+15*G((rim-3)/3.8)-14*G(rim/1.9))
        cloth=mix(cloth,binding,S(rim,2.6))
        # team badge on the back - a sun and two lines of surf
        d=z-1177
        sun=mn(30-sqrt(x*x+d*d),d-2.5*sin(x*.126))
        sea=mn(3.8-abs(d+10-3*sin(x*.126)),41-a)
        surf=mn(3.6-abs(d+21-3*sin(x*.126)),34-a)
        cloth=mix(cloth,tint(ivory,5),S(mx(sun,mx(sea,surf)),2.7)*S(y,15))
        return mix(c,cloth,S(margin,2.7))
    if what in ('leg','shorts'):
        q=angle(a-116,-y)
        # continuous board shorts print in cylindrical coordinates
        shadow=G((z-845-4*cos(t*2)-4*sin(3*t+.8))/21)
        k=key-.36*shadow-.16*G(a/27)
        pant=palette('410e27','8d1c36','c1424a',k)
        folds=G((z-754)/71)*(7*sin(10*t+.025*z)+5*sin(17*t-.01*z))
        folds+=10*cos(5*q+.012*z)*G((z-588)/93)
        folds+=5*G((q-.17)/.34)*G((z-595)/77)
        for h0,sl,ctr,w,st in [(788,-.37,127,75,18),(774,-.35,135,63,11),(703,.48,59,58,22),(689,-.8,42,45,15)]:
            u=z-h0-sl*(a-ctr)-7*cos(q*2)
            folds+=st*(.83*G((u-11)/10)-G(u/10))*G((a-ctr)/w)*abs(cos(q))
        folds+=noise*1.3
        fly=G(a/4)-G((a-6)/2.6)*.64
        folds-=27*fly
        folds-=16*G((a-16)/2)*S(-y,50)*S(z-768,11)
        pant=tint(pant,folds)
        seams=G((q-1.57)/.026)-.65*G((q-1.62)/.022)
        pant=tint(pant,-20*seams*S(770-z,44))
        # two rolling waves
        hem=520-4*sin(q)-4*cos(2*q+.7)
        height=z-hem
        wave=height-41-20*cos(2*q+1.25)+4*cos(4*q+2.1)
        swirl=sat(.5+.5*cos(q+.6))
        lower=(3+6*swirl)-abs(wave+17-8*sin(q*3))
        upper=(4+8*swirl)-abs(wave-10)
        coral=tint(palette('a8333c','fa674c','ff9970'),folds*.61)
        # plumeria-red gradient and a single hibiscus, wrapping the left leg
        u=(q-.55)*106
        v=z-657
        rad=sqrt(u*u+v*v)
        phi=angle(u,v)-.21
        angle5=5*phi+.31*sin(rad/26)
        petal=60-12*sin(angle5*.5)**6-9*abs(sin(angle5*.5))**20-3*cos(angle5*2)-rad
        petal=mn(petal,rad*(1+cos(angle5))+(rad-23)*.37)
        veins=mx(G((cos(2.5*phi+.12))/ .17),.6*G((sin(5*phi-.5))/.19))
        flower=shift(coral,veins*G(rad/27)+.52*G(rad/20),[-93,-68,-23])
        pant=mix(pant,flower,S(petal,2.2)*S(x,10))
        stem=mn(2.6-abs(u-5+.27*v+.0025*v*v),mn(v-4,65-v))
        for i,j in [(-23,69),(-16,77),(-29,61),(-11,65)]:
            stem=mx(stem,4.5-sqrt((u-i)**2+(v-j)**2))
        pant=mix(pant,tint(coral,23),S(stem,2.5)*S(x,10))
        # curling break on the front of the flowered thigh
        sx=(q+.15)*105
        sy=height-73
        crest=mn(34-sqrt(sx*sx+sy*sy),sqrt((sx-13)**2+(sy+3)**2)-23)
        crest=mn(crest,15-sx)
        upper=mx(upper,mn(crest,x))
        pant=mix(pant,coral,S(mx(upper,lower),2.3)*S(height,10))
        pant=tint(pant,-18*G((height-14)/2.2)+10*G((height-17)/2.7)-13*G(height/6))
        if what=='shorts':return pant
        # Barefoot. Warm knees, light on the shins, ankle and instep
        c=shift(skin,G((z-416)/47),[8,-12,-10])
        c=tint(c,13*G((z-429)/23)*G(q/.78))
        c=tint(c,-12*G((z-393-7*cos(q*3))/9)*G(q/.77))
        c=tint(c,-14*G((z-410-9*cos(q*3))/7)*G((pi-abs(q))/.9))
        c=tint(c,15*G((z-265)/83)*G((q-.17)/.48))
        c=tint(c,11*G((z-325)/56)*G((abs(q)-2.26)/.55)-13*G((z-262)/93)*G((q+1.02)/.34))
        c=tint(c,-12*G((z-258+16*sin(q*2))/35)*G((pi-abs(q))/.96))
        c=tint(c,16*G((z-94)/16)*G((abs(q)-1.35)/.37))
        c=tint(c,-35*G((z-514)/31))
        c=shift(c,G((z-66)/46),[5,-10,-7])
        c=tint(c,-21*G((z-15)/10))
        # toe clefts, joints and nails
        toe=a-146
        for i,v0 in enumerate([-31,-4,19,39]):
            l=y+136-i*3+6*sin(toe*.06)
            w=toe-v0+.12*l
            c=tint(c,(-52*G(w/3.4)+13*G((w-6)/4.8))*S(-l,17)*S(z-13,12))
        for i,(dx,sz) in enumerate([(-47,11),(-17,8),(7,7),(29,6),(48,4)]):
            dy=y+165-i*4
            c=mix(c,'ffcc9a',.6*S(1-sqrt(((toe-dx)/sz)**2+(dy/7)**2),.7)*S(nz-.2,.5))
            c=tint(c,14*dot(toe-dx,dy-22,8,8))
        return mix(c,pant,S(4.86-h,.18)*S(z-460,12))
    if what=='hand':
        c=shift(skin,G((z-603)/55),[3,-16,-12])
        c=tint(c,-17*G((z-621)/10)-8*G((z-586)/4))
        across=(a-313)*.375+(y+6)*.927
        for i in range(4):
            d=(across-(i-1.5)*30.5)
            c=tint(c,G(d/9)*G((z-633)/9)*21-11*G((abs(d)-12)/4)*G((z-623)/17))
            c=mix(c,'f8a478',.72*S(1-sqrt((d/7.8)**2+((z-570-[4,0,6,18][i])/9)**2),.6)*S(nx*np.sign(x)-.51,.4))
        return c

    return skin
def atlas():
    d=np.load('tmp/geo.npz')
    mask=d['mask']
    y,x=np.where(mask)
    A=d['attrs']
    pix=np.zeros((len(x),3),dtype=np.float32)
    for name,m in [('head',(y<338)|((y>=932)&(x>=942))),('ear',(y>=932)&(x>=600)&(x<840)),
        ('body',(y>=338)&(y<666)&(x<530)),('arm',(y>=338)&(y<666)&(x>=530)),
        ('shorts',(y>=666)&(y<753)&(x>=600)),('leg',((y>=666)&(x<600))|((y>=932)&(x>=840)&(x<942))),
        ('hand',(y>=753)&(y<932)&(x>=600))]:
        pix[m]=paint(A[m],x[m],y[m],name)
    out=np.zeros((1024,1024,3),dtype='f')
    out[mask]=np.clip(pix,0,255)/255
    # flood the gutters for mipmaps
    for step in range(18):
        new=mask.copy()
        for off in ((1,0),(0,1),(-1,0),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            add=np.roll(mask,off,(0,1))&~new
            out[add]=np.roll(out,off,(0,1))[add]
            new|=add
        mask=new
    return out
