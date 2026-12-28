"""Bake the illustrated atlas on the actual triangulated rest mesh."""
import bpy,math,os,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import form
from numpy import sin,cos,pi,sqrt,exp,abs,maximum as maxf,minimum as minf
# Integer shelf packing, 6 px gutter per chart.
tiles={'head':(0,0,880,268),'earR':(880,0,144,134),'earL':(880,134,144,134),
       'hat':(0,268,1024,211),'body':(0,479,468,230),
       'armL':(468,479,278,230),'armR':(746,479,278,230),
       'legR':(0,709,302,315),'legL':(302,709,302,315),
       'root':(604,709,152,208),'gusset':(604,917,62,107),
       'soleR':(756,709,134,177),'soleL':(890,709,134,177),
       'thumbL':(666,917,90,107),'thumbR':(756,886,90,138)}
for i in range(8):
    tiles['finger'+('L' if i<4 else 'R')+str(i%4)]=(846+44*(i%4),886+69*(i//4),44,69)
# keep the thumb and boot sole shelves clear
tiles['thumbR']=(756,886,90,138)
def coords(t,uv):
    x,y,w,h=tiles[t]
    u,v=uv
    if t=='gusset':v=(v+.3)/1.6
    if t.startswith('leg') and u>1.00001:u-=1
    return (x+6+(w-12)*u,y+6+(h-12)*v)
def makeuv(m):
    uv=m.uv_layers.new(name='Paint')
    for i,p in enumerate(m.polygons):
        t=form.tags[i]
        q=list(form.UV[i])
        if t.startswith('leg') and min(u for u,v in q)>=.999999:q=[(u-1,v) for u,v in q]
        d=dict(zip(form.F[i],q))
        for k in p.loop_indices:
            x,y=coords(t,d[m.loops[k].vertex_index])
            uv.data[k].uv=(x/1024,y/1024)
    return uv
def normals(m):
    m.calc_loop_triangles()
    bvh=BVHTree.FromPolygons([v.co for v in m.vertices],[p.vertices[:] for p in m.loop_triangles],all_triangles=True)
    N=112
    rays=[Vector((sqrt(1-z*z)*cos(2.399963*i),sqrt(1-z*z)*sin(2.399963*i),z)) for i in range(N) for z in [1-(i+.5)*2/N]]
    out=[]
    for i,p in enumerate(m.vertices):
        n=p.normal
        occ=0
        for ray in rays:
            dot=ray.dot(n)
            if dot<=0:continue
            hit=bvh.ray_cast(p.co+n*.003,ray,.26)[3]
            if hit!=None:occ+=dot*(1-hit/.26)**1.52
        out.append([*form.P[i],*n,min(1,occ*4/N)])
    return np.array(out)
def raster(m,uv):
    # render UV-space position, smoothed normals and local occlusion
    params=normals(m)
    pos=np.zeros((1024,1024,7))
    idx=np.zeros((1024,1024),int)
    xy=np.array([l.uv[:] for l in uv.data])*1024
    ids=list(tiles)
    for t in m.loop_triangles:
        name=form.tags[t.polygon_index]
        a,b,c=xy[list(t.loops)]
        lo=np.floor(np.minimum(np.minimum(a,b),c)).astype(int)
        hi=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)
        y,x=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
        px=x+.5-a[0];py=y+.5-a[1]
        bx,by=b-a;cx,cy=c-a
        det=bx*cy-cx*by
        if abs(det)<1e-6:
            print('bad UV',name,t.index)
            continue
        u=(px*cy-py*cx)/det;v=(py*bx-px*by)/det
        mask=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)
        x=x[mask];y=y[mask];u=u[mask];v=v[mask]
        pos[y,x]=np.stack([1-u-v,u,v],1)@params[list(t.vertices)]
        idx[y,x]=1+ids.index(name)
    print('UV coverage',np.mean(idx>0))
    return idx,pos
def clip(x):return np.clip(x,0,1)
def smooth(x):
    a=clip(x)
    return a*a*(3-2*a)
