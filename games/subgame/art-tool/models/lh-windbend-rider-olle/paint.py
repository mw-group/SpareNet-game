"""UV-space pigment passes. All coordinates of projected strokes in mm or local chart units."""
import bpy, numpy as np, math, os
from mathutils import Vector
from form import V,F,S
import build
from math import pi,cos,sin
def unit(a):return a/np.maximum(1e-6,np.linalg.norm(a,axis=1,keepdims=True))
def bake(tr,box):
    C=build.coords
    P=np.array([f[1] for f in F]);A,B,D=C[P].transpose(1,0,2)
    fn=unit(np.cross(B-A,D-A))
    vn=np.zeros_like(C)
    for k in range(3):
        x,y,z=C[P[:,[k,(k+1)%3,(k+2)%3]]].transpose(1,0,2)
        np.add.at(vn,P[:,k],fn*np.arccos(np.clip((unit(y-x)*unit(z-x)).sum(axis=1,keepdims=True),-1,1)))
    vn=unit(vn)
    # bent light and ambient occlusion by short hemisphere probes
    ao=np.zeros(len(C))
    i=np.arange(80);z=(i+.5)/40-1;r=np.sqrt(1-z*z)
    probes=np.stack((r*np.cos(2.39996*i),r*np.sin(2.39996*i),z),axis=1)
    for j,n in enumerate(vn):
        for d in probes:
            a=n@d
            if a<.02:continue
            hit=tr.ray_cast(Vector(C[j]+2.5*n),Vector(d),169)[3]
            if hit is not None:ao[j]+=a*(1-hit/169)**1.25/20
    data=np.column_stack((C,vn,ao))
    tex=np.zeros((1024,1024,3),np.float32)
    mask=np.zeros((1024,1024),bool)
    for key,(x,y,w,h,t) in box.items():
        # twofold supersampling
        m=np.zeros((h*2,w*2,10),np.float32)
        for j,(k,f,us) in enumerate(F):
            if k!=key:continue
            a,b,c=[(np.array(build.uv(box,k,u))-[x,y])*2 for u in us]
            ix,iy=np.maximum(np.floor(np.minimum(a,np.minimum(b,c))).astype(int),0)
            ex,ey=np.minimum(np.ceil(np.maximum(a,np.maximum(b,c))).astype(int),[w*2,h*2])
            yy,xx=np.mgrid[iy:ey,ix:ex].astype(float)
            det=np.linalg.det(np.stack((b-a,c-a)))
            if abs(det)<1.e-6:print('zero UV',k);continue
            xx+=.5-a[0];yy+=.5-a[1]
            v=(xx*(c-a)[1]-yy*(c-a)[0])/det
            q=(yy*(b-a)[0]-xx*(b-a)[1])/det
            u=1-v-q
            ok=np.minimum(u,np.minimum(v,q))>=-1e-5
            m[iy:ey,ix:ex][ok]=np.stack([u[ok],v[ok],q[ok]],1)@np.column_stack((data[f],us,np.ones(3)))
        ok=m[:,:,9]>.5
        img=np.zeros((h*2,w*2,3),np.float32)
        img[ok]=shade(key[0],m[ok])
        count=ok.reshape(h,2,w,2).sum((1,3))
        img=img.reshape(h,2,w,2,3).sum((1,3))/np.maximum(count[:,:,None],1)
        mask[y:y+h,x:x+w]=count>0
        tex[y:y+h,x:x+w]=img
    for _ in range(9):
        b=mask.copy()
        for d in [(0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,1),(1,-1),(-1,-1)]:
            g=np.roll(b,d,(0,1))&~mask
            tex[g]=np.roll(tex,d,(0,1))[g];mask|=g
    tex[~mask]=[26,45,52]
    print('paint area',sum((tex[:,:,0]!=26).ravel())/1024**2)
    im=bpy.data.images.new('Olle paint',1024,1024,alpha=False)
    im.pixels.foreach_set(np.dstack((np.clip(tex/255,0,1),np.ones((1024,1024)))).astype('f').ravel())
    im.filepath_raw=os.path.abspath('tmp/olle.jpg')
    im.file_format='JPEG'
    sc=bpy.context.scene
    sc.render.image_settings.quality=98
    im.save(quality=98)
    return bpy.data.images.load(im.filepath_raw)
