"""Paint the stitched atlas in sRGB. Functions receive surface positions as
well as chart coordinates, so the highlights and shadows cross UV cuts."""
import numpy as np, math
from math import pi
from collections import defaultdict
from functools import lru_cache
from numpy import abs,exp,sqrt,sin,cos,maximum as mx,minimum as mn,clip,arctan2 as atan
def sat(x):return clip(x,0,1)
def sm(t):
    t=sat(t)
    return t*t*(3-2*t)
def s(a,b,x):return sm((x-a)/(b-a))
def bell(x):return exp(-x*x)
def blob(x,y,w,h):return exp(-((x/w)**2+(y/h)**2))
def edge(x,w=.0016):return s(w,-w,x)
def col(c):
    if isinstance(c,str):return np.array([int(c[i:i+2],16) for i in (0,2,4)],np.float32)
    return np.array(c,dtype=np.float32)
def mix(a,b,f):
    a=col(a)
    return a+(col(b)-a)*np.expand_dims(f,-1)
def add(a,b,f):return a+col(b)*np.expand_dims(f,-1)
def grad(x,*stops):
    a=col(stops[0][1])
    for (left,_),(right,c) in zip(stops,stops[1:]):
        a=mix(a,c,s(left,right,x))
    return a
def norm(x):
    return x/mx(np.linalg.norm(x,axis=-1,keepdims=True),1e-9)