def S(x,w=1):return smooth(.5+.5*x/w)
def G(x):return exp(-x*x)
def col(*a):return np.asarray(a,dtype=float)
def scale(c,p):return c*np.asarray(p)[...,None]
def mix(a,b,t):return a+scale(np.asarray(b)-a,clip(t))
def noise(x,y):return (sin(x*1.14+y*.63)+.83*cos(x*.7-y*1.24)+.6*sin(x*.41+y*.27)+.55*cos(y*.71-x*.3))
def stitch(d,l,period=13):return G(d/1.6)*S(sin(2*pi*l/period)+.3,.35)
def sample(x,y):
    x,y=np.broadcast_arrays(np.asarray(x),np.asarray(y))
    x=x.clip(0,1534.99);y=y.clip(0,1022.99)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(src[j,i],src[j,i+1],x-i),mix(src[j+1,i],src[j+1,i+1],x-i),y-j)
def shinelight(nx,ny,nz):
    return clip(-.29*nx-.54*ny+.79*nz)
def strand(a,z):
    w=sin(a*10+z*.024)*.5+sin(a*6-z*.035)*.28
    phase=a*16+1.3*w+.02*z
    f=sin(phase)+.4*cos(phase*2+.43)+.27*sin(phase*4)+.13*cos(phase*11)
    l=.72+.24*f+.10*noise(phase*5,z*.09)
    return col(24,11,18)+scale(col(47,24,22),l)
def portrait(t,u,v,x,y,z,nx,ny,nz,ao):
    # fit cheek, forehead and nose landmarks to painted study
    a=abs(x)
    sy=316-(z-1109)/2.08
    sx=291+x/2.16
    rad=np.arctan2(x,-y)
    ph=abs(rad)
    skin=col(188,86,49)+scale(col(42,39,26),.2+.6*nz-.2*ny-ao)
    if t.startswith('ear'):
        # shape of the concha follows the inset cartilage loops
        ex=(u-.5)*2;ey=(v-.5)*2
        rr=sqrt(ex**2+ey**2)
        e=sample(195.7+np.clip(ex*12,-8,10),251-np.clip(ey*26,-14,18))
        e=mix(e,skin,S(e[:,1]-126,21))
        e=mix(e,col(153,54,31),.26)
        e+=scale(col(41,29,18),.58*nz-.17*ny+.86*G((rr-.68)/.165)-.55*G(rr/.33)-ao)
        e=mix(e,col(228,121,67),.53*G((rr-.66)/.087)*S(ey+.1,.6))
        e=mix(e,col(116,43,27),S(rr-.83,.14)*.24)
        e=mix(e,skin,S(rr-.805,.18)*.88)
        e=mix(e,skin*.93,S(y-1,12)*.95)
        e=mix(e,strand(np.arctan2(x,-y),z)*.67,S(z-1293+.25*(y+20),7)*S(rr-.75,.18))
        ph=abs(np.arctan2(x,-y))
        e=mix(e,strand(np.arctan2(x,-y),z)*.77,S(z-1288+.9*(y-29)+.98*(197-abs(x)),4)*S(y+36,19))
        e+=scale(col(28,17,9),-G((y-12)/15)*S(z-1250,31)+.72*G((rr-.65)/.09)*S(ey+.2,.3)*S(-y,9))
        e-=scale(col(34,25,11),G((rr-.51)/.091)*S(ey+.2,.3)*S(-y,9))
        return e
    c=sample(np.clip(sx,214,367),np.clip(sy,140,310))
    c=mix(c,skin,smooth((ph-1.02)/.38)*.94)
    c=mix(c,skin,smooth((sy-301)/11))
    c=mix(c,skin,S(c[:,1]-159,23)*S(sy-264,8))
    c=mix(c,skin,clip(S(ph-1.15,.16)+S(sy-291,11)*S(a-82,22)))
    # narrow warm bounce on lower jaw
    c+=scale(col(18,14,9),G((z-1178)/39)*G((abs(x)-140)/26))
    c=mix(c,skin*.76,S(1132-z,11)*S(y+95,42))
    c-=scale(col(32,25,16),ao*.67+clip((sy-302)/14)*.9)
    c+=scale(col(17,13,8),.48*nz-.25*nx+G((z-1291)/80)*.19)
    # hair: side and rear locks with soft painted strand highlights
    hair=strand(rad,z)
    hx=1234+np.clip(x/2.58,-83,83)
    hy=295-(z-1168)/2.78
    hy=np.clip(hy-20*(abs(x)/200)**3,204,295-21*(abs(x)/200)**2)
    rear=sample(hx,hy)
    rear=mix(rear,hair,S(rear[:,0]-72,16))
    hair=mix(hair,rear,.84*S(ph-1.96,.53))
    temple=sample(np.clip(784+(y+28)*.39,718,848),np.clip(215-(z-1310)/3.2+.054*y,191,246))
    temple=mix(temple,rear,S(temple[:,0]-71,20))
    hair=mix(hair,temple,S(ph-.97,.31)*S(2.23-ph,.26)*.9)
    # curls framing the brows
    line=1415+6*sin(4*rad+.4)-12*sin(9*rad)-107*smooth((ph-.76)/.63)-148*smooth((ph-1.45)/.80)
    line+=8*sin(12*rad+1.6)+3.4*sin(27*rad)
    line-=28*G((ph-1.21)/.095)
    line-=33*S(ph-1.33,.16)
    line-=13*G((ph-3.14)/.3)
    line+=18*G((ph-2.96)/.17)
    mask=S(z-line,3)
    top=sample(np.clip(sx,200,384),np.clip(sy,141,213))
    dark=S(93-top[:,0],18)
    # original painted hairline for the central fringe
    mask+=(maxf(dark,S(148-sy,3))-mask)*S(1.00-ph,.14)*S(z-1396,10)
    hair=mix(hair,top,S(1.08-ph,.18)*S(z-1391,7)*S(101-top[:,0],22))
    c-=scale(col(47,27,17),G((line-z)/17)*S(ph-.85,.32))
    hair+=scale(col(12,7,5),-ao+.65*nz-.24*nx)
    hair=mix(hair,strand(rad,z)*.64,S(z-1410+27*clip(ph),26)*.56)
    hair-=scale(col(17,8,6),G((z-1416+32*clip(ph))/29)*.5)
    c=mix(c,skin,S(ph-1.1,.19)*.66)
    hair=mix(hair,strand(rad,z)*.67,S(z-1351,26)*.39)
    hair=mix(hair,temple*.90,S(z-1341,21)*S(ph-1.1,.23)*S(2.45-ph,.37)*.68)
    c-=scale(col(40,23,16),G((z-1198)/25)*G((ph-1.48)/.24))
    mask=maxf(mask,S(z-1288+.55*(y-4),4)*S(y+13,9)*S(ph-1.45,.27))
    # lock breaking the line at the temple
    mask=maxf(mask,S(z-1338+73*G((ph-1.19+.0012*(z-1281))/.136),2)*S(ph-.96,.13))
    hair-=scale(col(14,8,6),smooth((z-1346)/68))
    c-=scale(col(34,25,13),smooth((1231-z)/133)*S(y+110,70))
    
    return mix(c,hair,mask)