def clip(x):return np.clip(x,0,1)
def G(x):return np.exp(-np.minimum(x*x,100))
def c(v):
    if isinstance(v,str):return np.array(list(bytes.fromhex(v)),np.float32)
    return np.asarray(v,dtype=np.float32)
def mix(a,b,f):return c(a)+(c(b)-c(a))*clip(f)[...,None]
def dist(x,y,x0,y0,rx,ry):return np.hypot((x-x0)/rx,(y-y0)/ry)
def poly(x,y,pts):
    inside=np.zeros(len(x),bool);best=1e8
    for (a,b),(u,v) in zip(pts,pts[1:]+pts[:1]):
        dx=u-a;dy=v-b
        if abs(dy)>1e-9:inside^=((b>y)!=(v>y))&(x<a+dx*(y-b)/dy)
        t=clip(((x-a)*dx+(y-b)*dy)/max(dx*dx+dy*dy,1e-8))
        best=np.minimum(best,(x-a-t*dx)**2+(y-b-t*dy)**2)
    return np.where(inside,-1,1)*np.sqrt(best)
def shade(name,ar):
    X,Y,Z=ar[:,:3].T
    nx,ny,nz=unit(ar[:,3:6]).T
    occ,u,v=ar[:,6:9].T
    x=abs(X);y=Y;z=Z
    a=abs(u-.5);b=.5-a
    white='fff0ce';bone='fbe6be';green='2aba58';pine='08764b';mint='a5f456';dark='152631';ink='10192a';grey='415261';silver='b1bcc6';orange='ff5b16';gold='ffb82b'
    col=np.zeros((len(u),3),np.float32)+c(dark)
    def fill(color,alpha=1):
        nonlocal col
        col=mix(col,color,np.asarray(alpha))
    def add(color,f):
        nonlocal col
        col+=c(color)*np.asarray(f)[...,None]
    def deco(d,color,feather=.002):
        fill(color,.5-d/feather)
    def rim(d,color,width=.009,shadow=ink,ratio=.67):
        # bevel and keyline
        fill(shadow,ratio*G((d-.2*width)/(width*1.6)))
        deco(d,color,width*.33)
        fill('ffffcc',.65*G((d+.69*width)/(.41*width)))
    def line(d,t,k=ink):
        fill(k,G(d/t))
    def seam(d,t=.003):
        fill('6d4333',.66*G(d/t))
        fill('fffddf',.8*G((d-t*1.5)/(.76*t)))
    def oval(A,B,x0,y0,rx,ry):return dist(A,B,x0,y0,rx,ry)
    def gloss(d,w=.01,i=1):
        add([81,86,76],i*G(d/w))
    def dot(A,B,x0,y0,rx,ry,h):
        fill(h,clip(1.5-oval(A,B,x0,y0,rx,ry)*1.37))
    def rivet(A,B,t):
        d=np.hypot(A,B)/t
        deco(d-1,ink,.12);deco(d-.83,silver,.14);deco(d-.61,grey,.12);deco(d-.38,ink,.13)
        add([60,62,56],G((d-.74)/.17)*clip(B/t))
    if name=='face':
        # portrait: warm flush, reflected light on jaw, peach nose, blue-grey lid shadow
        fill('ffb475')
        add([12,26,27],G((x-29)/44)*G((z-1513)/63))
        add([-8,-26,-29],(x/97)**2)
        fill('e74625',.57*G((x-58)/26)*G((z-1515)/13))
        fill('fa6430',.72*G(x/14)*G((z-1509)/9))
        fill('812b14',.43*G(x/13)*G((z-1500)/3))
        dot(x,z,0,1514,5,2.4,'ffeac2')
        dot(x,z,9,1503,3,1.9,'ad401b')
        add([18,18,8],G((z-1468)/6)*G(x/20))
        for xx,zz,r in [(37,1514,1.4),(48,1512,2),(55,1518,1.3),(63,1510,1.5),(69,1515,2),(53,1507,1.35),(31,1519,1),(25,1512,1.1),(39,1509,1),(72,1520,1.2)]:
            dot(x,z,xx,zz+np.sign(X)*sin(xx)*2,r,r,'ad451d')
        # tilted almond whites, painted lashes and copper irises
        dz=z-1536-.112*(x-43)
        t=(x-44)/25
        fill('9d4125',.58*G(t*.88)*G((dz-10)/16))
        fill('8b3321',.55*G((dz-14+7*t*t)/2)*G(t))
        upper=12.7-9*t*t-2.6*t**4
        lower=-10.9+9.5*t*t
        deco(np.maximum(lower-dz-1,dz-upper-3),'672518',.8)
        mask=clip(.65+np.minimum(dz-lower,upper-dz))
        fill(mix('fff6e1','cd9f91',clip((dz-1)/13)),mask)
        r=oval(x,z,41,1537,13.6,14.9)
        fill('341216',mask*clip(11-r*10))
        fill(mix('ffad26','71200e',clip(.52+dz/14)),mask*clip(9-r*10))
        fill('230f17',mask*clip(7-r*11))
        dot(X,z,36,1543,4.4,4.4,'ffffff');dot(X,z,-46,1543,4.4,4.4,'ffffff')
        dot(x,z,46,1529,1.9,1.5,'fff6bb')
        deco(poly(x,dz,[(16,-1),(21,6),(31,13),(43,16),(54,16),(65,12),(74,10),(68,-1),(65,5),(52,11),(40,12),(28,8)]),'381318',1)
        # brows
        brow=poly(x,z+np.sign(X)*1.6,[(12,1563),(18,1557),(28,1558),(55,1572),(72,1571),(76,1567),(66,1579),(54,1580),(28,1568)])
        fill('752011',.58*G((brow-1)/3))
        deco(brow,'552013',1.2);deco(brow+2,'8f310e',1)
        # asymmetric toothy smirk
        h=z-1485-6*(x/37)**2-X*.054
        d=np.maximum(h-1,-h-9.5+.007*x*x)
        fill('d6633d',G((h+11)/4)*G(x/31))
        deco(d,'711f18',1.2)
        deco(np.maximum(h+1,-h-6+.0059*x*x),'fffde8',1)
        dot(x,h,36,1,3.6,2.4,'8a2816')
        # hair shadow and shaded jaw corners
        h=1566+8*np.sin(.082*X)+.11*X
        fill('a53a1e',.39*clip((z-h+9)/27))
        rim(np.maximum(1584+6*np.sin(X*.096)-z,x-95),'77290d',2)
        deco(np.maximum(1589+5*np.sin(X*.096)-z,x-95),'541a0d',1.6)
        fill('c65129',.54*G((x-74)/31)*G((z-1481)/18))
        d=x-69-.81*(z-1489)+.003*(z-1482)**2
        fill('a34b2b',.48*clip((d+10)/14))
        deco(d*-1-1,'1b2933',2)
        line(d,2,'362327')
        add([-61,-81,-63],.62*clip((z-1554)/39)+.42*clip((x-68)/19)+.35*G((z-1460)/11))
        return col*(1-.18*occ[:,None])
    spec=.28;ao=.53;shade=1
    if name in ('helmet','helmetTop'):
        fill(mix('009055','4ecc41',clip((z-1452)/260)))
        # cream pinstripes follow the contour of the crown
        line(x-24,4,pine)
        d=x-38-(y+360)*.113
        rim(abs(d)-10,white,2,pine)
        if name=='helmet':
            # scallop and swept graphic by ear
            d=z-(1618-.105*(y+294)-.002*(y+187)**2)
            wing=np.maximum.reduce([d-19,-d-15+(y+299)*.116,-y-299,y+72])
            deco(wing,white,2)
            deco(np.maximum(wing+10,abs(d-4)-1.7),gold,1)
            # pivot and grille 
            vent=oval(y,z+.4*(y+211),-211,1542,32,23)
            rim(vent-1,pine,.11)
            deco(vent-.74,dark,.06);deco(vent-.52,'027351',.06)
            rivet(y+211,z-1542,10)
            for i in [0,1]:
                d=poly(y,z-15*i,[(-156,1523),(-78,1550),(-96,1533),(-146,1518)])
                rim(d,ink,2,pine)
            # rear intake chevrons
            for i in [0,1]:
                vent=poly(x,z-18*i,[(38,1517),(108,1533),(90,1518),(49,1510)])
                rim(np.maximum(vent,-110-y),dark,2,pine)
            d=poly(x,z,[(67,1633),(75,1655),(104,1662),(91,1639)])
            rim(np.maximum(d,y+284),dark,2,pine)
            low=1401+.248*(y+372)
            d=z-low
            deco(d+3,ink,1.8)
            deco(abs(d-1)-3,white,1)
            deco(abs(d-8)-2,orange,1)
            vent=poly(x,z,[(10,1433),(19,1443),(29,1440),(19,1414),(13,1414)])
            rim(np.maximum(vent,y+330),dark,2)
            if len(z):
                # dark bead around visor opening in chart coordinates
                d=np.maximum(b-.1875,np.maximum(.25-v,v-.625))
                fill('00533d',.88*G(d/.008))
                gloss(d-.014,.004)
        # Rear recessed shield 
            g=np.maximum(poly(x,z,[(-32,1550),(0,1535),(32,1550),(27,1577),(-27,1577)]),-y-90)
            rim(g,'0e473a',2)
            deco(np.maximum(g+5,abs(z-1553-x*.39)-4),white,1)
            deco(np.maximum(g+6,abs(z-1564-x*.39)-4),orange,1)
            highlight=z-1650+.0045*x*x
            gloss(highlight,3,.81*clip((y+120)/32))
        spec=1.28
    elif name=='neck':
        fill(dark)
        for i in [.18,.51,.8]:gloss(v-i-.08*np.cos(u*23),.04,.31)
    elif name in ('lining','pads'):
        fill(dark if name=='pads' else ink)
        if name=='lining':fill('2e4140',clip((v-.18)*3));gloss(v-.39,.035,.45)
        else:gloss(np.sin(25*pi*u)+v*.18,.24,.11)
        if name=='pads':fill('461b11',clip((z-1584)/8))
        ao=.32
    elif name in ('hair','crest','copper'):
        if name=='hair':
            fill(mix('681916','df5114',G((v-.4)/.36)))
            add([51,48,9],G((v-.41-.09*np.sin(u*17))/.071))
            add([-64,-29,-8],G(np.sin(u*3*pi+v*2.3)/.25))
            add([48,31,14],G(np.sin(u*3*pi+v*2.3+.47)/.22))
            ao=.31
        else:
            fill(mix('b52510','ff6714',1-abs(u-.5)*1.75))
            if name=='crest':
                line(a-.39,.03,'ba260d');line(a-.27,.015,'ffb02a');line(a,.046,'ffb22c')
                for t in [.29,.51,.73]:
                    d=v-t+a*.31
                    line(d,.02,'ac250b');gloss(d-.04,.011,.66)
        spec=.74
    elif name in ('suit','legs','arms'):
        fill(white)
        # suede underside and knitted flex panels, orange piping
        def clothfold(mid,amp,center,width,slant,spread):
            d=(v-mid-slant*(u-center)-.003*np.sin(u*69))/spread
            w=G((u-center)/width)
            add([-71,-58,-45],amp*w*G(d))
            add([30,34,33],amp*w*G(d-1.29))
        def plate(d):
            fill(ink,.68*G((d-.035)/.085))
            deco(d,pine,.033);deco(d+.07,'004b3b',.029)
            deco(d+.132,'17884a',.035)
            fill('42c843',.9*clip(-d-.14))
            gloss(d+.165,.023,.63)
            gloss(d+.27,.055,.18)
        if name=='suit':
            # small of back
            seam(v-.14-.23*a,.003)
            q=abs(a-.25)
            d=q-.066-.019*np.sin(v*9)
            rim(d,'18413b',.006)
            deco(abs(d-.013)-.006,orange,.002)
            # waist band and shoulder piping
            g=v-.212+.027*np.cos(a*12.56)
            rim(abs(g)-.046,'e3ba87',.009,'61392b')
            deco(abs(g)-.033,white,.006)
            seam(abs(g)-.028,.0028)
            rim(np.maximum(abs(g)-.036,a-.074),pine,.006)
            deco(np.maximum(abs(g)-.019,a-.061),green,.008)
            seam(v-.92+.145*np.sin(2*pi*u)**2,.003)
            seam(a-.146+.09*clip(.25-v),.003)
            for t in [.36,.398,.45,.5]:
                for sg in [-1,1]:clothfold(t,.6,.5+sg*.118,.061,sg*(.63-.3*math.cos(80*t)),.014)
            # winged seed insignia
            X1=x/150;Y1=(v-.467)/.217
            d=poly(X1,Y1,[(0,-.57),(.054,-.08),(.23,.26),(.19,.51),(0,.93),(0,.64),(.105,.39),(.055,.19),(0,.13)])
            deco(d,'096543',.019)
            for pts in [[(.05,.04),(.37,.45),(.92,.67),(.83,.46),(.63,.31),(.34,.24),(.24,.11),(.63,.22),(.79,.24),(.65,.07),(.49,.01),(.25,.013),(.18,-.06),(.49,-.05),(.57,-.016),(.48,-.15),(.36,-.18),(.16,-.13),(.08,-.25)]]:
                d=poly(X1,Y1,pts)
                rim(np.maximum(d,(a-.191)*10),'088043',.015,'8b6336')
            deco(poly(X1,Y1,[(0,-.94),(.053,-.54),(0,-.31),(-.053,-.54)]),orange,.03)
            # integral green aero hump
            d=np.maximum(a-.103+.095*((v-.72)/.25)**2,.61-v-clip(.1-a))
            rim(d,pine,.008)
            deco(d+.013,'209844',.004)
            deco(np.maximum(d+.021,abs(a-.044-.125*(v-.76))-.009),white,.005)
            deco(np.maximum(d+.024,a-.012),orange,.005)
            # front zip and collar
            d=v-.64-b*1.4
            deco(np.maximum(abs(d)-.054,b-.161),pine,.004)
            deco(np.maximum(abs(d+.066)-.009,b-.163),orange,.004)
            deco(b-.009,ink,.003);line(b-.012,.003,orange)
            rim(v*.0+.934-v,dark,.009)
            line(v-.947,.006,orange)
        if name=='arms':
            # elbows compress on inside of arm 
            d=np.minimum(abs(u-.93),abs(u+.07))-.11
            rim(np.maximum(d,np.maximum(.14-v,v-.674)),dark,.01)
            for t in [.304,.335,.446,.47,.511,.545,.595,.63]:
                clothfold(t,.85,.79,.185,.16+.19*math.sin(t*100),.012)
                clothfold(t,.56,.229,.119,-.16-.14*math.cos(t*100),.012)
            seam(u-.65,.004)
            d=poly(u,v,[(.303,.285),(.56,.276),(.519,.316),(.466,.32),(.431,.437),(.386,.453),(.408,.32),(.32,.321)])
            deco(d,orange,.004)
            d=oval(u,v,.449,.137,.215,.153)
            plate(d-1)
            gloss(d-.35,.13,.36)
            q=oval(u,v,.549,.56,.152,.10)
            rim(q-1,dark,.055);deco(q-.78,grey,.07)
            d=oval(u,v,.411,.793,.268,.199)
            plate(np.maximum(d-1,.696*(v-.89)/.09))
            deco(np.maximum(d-.85,abs(u-.356+.32*(v-.73))-.022),white,.005)
            rim(abs(v-.916)-.052,ink,.008)
            deco(abs(v-.916)-.035,pine,.005)
            deco(abs(v-.933)-.012,orange,.004)
            deco(b-.029,'243741',.004)
            seam(u-.74,.002)
            rim(oval(u,v,.681,.74,.116,.147)-1,pine,.06)
            deco(oval(u,v,.681,.741,.088,.135)-1,'148b42',.064)
            deco(np.maximum(abs(v-.809-.36*(u-.64))-.011,abs(u-.685)-.072),white,.006)
            deco(poly(u,v,[(.634,.278),(.746,.314),(.739,.349),(.64,.302)]),orange,.003)
        if name=='legs':
            d=abs(u-.664-.036*np.sin(8*v))-.046
            rim(d,'174538',.006)
            seam(u-.309+.17*v,.0038)
            seam(v-.082+.116*(a-.12),.0025)
            # long racing stripe
            d=u-.49+.126*v+.044*np.cos(v*16)
            rim(abs(d)-.025,orange,.006,'bc6733')
            deco(abs(d-.035)-.007,pine,.002)
            for t in [.141,.21,.32,.38,.411,.458,.504,.535,.62,.655,.72]:
                clothfold(t,.86,.733,.176,.13*math.cos(133*t)+.06,.012)
            for t in [.31,.36,.425,.659,.683]:clothfold(t,.56,.465,.121,-.14*math.cos(130*t),.009)
            d=oval(u,v,.382,.483,.198,.113)
            plate(d-1)
            deco(np.maximum(d-.73,abs(u-.387-.8*(v-.49))-.021),mint,.003)
            g=v-.746-.03*np.cos(2*pi*(u-.301))
            rim(-g,dark,.005)
            deco(abs(g-.023)-.011,orange,.005)
            q=abs(u-.279)-.148+.28*g
            rim(np.maximum(q,.06-g),grey,.012)
            deco(np.maximum(q+.02,.079-g),dark,.005)
            deco(np.maximum(abs(q+.037)-.009,.065-g),pine,.003)
            for t in [.109,.14,.171,.202]:
                deco(np.maximum(abs(g-t-.038*np.cos((u-.22)*14))-.008,.493-u),grey,.003)
            rim(np.maximum(.834-v,abs(u-.733)-.069),pine,.007)
            deco(np.maximum(.852-v,abs(u-.733)-.039),green,.006)
            deco(np.maximum(abs(v-.899)-.009,abs(u-.733)-.054),orange,.004)
            rivet((u-.468)*1.4,(v-.939)*2,.032)
        spec=.36
    elif name in ('boot','sole'):
        fill(dark)
        if name=='boot':
            g=v+.22*np.cos(u*2*pi)-.07
            rim(np.maximum(g-.34,.299-u),grey,.021)
            deco(abs(g-.23)-.032,orange,.015)
            rim(v*0+.55-v,'243643',.024)
            deco(v-.51+.05*np.sin(6*pi*u),'263b43',.03)
            for t in [.34,.45]:
                rim(oval(u,v,.22,t,.141,.061)-1,'234046',.12)
            rim(np.maximum(abs(v-.312)-.051,abs(u-.453)-.081),grey,.023)
            deco(np.maximum(abs(v-.312)-.028,abs(u-.453)-.053),ink,.009)
            deco(poly(u,v,[(.401,.46),(.588,.319),(.613,.454),(.497,.559)]),pine,.012)
            line(v-.786,.028,ink);line(v-.845,.039,orange)
            deco(.91-v,'111725',.015)
        else:
            fill(ink);line(np.sin(v*42+a*5),.5,grey)
    elif name=='glove':
        fill('283b43')
        # four curled fingers with knuckle pads and palm seams
        for i in range(4):
            h=.101+i*.1
            q=(u-h)/.094
            d=v-.34-.21*(q-.5)**2
            rim(oval(u,v,h+.046,.313,.048,.145)-1,grey,.096)
            deco(oval(u,v,h+.046,.313,.029,.093)-1,'263640',.12)
            add([38,40,37],G((q-.5)/.33)*clip((v-.35)*7))
            for f in [.504,.739]:
                rim(np.maximum(abs(q-.5)-.419,abs(v-f)-.097),'405461',.037)
            line(u-h,.008,ink)
            gloss(u-h-.016,.005,.32)
        rim(oval(u,v,.928,.255,.076,.218)-1,grey,.08)
        line(v-.072,.031,orange);line(v-.114,.015,ink)
    elif name in ('wing','under','edge'):
        if name=='under':fill('174438')
        elif name=='edge':
            fill(pine);deco(.564-v,'29bd5f',.04);gloss(v-.62,.056)
        else:
            fill(mix('00744b','44e254',clip((z-470)/372)));ao=.29;shade=.74
            # a sharp break line through the fairing
            d=z-(837+.215*(y+482)-.00074*(y+372)**2)
            add([-26,-52,-24],G((d-9)/17));gloss(d+4,3,1.04)
            A=(y+575)/600;B=(z-404)/525
            p=[(.11,.806),(.45,.805),(.669,.89),(.665,.821),(.474,.723),(.398,.61),(.471,.677),(.683,.763),(.681,.762),(.645,.663),(.49,.598),(.438,.533),(.652,.603),(.706,.616),(.64,.539),(.519,.487),(.43,.478),(.62,.461),(.565,.422),(.479,.403),(.414,.415),(.476,.36),(.392,.37),(.355,.415),(.32,.581),(.265,.698)]
            d=poly(A,B,p)
            rim(d,'fff9da',.007,'134333')
            deco(np.maximum(d+.005,.472-B),'ffe1a0',.004)
            d=poly(A,B,[(.404,.202),(.422,.316),(.533,.363),(.501,.269)])
            rim(d,ink,.009,pine)
            deco(poly(A,B,[(.445,.266),(.524,.347),(.5,.274)]),'264543',.005)
            deco(poly(A,B,[(.468,.095),(.586,.214),(.656,.235),(.555,.11)]),orange,.005)
            rivet(A-.365,B-.849,.012)
        spec=.94
    elif name in ('nose','noseend'):
        fill(mix('018751','43d050',clip((z-886)/207)))
        f=-y-719
        d=z-922-.87*x+.39*(y+935)
        # headlight surrounds 
        deco(np.maximum(abs(d-51)-18,.4*(y+774)),white,2)
        deco(np.maximum(abs(d-23)-4,y+764),orange,2)
        cut=z-926-.17*x
        A=.54*x+.46*(y+949)*.93
        if name=='nose':
            d=poly(v*6,b*11,[(.0,2.19),(.24,2.03),(.98,2.01),(.77,2.78),(.48,2.95),(.05,2.905)])
            rim(d-.14,dark,.083,'004633')
            deco(d,'758c9d',.04)
            deco(d+.06,'fff4b3',.031)
            deco(d+.129,'fffffc',.04)
            gloss(d-.226,.034,.45)
        else:d=z*0+10
        # Side cowl: lower inlet, fine lip and polished arrow
        d=poly(y,z,[(-888,896),(-789,904),(-720,924),(-567,995),(-608,944),(-746,876),(-799,876)])
        rim(np.maximum(d,94-x),'0a4e42',3,pine)
        deco(np.maximum(d+8,98-x),ink,3)
        deco(poly(y,z,[(-800,887),(-711,909),(-617,965),(-708,897)]),'2f5860',3)
        d=poly(y,z,[(-873,950),(-802,989),(-639,1042),(-725,992),(-815,966)])
        deco(np.maximum(d,90-x),white,3)
        deco(np.maximum(poly(y,z,[(-780,982),(-695,989),(-650,1021)]),95-x),orange,2)
        rivet(y+610,z-1030,7)
        gloss(z-934-.35*(y+846),4,.52*clip((x-91)/34))
        g=z-(874-.39*x+.25*(y+949))
        deco(np.maximum(abs(g)-8,-d-8),pine,2)
        gloss(g-8,2,.41)
        spec=.95
    elif name=='screenLip':fill('b4faff')
    elif name=='mudguardLip':fill('ddb989')
    elif name in ('screen','screenBack'):
        fill(mix('27779b','96f9f9',clip(.09+v*.7+a*.82)))
        deco(abs(a-.37)-.038,'b5eff4',.009)
        deco(abs(a-.301)-.01,'bfffff',.009)
        gloss(v-.948,.019,1)
        rim(abs(v-.05)-.031,dark,.01)
        line(b,.019,'c6fbff')
        spec=.5;shade=.43
    elif name=='hull':
        # graphite crankcase and slanted vents
        fill('243040')
        for i in range(5):
            d=z-545-i*27-.13*y
            rim(np.maximum(abs(d)-9,y+14),'647687',2)
        d=np.hypot(y-19,z-488)
        rim(d-130,'425062',4)
        rim(d-107,'253240',4)
        rim(d-81,'819392',3)
        deco(d-72,'283947',2)
        for i in range(8):
            t=i*pi/4;rivet(y-19+117*cos(t),z-488+117*sin(t),7)
        d=z-(445+1.67*(y-179))
        deco(np.maximum(d,y-296),ink,6)
        gloss(d+19,7,.51)
        # gas tank and tail
        d=z-(711+.18*(y+45)+37*np.sin(y/94))
        rim(-d,green,6,pine)
        deco(np.maximum(-d,abs(x)-24),orange,2)
        deco(np.maximum(-d,abs(x-33)-5),white,2)
        d=np.hypot(y+129,X)
        rim(np.maximum(d-41,960-z),grey,4)
        rivet(X,y+129,28)
        gloss(x-89+((y+99)/26)**2,4,.67*clip((z-900)/108))
        g=z-(787+(y-385)*.261)
        deco(np.maximum(y*-1+206,-g),pine,5)
        # tail cowl
        d=z-(884+.252*(y-652)-.00028*(y-682)**2)
        rim(np.maximum(441-y,-d),green,4)
        deco(np.maximum(abs(d-20)-6,543-y),orange,2)
        deco(poly(y,z,[(551,887),(811,966),(931,1008),(770,978)]),white,2)
        # stitched seat
        h=np.maximum.reduce([111-y,y-598+26*np.cos(x/29),.22*(y-382)+814+52*G((y-133)/59)-z])
        rim(h,'233440',4,ink)
        seam(np.maximum(h+10,abs(x-69)-1),1.6)
        gloss(h+15,3,.32)
        # illuminated lens
        d=np.maximum.reduce([938-y,x-68,975-z])
        rim(d,'980c22',3)
        deco(d+6,'ff2631',2);gloss(d+11,1.8)
        spec=.74
    elif name=='mudguard':
        fill(white)
        deco(abs(v-.097)-.035,green,.01);deco(abs(v-.161)-.011,orange,.007)
        deco(b-.061,pine,.011)
        rivet((b-.091)*.6,v-.746,.022)
        spec=.69
    elif name=='mirror':
        fill(green)
        d=u-.55-.23*(v-.5)
        deco(-d,pine,.017);gloss(d,.018)
        deco(np.maximum(abs(u-.25)-.136,abs(v-.45)-.337),white,.01)
        d=oval(b,v,.013,.509,.163,.46)
        rim(d-1,ink,.048)
        deco(d-.87,mix('6289a3','bffbff',clip(v+.12)),.06)
        gloss(v-.704+.81*b,.026)
        spec=.84
    elif name in ('pipe','fork','swing','bar','peg'):
        fill(mix('69718a','e0e4e6',clip(nz*.79+.41)))
        add([41,32,19],G((nz-.1)/.22))
        add([-82,-77,-62],G((nz+.31)/.108))
        gloss(nz-.24,.096,1.14)
        if name=='pipe':
            for t in [.486,.552,.879,.938]:
                rim(abs(v-t)-.009,ink,.004);gloss(v-t+.014,.003,.83)
            deco(.939-v,'334253',.008)
            rim(oval(u,v,.956,.776,.079,.042)-1,dark,.128)
            for i in range(3):
                deco(np.maximum(abs(v-.758-.017*i+.036*(u-.954))-.005,abs(u-.955)-.033),orange if i==0 else silver,.004)
            line(v-.952,.005,silver)
        elif name=='fork':
            rim(.645-v,pine,.014)
            deco(.675-v,green,.005)
            deco(abs(v-.701)-.013,orange,.006)
            deco(.774-v,'1c3546',.01)
            deco(v-.118,dark,.009)
            rim(abs(v-.134)-.012,'37414c',.005)
            rivet((a-.26)*.32,v-.056,.037)
        elif name=='swing':
            deco(abs(b-.252)-.1,'344157',.009);line(b-.22,.013,'636d7e')
            rivet((b-.24)*.53,v-.918,.049)
        else:
            fill(ink,.7);deco(.558-v,dark,.007);line(v-.593,.032,orange);line(v-.968,.018,silver)
        spec=.52;shade=.46
    elif name in ('axle','exhaust'):
        fill(ink);d=np.hypot(a,v-.5)
        if name=='axle':rivet(a,v-.5,.44)
        else:line(d-.435,.042,grey);line(d-.488,.053,silver)
    elif name=='plate':
        fill(white);line(np.maximum(a,abs(v-.5))-.458,.035,grey)
        deco(.776-v,dark,.02)
        for i in range(3):deco(np.maximum(abs(u-.33-.17*i-.28*(v-.865))-.061,abs(v-.868)-.052),orange if i==1 else green,.012)
        deco(poly(a,v,[(0,.145),(.41,.637),(.187,.58),(0,.36),(-.187,.58)]),pine,.012)
        deco(oval(a,v,0,.532,.08,.101)-1,orange,.09)
    elif name=='dash':
        fill(ink);rivet(u-.5,v-.5,.31)
    elif name=='mint':fill(pine)
    elif name=='rubber' and y.mean()>935:
        fill('ff2531');deco(abs(z-1001)-6,'ff8470',2);shade=.13;ao=.15
    elif name=='plateBack':fill(ink)
    elif name=='stem':fill('2c3847')
    # Baked key, cool reflected sky and a warm second reflection
    l=nx*-.36+ny*-.36+nz*.86
    oc=1-ao*clip(occ*1.35)
    f=(.799+.194*l+.047*np.tanh((l+.12)*6))
    lit=col*(1+(f-1)*shade)[:,None]
    lit+=np.column_stack([6+8*l,7+5*l,11-7*l])*shade
    # brushed broad highlights, narrow sun hits
    m=nx*-.46+ny*-.58+nz*.67
    s=nx*.698+ny*.23+nz*.676
    hi=spec*(.54*clip(m)**12+.9*clip(m)**80+.41*clip(s)**21+.83*clip(s)**102+.13*G((nz-.7)/.09))
    lit+=hi[:,None]*[107,105,84]
    return lit*oc[:,None]+np.column_stack([6*occ,4*occ,9*occ])