def line(x,y,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1
    u=sat(((x-x1)*dx+(y-y1)*dy)/(dx*dx+dy*dy))
    return np.hypot(x-x1-u*dx,y-y1-u*dy)
def paint_face(x,y,z,nx,ny,nz):
    u=abs(x)
    a=.53+.34*nz-.13*nx-.083*ny
    a+=.12*blob(x,z-1.16,.15,.06)
    t=atan(x,.19-y)
    he=1.322+.078*cos(t)-.025*sin(3*t+.35)-.014*sin(5*t-.35)-.009*cos(7*t+.4)
    drape=.45*s(he-.1,he-.012,z)
    a-=drape+.09*s(.20,.33,y)
    c=grad(a,(-.1,'170e21'),(.23,'291c2b'),(.5,'433144'),(.75,'574052'),(1,'876372'))
    c=add(c,(31,19,31),bell((np.hypot(x,.18-y)-.201)/.023)*.32)
    c=add(c,(55,20,33),blob(u-.143,z-1.127,.058,.045)*s(.16,.06,y))
    # Small curved shafts of light along the jaw
    c=add(c,(50,30,26),blob(x,z-1.05,.118,.014)*s(.14,.07,y))
    m=y<.108
    f=c[m];X=x[m];U=u[m];Z=z[m];Y=y[m]
    # Eyes are painted around the curved cheek, with a raised outer corner.
    w=U-.092
    h=Z-1.198-.050*w
    d=np.hypot((w+.002*s(0,.06,h))/.048,h/.061)
    f=mix(f,'1e1222',.64*bell((d-.99)/.21))
    f=mix(f,'b97b77',.51*bell((d-1.11)/.082)*s(.024,-.046,h))
    f=mix(f,'1d1120',edge(d-1.035-.087*s(-.015,.028,h),.038))
    sclera=grad(h,(-.057,'ffedc6'),(-.016,'fffced'),(.025,'fff7df'),(.056,'c79789'))
    f=mix(f,sclera,edge(d-.968,.036))
    irisx=w+.009
    irisz=h-.0005
    idist=np.hypot(irisx/.0335,irisz/.048)
    iris=grad(irisz,(-.046,'ffd86d'),(-.029,'d7832e'),(-.013,'944124'),(.014,'642b25'),(.034,'2e1520'))
    iris=add(iris,(23,21,16),s(0,-.035,irisz)*(.5+.5*sin(atan(irisz,irisx)*20)))
    iris=mix(iris,'371c22',s(.82,.95,idist))
    iris=mix(iris,'160e1a',edge(np.hypot(irisx/.023,(irisz-.006)/.035)-1,.065))
    iris=add(iris,(46,29,37),blob(irisx,irisz-.031,.023,.013))
    f=mix(f,iris,edge(idist-1,.04)*edge(d-.94,.045))
    gx=X-np.sign(X)*.083
    for xx,zz,rr in [(-.011,.021,.011),(.012,.008,.0046),(.009,-.03,.0033)]:
        r=np.hypot(gx-xx,irisz-zz)
        f=add(f,(60,53,48),bell(r/(rr*1.6)))
        f=mix(f,'fffef8',edge(r-rr,.0013))
    # Rolled cream eyebrows
    b=sat((U-.063)/.069)
    curve=1.282+.009*(1-(2*b-1)**2)-.012*b
    r=np.hypot(U-(.063+b*.069),Z-curve)-(.010-.004*b)
    f=mix(f,'221427',.75*bell((r-.002)/.007))
    f=mix(f,grad(Z-curve,(-.010,'d39468'),(-.002,'fce4b7'),(.006,'fffbea')),edge(r))
    # Blushed cheeks, smile, nose
    d=np.hypot((U-.146)/.027,(Z-1.115-.03*(U-.143))/.017)
    f=mix(f,grad(Z,(1.096,'be464b'),(1.118,'f87577'),(1.135,'ffadb1')),edge(d-1,.085))
    f=add(f,(50,40,45),blob(U-.137,Z-1.122,.007,.003))
    mz=1.077+.025*(mn(U,.065)/.065)**2.45
    d=np.hypot(mx(U-.065,0),Z-mz)
    f=mix(f,'271021',.3*bell(d/.009))
    f=add(f,(49,29,33),bell((Z-mz+.006)/.003)*s(.061,.039,U))
    f=mix(f,'160d16',edge(d-.0032,.00165))
    f=mix(f,'200e19',.84*edge(line(U,Z,.061,1.105,.07,1.102)-.002,.0016))
    f=mix(f,'2e1423',.62*edge(line(U,Z,0,1.079,0,1.135)-.0023))
    dz=Z-1.135
    nr=np.hypot((X/(.0335+.49*clip(dz,-.02,.02))),dz/.0195)
    f=mix(f,'1c0c19',.76*bell((nr-.87)/.42))
    f=mix(f,grad(dz,(-.019,'bc3446'),(-.004,'f1575f'),(.014,'ff9791')),edge(nr-.99,.075))
    f=add(f,(55,91,92),blob(X+.008,dz-.009,.014,.004))
    c[m]=f
    return c
def shade(key,P,N,U,D):
    x,y,z=P.T;nx,ny,nz=N.T
    u=abs(x)
    if key=='face':return paint_face(x,y,z,nx,ny,nz)
    if key in ('body','wool'):
        top=key=='wool'
        a=.58+.33*nz-.16*nx-.044*ny
        if top:
            a+=.105*s(1.32,1.57,z)-.22*s(185,268,D)
        else:
            a-=.37*bell((z-.692)/.074)+.29*s(.84,.966,z)
            a-=.2*blob(x,z-.965,.134,.087)
            a+=.055*cos(24*x+12*z)*sin(z*44+17*y)
        c=grad(a,(-.35,'72423a'),(-.04,'ac7361'),(.23,'d5a689'),(.48,'f3d5b8'),(.71,'fff0d9'),(.95,'fffdf7'))
        c=add(c,(4,13,21),s(.55,.93,nx)*s(-.5,.5,nz))
        from ornament import curls
        c=curls(c,U,D,top)
        if not top:
            red=kerchief(U,D,P,N,key)
            c=mix(c,'9f5432',.55*bell((D-748)/5.2))
            c=mix(c,red,edge(D-749,1))
        return c
    if key in ('knot','tie'):return kerchief(U,D,P,N,key)
    if key=='ear':
        a=.53+.28*nz-.04*nx-.10*ny-.21*s(.262,.207,u)
        base=grad(a+.11*s(.25,.198,u),(0,'201329'),(.45,'3b2435'),(.64,'543549'),(.95,'906678'))
        q=(U-420)%134
        w=(D-875)/17
        d=np.hypot((q-56)/50,w+.18*sin(q*.061))
        c=grad(w,(-1,'762130'),(-.4,'ce414a'),(.3,'f3706d'),(.83,'ff9a83'))
        c=mix(c,'571f2a',.58*s(49,0,q))
        base=mix(base,'1a0e1c',.7*bell((d-.91)/.29))
        inner=mix(base,c,edge(d-.915,.045)*s(1,10,q))
        inner=add(inner,(21,18,16),bell((d-1.13)/.1)*s(.0,-.7,w))
        return mix(paint_face(x,y,z,nx,ny,nz),inner,s(0,19,q))
    if key=='arm':
        q=(U-420)%256
        t=(D-704)/116*2*pi-pi/2
        tone=.52+.30*nz-.1*nx-.06*ny-.37*s(44,24,q)-.19*bell((q-164)/7)
        c=grad(tone,(0,'1c1121'),(.27,'301d2d'),(.54,'493044'),(.79,'654958'),(1,'a87e7d'))
        c=add(c,(31,21,24),bell((q-48)/6)*s(.1,.9,nz))
        c=mix(c,'201020',bell((q-21)/4))
        c=mix(c,grad(nz,(-1,'b07a62'),(-.45,'eac3a8'),(.36,'fff0d6'),(1,'fffef5')),edge(q-24,1))
        c=mix(c,'b9846b',.53*bell((q-23)/3.6))
        sleeve=grad(.58+.33*nz-.16*nx-.044*ny-.37*bell((z-.692)/.074)-.29*s(.84,.966,z),(-.35,'72423a'),(-.04,'ac7361'),(.23,'d5a689'),(.48,'f3d5b8'),(.71,'fff0d9'),(.95,'fffdf7'))
        c=mix(sleeve,c,s(0,17,q))
        c=mix(c,'1a101b',.56*bell((q-168)/3))
        c=add(c,(42,31,22),bell((q-186)/7)*s(-.2,.7,nz))
        crease=abs(z-.837+.008*sin((u-.2)*47))
        c=mix(c,'1b0f1e',(.8*bell(crease/.006)+.2*bell(crease/.013))*s(200,232,q))
        c=add(c,(55,33,24),s(194,218,q)*bell((crease-.014)/.005))
        c=add(c,(31,23,19),bell((q-216)/10)*s(-.15,.78,nz))
        return c
    if key=='case':return enamel(P,U,D)
    if key=='key':return tabs(P,U,D)
    if key in ('light','bezel'):
        r=np.hypot(U-751,D-893)/34
        c=lamp(U,D)
        if key=="light":return lamp(751+(U-751)/.7,893+(D-893)/.7)
        ang=atan(x,-y)
        rr=np.hypot(x,y)
        shell=enamel(P,540+ang*322,288+np.interp(rr,[.525,.641,.748,.824],[39,63,88,108]))
        return mix(c,shell,s(1.42,1.79,r))
    if key in ('shoe','reveal','bottom'):return shoe(key,P,U,D)
    if key=='floor':
        c=grad(np.hypot(x,y),(.16,'6f2930'),(.38,'521623'),(.44,'87242c'))
        return mix(c,'240f21',.8*blob(x,y-.224,.28,.26))
    if key in ('rim','shaft'):
        t=.42+.35*nz-.12*nx-.065*ny
        c=grad(t,(0,'151120'),(.48,'342536'),(.8,'594353'),(1,'927e7a'))
        if key=='rim':
            light=bell((D-906)/1.5)+bell((D-938)/1.5)
            c=add(c,(25,23,25),light)
            rib=abs((U-6+152)%304-152)
            c=mix(c,'160f20',.67*bell((rib-41)/1.13))
            c=add(c,(30,21,17),bell((rib-39)/1.27))
            c=mix(c,grad(D,(900,'ae4b0a'),(906,'fff5a3'),(915,'ef971c'),(930,'763213'),(938,'ffe49c'),(948,'b45a0c')),edge(abs(rib-152)-3,.55))
            c=add(c,(96,85,78),light*s(.7,.97,z))
            c=mix(c,'1a0f1e',.64*blob(u-.148,z-.837,.034,.054))
        return c
    return np.tile(col('aaaaaa'),(len(x),1))
def kerchief(U,D,P,N,key):
    x,y,z=P.T;nx,ny,nz=N.T
    t=.55+.21*nz+.08*ny-.10*nx+.125*sin((D-.10*U)*.33)
    if key=='body':
        t+=.1*sin((D+.11*U)*.29)-.29*s(732,710,D)-.3*blob(x,z-1,.065,.04)*s(.2,.35,y)
        band=748-D
    elif key=='tie':
        t+=.13*sin(U*.44)-.27*s(983,962,D)
        band=mn((1-abs(cos(((U-690)%65)*pi/27.5-.41)))*19,(1017-D)*.83)
    else:
        t+=.14*cos(U*.18)-.11
        band=50+U
    c=grad(t,(-.1,'580e23'),(.26,'9b1324'),(.54,'e12729'),(.76,'ff4b33'),(1,'ff9d64'))
    c=mix(c,'861420',.54*bell((band-4)/1.5))
    return mix(c,grad(band,(.4,'be560d'),(1.8,'ffcf32'),(3,'fff594')),edge(abs(band-2.3)-1.6,.68))
def enamel(P,U,D):
    x,y,z=P.T
    v=(D-288)%208
    t=atan(x,-y)
    k=abs(x)
    c=grad(v,(0,'732034'),(6,'94242a'),(17,'c53530'),(25,'f75442'),(32,'ff8771'),(38,'ff493a'),(74,'ed2524'),(95,'fa382c'),(119,'ef2521'),(139,'ca141a'),(153,'a1111e'),(171,'740f23'),(186,'9c1220'),(198,'4d1626'))
    c=add(c,(15,18,22),.72*sin(t*3-.6)+.24*cos(t*8))
    c=add(c,(27,34,34),bell((v-81)/18)*(.5+.5*cos(t*7)))
    # Rolled edges, pinstripe and enamel reflections
    c=add(c,(18,42,46),bell((v-33)/2.7))
    for a,w,h in [(-.72,.24,1.),(.83,.16,.92),(-1.8,.21,.87),(1.94,.31,.77),(2.40,.11,.88),(-2.52,.15,.92),(0,.09,.4)]:
        d=atan(sin(t-a),cos(t-a))/w
        V=(v-93-3*d)/7
        c=add(c,(28,70,69),exp(-.31*(d*d+V*V))*h)
        c=mix(c,'fff7e8',exp(-((d*1.15)**4+V**4))*h*.9)
        c=add(c,(32,72,71),exp(-(((d-1.23)*5)**4+V**4))*.82*h)
    c=mix(c,'8a1516',.6*bell((v-124)/4.5))
    c=mix(c,grad(v,(119,'fffea3'),(121,'ffda36'),(124,'f48a09'),(125,'ba4115')),edge(abs(v-122)-3,.65))
    d=abs((U-6+28.1111)%112.44444-56.2222)
    c=mix(c,'620d1c',.72*s(132,149,v)*s(49,19,d))
    c=mix(c,'590f1a',.62*bell((v-143)/1.4))
    c=add(c,(32,21,14),bell((v-141)/.9))
    c=mix(c,'7b111e',.6*bell((np.hypot(x,(y+.65)*1.10)-.125)/.031))
    c=mix(c,'6a111f',.54*blob(x,y-.41,.392,.21)*s(123,33,v))
    from ornament import wings
    m=(y>.53)&(abs(U-540)<138)&(v>56)&(v<162)
    c[m]=wings(c[m],U[m]-540.111,v[m])
    return c
def tabs(P,U,D):
    x,y,z=P.T
    t=atan(x,-y)
    a=np.rint(t*9/pi)
    u=((U-6)*18/1012)%1*2-1
    v=((D-288)%208-164.5)/21.5
    r=(abs(u/.628)**8+abs(v/.516)**8)**.125
    left=s(.2,.82,-u)
    light=.67-.20*v+.07*left-.09*sin(3*t+.17)
    light+=.16*bell((r-1.02)/.17)
    light-=.39*s(.96,1.45,r)+.14*s(1.42,1.62,r)
    c=grad(light,(-.2,'590e1d'),(.24,'a51217'),(.5,'da1f1c'),(.78,'fe4836'),(1.12,'ffad75'))
    b=grad(light,(-.19,'90502e'),(.15,'c38453'),(.48,'efc286'),(.8,'ffe9bf'),(1,'fffdea'))
    c=mix(c,b,(a%2))
    c=add(c,(65,89,106),bell((r-1)/.085)*(.12+left*.48+.7*s(0,-.5,v)))
    return c
def lamp(U,D):
    x=(U-751)/34;y=(D-893)/34
    a=atan(y,x)
    r=np.hypot(x,y)
    c=grad(r,(0,'fffffe'),(.26,'ffffe9'),(.65,'fff78c'),(.91,'ffc52e'),(.99,'fff2b1'),(1.025,'ab4406'),(1.105,'ffb01a'),(1.23,'fff078'),(1.29,'ffb319'),(1.409,'ad4205'),(1.46,'8c1f12'),(1.68,'eb2723'),(1.85,'f2352c'))
    c=add(c,(47,68,65),(sin(a*3)+cos(a*5))*.61*s(1,1.14,r)*s(1.47,1.4,r))
    c=add(c,(102,107,134),bell((r-.83)/.078)*s(-.38,-.74,y)*s(.6,0,x))
    return c
def shoe(key,P,U,D):
    x,y,z=P.T
    k=abs(y)
    if key=='bottom':return mix('292333','161327',abs(x)*1.2)
    if key=='reveal':return grad(D,(930,'841227'),(939,'5e1724'),(954,'22182a'))
    c=grad(D,(966,'171423'),(978,'433f4d'),(987,'393543'),(1008,'24202f'),(1018,'100f1d'))
    v=D
    b=grad(v,(966,'aea9af'),(971,'fff5d9'),(979,'f9f6f7'),(987,'8b8792'),(995,'605b71'),(1004,'9d99ac'),(1009,'ded5cd'),(1018,'5e596a'))
    w=abs(x)
    b=add(b,(77,72,58),.18*cos(26*x)+.66*bell((w-.435)/.022)+.42*bell((w-.391)/.009)-.5*bell((w-.48)/.018)+.4*sin(y*53)*s(.456,.5,w))
    c=mix(c,'161221',.48*bell((v-988)/1.38))
    c=add(c,(28,24,34),bell((v-990)/1.4))
    b=add(b,(71,78,79),.7*bell((v-979)/1.8)+.51*bell((v-1007)/1.12))
    # Recessed flathead screw at each end of the chrome rail
    sx=w-.37;sy=z-.29
    r=np.hypot(sx,sy)
    b=mix(b,'302636',.61*bell((r-.024)/.012)*s(.83,.85,k))
    screw=grad(sy,(-.025,'4d4451'),(-.012,'89848b'),(.004,'d9d8d4'),(.017,'fff7e6'),(.023,'bebbc3'))
    screw=mix(screw,'464151',.8*edge(abs(sy-sx*.53)-.004,.003)*s(.024,.011,r))
    b=mix(b,screw,edge(r-.021,.005)*s(.83,.85,k))
    return mix(c,b,s(.735,.762,k))
def raster(g,factor):
    m=factor*1024
    vp=np.array(g.V)
    tri=np.array([f[1] for f in g.F]);uv=np.array([f[2] for f in g.F])*factor
    pts=vp[tri]
    normals=np.zeros_like(vp)
    for i in range(3):
        a=norm(pts[:,(i+1)%3]-pts[:,i]);b=norm(pts[:,(i+2)%3]-pts[:,i])
        an=np.arccos(clip((a*b).sum(1),-1,1))
        np.add.at(normals,tri[:,i],norm(np.cross(a,b))*an[:,None])
    normals=norm(normals)
    import occlusion
    occluded=occlusion.sample(vp,tri,normals)
    O=np.zeros((m,m),np.float32)
    P=np.zeros((m,m,3),np.float32)
    N=np.zeros_like(P)
    T=np.zeros((m,m),np.int8)
    keys=['']+list(dict.fromkeys(f[0] for f in g.F))
    overlaps=0
    for (key,vs,_),xy,ids in zip(g.F,uv,tri):
        x0,y0=np.floor(xy.min(0)).astype(int)
        x1,y1=np.ceil(xy.max(0)).astype(int)
        yy,xx=np.mgrid[y0:y1,x0:x1]
        a,b,c=xy
        gr=np.stack((xx+.5-a[0],yy+.5-a[1]),axis=-1)@np.linalg.inv(np.array([b-a,c-a]))
        bary=np.concatenate([1-gr.sum(-1,keepdims=True),gr],axis=2)
        mask=bary.min(-1)>=-1e-6
        ix=(yy[mask],xx[mask])
        overlaps+=np.count_nonzero((T[ix]!=0)&(bary[mask].min(-1)>1e-5))
        O[ix]=bary[mask]@occluded[ids];T[ix]=keys.index(key);P[ix]=bary[mask]@vp[ids];N[ix]=bary[mask]@normals[ids]
    print('UV interior overdraw',overlaps)
    C=np.zeros_like(P)
    for i,key in enumerate(keys[1:],1):
        yy,xx=np.where(T==i)
        for sl in range(0,len(xx),220000):
            ix=yy[sl:sl+220000],xx[sl:sl+220000]
            C[ix]=shade(key,P[ix],norm(N[ix]),(ix[1]+.5)/factor,(ix[0]+.5)/factor)
        strength=dict(wool=.55,face=.58,body=.63,arm=.57,ear=.6,rim=.35,tie=.38,knot=.4,bezel=.19,case=.46,key=.31,shaft=.46,floor=.63,light=.02).get(key,.10)
        C[yy,xx]*=1-(O[yy,xx,None]**.81)*np.array([.74,1.,1.06])*strength
    assert overlaps==0
    return C,T>0
def bake(g,factor=1):
    C,A=raster(g,factor)
    if factor>1:
        C=C.reshape(1024,factor,1024,factor,3).sum((1,3))
        A=A.reshape(1024,factor,1024,factor).sum((1,3))
        C/=mx(1,A[...,None])
        A=A>0
    # Extend the edge colours through the gutters for mipmapping.
    for _ in range(14):
        B=A.copy()
        for i,j in [(1,0),(0,1),(-1,0),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)]:
            t=(~B)&np.roll(A,(i,j),(0,1))
            yy,xx=np.where(t)
            C[t]=C[(yy-i)%1024,(xx-j)%1024]
            B|=t
        A=B
    C[~A]=[81,29,47]
    return clip(C,0,255)/255