def millinery(t,u,v,x,y,z,nx,ny,nz,ao):
    # directional basket weave follows the tapered meridians
    a=2*pi*u
    top=S(v-.569,.012)
    p=u*28+.11*sin(a*3+v*7)
    q=v*13.6+.095*cos(a*4-v*4)
    i=p+q;j=p-q
    over=(((np.floor(i)-np.floor(j))%4)<2)*1.
    b=(i%1-.5)*(1-over)+(j%1-.5)*over
    l=(((np.floor(i)-j)%4-1)/2)*(1-over)+(((i-np.floor(j))%4-1)/2)*over
    l=abs(l)-.5
    shine=shinelight(nx,ny,nz)
    fibre=sin(b*52+.6*cos(28*l))+.6*sin(b*101+sin(12*l))
    weave=(.48-1.34*(b+.095)**2-.56*G((.5-abs(b))/.065)-.73*G((.5-abs(l))/.095)+.118*fibre+.094*over)
    c=col(236,176,80)+scale(col(32,43,38),(.34*shine+.68*nz-.31*nx-1.16*ao-.12+weave*1.32))
    c-=scale(col(36,32,14),S(.263-v,.017)*(.6+1.2*ao))
    c-=scale(col(47,41,24),G((v-.57)/.032))
    # tightly plaited edge
    w=(v-.278)/.049
    twist=54*u+.56*abs(w)
    bnd=col(241,177,77)+scale(col(34,43,34),.74*nz-.26*nx-.44*ny+.34*G(w/.4)-.47*G(((twist+.5)%1-.5)/.13)-1.4*G((abs(w)-.95)/.09)+.06*sin(41*twist))
    c=mix(c,bnd,S(1-abs(w),.103))
    w=(v-.638)/.047
    band=col(194,52,24)+scale(col(54,35,24),.6*shine-.24*nx+.11*cos(a*7)+.29*G((w-.46)/.52)-.94*G((abs(w)-.86)/.13)-ao)
    band+=scale(col(35,30,16),G((abs(w)-.65)/.09))
    c=mix(c,band,S(1-abs(w),.057))
    return c
def skinpaint(nx,ny,nz,ao):
    return col(196,90,51)+scale(col(53,40,28),.64*nz-.38*ny-.21*nx+.21-ao*.84)
def shade(nx,ny,nz,ao):
    return .59*nz-.23*nx-.18*ny+.31*shinelight(nx,ny,nz)-1.12*ao
def cotton(q):
    return col(69,147,45)+scale(col(64,73,27),q)
def rib(q,L):
    return col(171,202,59)+scale(col(56,47,32),q+.15*cos(L*2*pi)+.081*cos(L*4*pi)-.31*G(((L-.5)%1-.5)/.083))
def blouse(t,u,v,x,y,z,nx,ny,nz,ao):
    a=abs(x);q=shade(nx,ny,nz,ao)
    # shaded irregular diagonal folds rising out of the waist
    g=(z-760+13*sin(x/46+y*.046)-.24*a)
    q+=.26*S(z-829,105)-.42*G((z-716)/15)-.25*G((z-756)/36)-.12*G((z-827)/80)-.19*G((z-1057)/23)
    for d,w,b in [(g,12,.77),(z-831+.50*a+7*sin(x/36),11,.4),(z-860+(.33*x)+6*cos(x/28),27,.24)]:
        q+=b*(.67*G((d-14)/(w*1.43))-G(d/w))*smooth((a+18)/132)
    q-=.33*G((a-114)/22)*G((z-970)/75)+.18*G(x/45)*G((z-1026)/56)
    c=cotton(q)
    d=abs(x+2*sin(z*.023))
    fore=S(-y,10)
    c+=scale(col(29,37,13),fore*(-.41*G(d/3)+.29*G((d-6)/3))*S(z-787,40))
    collar=v*568-507
    collar-=fore*21*G(x/51)
    c-=scale(col(35,50,21),G((collar+7)/12))
    band=col(103,175,47)+scale(col(48,54,24),q+.45-.61*G((collar-3)/3)-.55*G((collar-37)/6))
    band+=scale(col(50,45,25),.70*G((collar-7)/3))
    c=mix(c,band,S(collar,1.9))
    # narrow split neck and folded facing
    slit=(z-972)*.28-a
    c-=scale(col(30,36,18),G((slit+16)/3)*fore*S(z-967,10))
    c+=scale(col(28,36,12),G((slit+8)/7)*fore*S(z-968,9))
    neck=skinpaint(nx,ny,nz,ao)-scale(col(54,38,30),.33+.72*G(slit/8)+.48*G((z-1110)/24))
    c=mix(c,neck,maxf(fore*S(slit,1.8),S(v-.981,.006)))
    # waistband, ties and bow
    b=(v*568-111)/19
    apron=aproncloth(x,y,z,q)
    c=mix(c,apron,S(-b-.81,.05))
    c-=scale(col(32,30,21),G((abs(b)-1.02)/.45))
    strip=col(154,78,37)+scale(col(51,40,26),q+.22+.35*b-.75*G((abs(b)-.89)/.12)+.57*G((abs(b)-.65)/.10))
    c=mix(c,strip,S(1-abs(b),.069))
    return backties(c,x,y,z)
def backties(c,x,y,z):
    a=abs(x)
    bx=1234+x/1.92;by=491-(z-695)/1.80
    bow=sample(bx.clip(1180,1288),by.clip(477,586))
    dx=a/1.96;dy=by-491
    bowmask=maxf(S(11-dx,2)*S(13-abs(dy),1.6),S(1-((dx-28)/23)**2-((dy-20-.52*(dx-28))/13)**2,.14))
    bowmask=maxf(bowmask,S(10-abs(dx-6-.187*dy),1.1)*S(dy-8,3)*S(76+3*np.sign(x)+.5*(dx-18)-dy,1.6))
    c=mix(c,bow,bowmask*S(y-33,20))
    return c
def sleeve(t,u,v,x,y,z,nx,ny,nz,ao):
    l=v*516-46;d=2*pi*u
    s=1 if t.endswith('R') else -1
    q=shade(nx,ny,nz,ao)
    # puff, double rolled hem, compression creases
    for b,w,k in [(l-15+1.5*cos(d),5,.42),(l-125+21*sin(d+1),11,.48),(l-172+13*sin(2*d-.4),7,.63),(l-200,9,.84)]:
        q+=(.63*G((b+14)/(w*1.7))-G(b/w))*k
    q-=.56*G((l+5)/24)+.20*G((l-155)/58)
    c=cotton(q+.095)
    c+=scale(col(37,37,19),stitch(l-23+2*cos(d),u*565))
    cuff=(l-232)/27
    h=shade(nx,ny,nz,ao)+.08+.18*G((cuff-.43)/.30)-.48*G((cuff+.06)/.14)-.53*G((abs(cuff)-.96)/.18)
    c=mix(c,rib(h,31*u),S(1.055-abs(cuff),.06))
    skin=skinpaint(nx,ny,nz,ao)
    skin-=scale(col(55,37,24),G((l-261)/17)+.29*G((l-379)/7))
    skin+=scale(col(33,24,12),.42*sin(d*4+.3)*S(l-408,19))
    return mix(c,skin,S(l-260,1.9))
def digits(t,u,v,x,y,z,nx,ny,nz,ao):
    s=1 if 'R' in t else -1
    c=skinpaint(nx,ny,nz,ao)
    c-=scale(col(26,18,11),G(sin((u-.125)*pi)/.15)*G((v-.37)/.035))
    c+=scale(col(30,19,12),.43*G((v-.63)/.34)-.68*G((v-.2)/.087))
    w=(u-(.52 if t.startswith('thumb') else .125))/.096
    d=(v-.70)/.114
    p=w**2+d**2
    nail=col(218,117,78)+scale(col(23,24,19),G((d-.31)/.35)-.38*w)
    c-=scale(col(41,28,15),G((p-1)/.31))
    return mix(c,nail,S(.91-p,.2))
def aproncloth(x,y,z,q):
    a=abs(x)
    fore=S(-y+23,10)
    side=(y-15)+.13*(z-624)
    # hem and edge binding
    panel= (z-381-18*(a/175)**2)
    placket=abs(x)-6-7*clip((574-z)/152)
    edge=minf(-side,minf(panel,placket))
    q1=q-.22-.41*G((z-666)/21)-.26*G(placket/14)+.16*G((panel-31)/58)
    q1+=.11*sin(x*.054+y*.023+z*.006)+.05*noise(x*.11+y*.08,z*.12)
    c=col(164,87,43)+scale(col(54,44,31),q1)
    c+=scale(col(42,33,19),-.91*G((edge-16)/3)+.55*G((edge-12)/3)+.28*G((edge-6)/6)-.92*G((edge-1)/3))
    c+=scale(col(57,44,21),stitch(edge-10,x+y+z))
    # twin patch pockets, rolled lip and corner bar tacks
    X=a-79;Y=z-516+4*cos(X*.042)
    A=abs(X)
    e=1-maxf(0,A-40)**2/15**2-maxf(0,abs(Y)-46)**2/15**2
    d=minf(55-A,61-abs(Y))
    d=minf(d,e*6)
    # projected leather shadow
    c-=scale(col(71,51,32),G((d+3)/8)*S(-y-61,20))
    pocket=col(168,88,44)+scale(col(57,42,26),q1-.39*G((Y-37)/7)+.35*G((Y-56)/5)-.36*G(d/6))
    pocket+=scale(col(44,34,22),.58*G((d-5)/3)-.49*G((d-9)/2)+1.9*stitch(d-8,X+Y,13))
    riv=sqrt((A-41)**2+(Y-48)**2)
    pocket=mix(pocket,col(222,150,69)+scale(col(50,48,25),.6*(Y-48)/6-.52*G((riv-6)/1.8)),S(7-riv,1.5))
    # stitched wheat sprig on the left pocket
    X1=-.90*X+.44*Y
    Y1=.44*X+.90*Y
    stem=G((X1-.05*Y1)/2.3)*S(29-abs(Y1+10),2)
    pocket=mix(pocket,col(249,173,68),stem*S(-x,5))
    for side in [-1,1]:
        for j in range(3):
            U=X1*side-8
            V=Y1-13*j+14
            k=(U*.77-V*.64)/5.8
            l=(U*.64+V*.77)/10.4
            dist=k*k+l*l
            pocket-=scale(col(84,64,38),G((dist-1)/.9)*S(-x,3))
            wheat=col(232,142,37)+scale(col(41,64,36),.76*l-.32*k+.72*G((l-.2)/.37))
            pocket=mix(pocket,wheat,S(1-dist,.31)*S(-x,3))
    pocket=mix(pocket,col(251,186,68),S(1-(X1/5.6)**2-((Y1-26)/11)**2,.23)*S(-x,3))
    c=mix(c,pocket,S(d,1.6)*S(-y-56,10))
    c-=scale(col(57,37,15),G((x-69-.11*(z-541))/38)*S(z-556,10)*S(-y-82,10))
    c-=scale(col(60,39,22),G((z-376)/12)*S(-y-26,12))
    c+=scale(col(46,28,11),G((Y-45)/2.6)*S(48-A,3)*S(-y-72,8))
    pant=trouser(x,y,z,q)
    p=mix(pant,c,S(edge,1.8)*S((a-12)-y,12))
    return backties(p,x,y,z)
def trouser(x,y,z,q):
    d=abs(x)-85
    for p,w in [(z-316+.29*d+12*sin(y/45),11),(z-264-.18*d-10*sin(y/39),9),(z-352-.25*d+10*sin(y/22),9)]:
        q=q+.34*(.69*G((p-14)/13)-G(p/w))
    q=q-.67*G((z-372)/24)-.38*G((z-237)/14)
    return col(139,90,43)+scale(col(54,40,22),q-.12-.45*G(y/3)*S(d,10))
def leg(t,u,v,x,y,z,nx,ny,nz,ao):
    q=shade(nx,ny,nz,ao)
    l=v*670
    c=aproncloth(x,y,z,q)
    c=mix(c,trouser(x,y,z,q),S(442-l,4))
    w=(l-250)/23
    r=rib(q-.53*G((abs(w)-.87)/.17)+.32*G(w/.68),u*20)
    c=mix(c,r,S(1-abs(w),.056))
    # chestnut leather with gold welt, toe caps and heel counter
    shine=shinelight(nx,ny,nz)
    q=q+.58*shine**6+.56*G((l-92)/23)*G((u-.48)/.084)-.78*G((l-225)/20)
    h=abs(u-.5)
    toe=maxf(l+54*(h/.227)**2-124,h*500-117)
    heel=l-94+58*((.5-h)/.206)**2
    seam=(h-.296)*550-6*cos(z*.04)
    vamp=col(86,41,28)+scale(col(51,31,22),q+.22*sin(l*.15+cos(2*pi*u)*3)*G((l-155)/26))
    vamp=mix(vamp,col(119,45,22)+scale(col(66,38,24),q),S(-toe,1.5))
    vamp=mix(vamp,col(125,59,34)+scale(col(52,37,26),q),S(-heel,1.5))
    for d,f in [(toe,x-y),(heel,x+y),(seam,l)]:
        vamp+=scale(col(44,27,16),.73*G((d+5)/4)-1.04*G(d/2.8)+1.51*stitch(d+8,f,12))
    vamp-=scale(col(35,23,17),G((l-42)/7))
    sole=col(59,31,26)+scale(col(28,22,19),q+.59*G((l-27)/3)-.7*G((l-33)/2)-.88*S(13-l,3)*S(cos(u*30*pi)-.3,.55))
    vamp=mix(sole,vamp,S(l-36,1.2))
    return mix(c,vamp,S(226-l,1.55))
def garnish(t,u,v,x,y,z,nx,ny,nz,ao):
    q=shade(nx,ny,nz,ao)
    if t.startswith('sole'):
        grooves=G(sin((y+abs(x-np.sign(x)*91)*.42)/8)/.43)
        return col(59,31,26)+scale(col(21,17,14),.23+q*.36-grooves)
    if t=='gusset':return backties(trouser(x,y,z,q),x,y,z)
    a=2*pi*u
    q+=.19*cos(a*2)+.34*G((v-.59)/.08)
    c=col(238,100,9)+scale(col(42,57,18),q+.19*sin(a))
    for i in range(6):
        p=v-.254-.059*i+.012*sin(a*2+i)
        c+=scale(col(43,37,17),(.74*G((p-.009)/.006)-G(p/.006))*G(np.sin(a-i*2.37)*2.2))
    leaf=col(121,164,20)+scale(col(67,68,17),q+.44*sin(a*3+.2)-.92*G((v-.723)/.05)-.57*G(sin(3*a)/.23))
    c=mix(c,leaf,S(v-.70,.007))
    lip=col(166,85,42)+scale(col(47,36,21),q+.62*G((v-.227)/.03)-.63*G((v-.259)/.015)-.36*G((v-.08)/.02))
    under=aproncloth(x,y,z,.75*q)
    lip=mix(under,lip,S(v-.113,.084))
    lip+=scale(col(55,34,21),.89*G((v-.238)/.009)-.5*G((v-.19)/.009)+.90*stitch((v-.19)*370,x+y))
    return mix(lip,c,S(v-.267,.006))
def paint(m):
    global src
    picture=bpy.data.images.load(os.path.abspath('concept.png'))
    picture.colorspace_settings.name='Non-Color'
    src=np.empty(1536*1024*4,dtype='f')
    picture.pixels.foreach_get(src)
    src=src.reshape(1024,1536,4)[::-1,:,:3]*255
    uv=makeuv(m)
    idx,params=raster(m,uv)
    img=np.zeros((1024,1024,4),dtype='f')
    rng=np.random.default_rng(4647)
    for i,(name,(x,y,w,h)) in enumerate(tiles.items()):
        b,a=np.where(idx==i+1)
        u=(a-x-5.5)/(w-12);v=(b-y-5.5)/(h-12)
        painter={'head':portrait,'ear':portrait,'hat':millinery,'body':blouse,'leg':leg,'arm':sleeve,'thumb':digits,'finger':digits}.get(name.rstrip('RL0123'),garnish)
        print(name,len(a),flush=True)
        p=params[b,a]
        p[:,3:6]/=np.maximum(.001,np.linalg.norm(p[:,3:6],axis=1))[:,None]
        c=painter(name,u,v,*p.T)
        fabric=1.3*noise(a,b)+rng.normal(0,1.8,size=len(a))
        c+=scale(col(1,.91,.83),fabric*(.46 if painter==portrait else 1))
        img[b,a,:3]=clip(c/255)
    # grow colors to protect all mip borders, including concave holes
    valid=idx>0
    for k in range(16):
        mask=valid.copy()
        for axis in range(2):
            for off in [1,-1]:
                fill=np.roll(valid,off,axis)&~mask
                img[fill]=np.roll(img,off,axis)[fill]
                mask|=fill
        valid=mask
    img[:,:,3]=1
    im=bpy.data.images.new('Orchard',width=1024,height=1024,alpha=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(img.ravel())
    path=os.path.abspath('tmp/wax.jpg')
    im.filepath_raw=path
    im.file_format='JPEG'
    bpy.context.scene.render.image_settings.quality=98
    im.save(quality=98)
    tex=bpy.data.images.load(path)
    mat=bpy.data.materials.get('wax')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    node=nodes.new('ShaderNodeTexImage');node.image=tex
    nodes.active=node
    mat.node_tree.links.new(node.outputs[0],next(n for n in nodes if n.type=='BSDF_PRINCIPLED').inputs[0])
    m.materials.append(mat)
