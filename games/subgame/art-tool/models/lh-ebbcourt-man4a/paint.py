import bpy
import numpy as np
from numpy import sin,cos,pi,exp,sqrt,maximum as maxi, minimum as mini
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import shape as m
import time,os
# Atlas design in absolute pixel units. Islands are 10px apart.
rect={'face':(5,5,476,350),'core':(491,5,528,350),'hair':(5,365,489,226),
      'jaw':(504,546,300,45),'nape':(814,546,205,45),'tie':(679,875,176,59)}
for i,S in enumerate(['R','L']):
    rect['pant'+S]=(504+i*263,365,252,171)
    rect['arm'+S]=(5+i*174,601,164,306)
    rect['shin'+S]=(353+i*163,601,153,211)
    rect['foot'+S]=(353+i*163,822,153,108)
    rect['ear'+S]=(865,875+i*76,154,66)
    rect['hand'+S]=(5+i*174,917,164,102)
    rect['thumb'+S]=(679+i*93,944,83,75)
    for a in range(4):rect['digit'+S+str(a)]=(353+i*163+40*a,940,30,79)
for i in range(3):rect['lock'+str(i-1)]=(679+i*117,601,106,264)
def ambient(mesh):
    # cosine-weighted sky accessibility. Falloff avoids hard occlusion from distant limbs.
    n=np.array([list(v.normal) for v in mesh.vertices])
    bvh=BVHTree.FromPolygons(m.P,m.F)
    t=np.arange(180);z=1-2*(t+.5)/len(t);r=np.sqrt(1-z*z)
    dirs=np.column_stack([cos(2.399963*t)*r,sin(2.399963*t)*r,z])
    ao=[]
    for p,normal in zip(m.P,n):
        x=Vector(p+normal*.8)
        vis=wt=0
        for light,dot in zip(dirs,dirs@normal):
            if dot<.015: continue
            wt+=dot
            hit=bvh.ray_cast(x,Vector(light),270.)[3]
            if hit is not None:vis+=dot*(1-hit/270.)**2.3
        ao.append(vis/max(wt,.1))
    return np.column_stack([m.P,n,ao])
def raster(mesh,attrs,scale):
    # Evaluate each texel at the corresponding position on the final triangulated mesh
    uv=mesh.uv_layers.new(name='Court')
    maps={}
    for name,(x,y,w,h) in rect.items():
        maps[name]=np.zeros((h*scale,w*scale,7),np.float32)
    for f in mesh.polygons:
        name=m.NAME[f.index]
        x,y,w,h=rect[name]
        uvmap=dict(zip(m.F[f.index],m.UV[f.index]))
        for li,k in zip(f.loop_indices,f.vertices):
            u,v=uvmap[k]
            uv.data[li].uv=((u*w+x)/1024,(v*h+y)/1024)
    mesh.calc_loop_triangles()
    for tri in mesh.loop_triangles:
        f=tri.polygon_index;name=m.NAME[f]
        x,y,w,h=rect[name]
        coords=np.array([uv.data[i].uv[:] for i in tri.loops])
        (a,b),(c,d),(e,g)=((coords*1024-(x,y))*scale)
        u0,v0=max(0,int(min(a,c,e))),max(0,int(min(b,d,g)))
        u1,v1=min(w*scale,int(max(a,c,e))+1),min(h*scale,int(max(b,d,g))+1)
        xx=np.arange(u0,u1,dtype=np.float32)[None,:]+(.5-a)
        yy=np.arange(v0,v1,dtype=np.float32)[:,None]+(.5-b)
        c-=a;d-=b;e-=a;g-=b
        den=c*g-e*d
        assert abs(den)>1e-5,(f,name,coords)
        l=(xx*g-yy*e)/den;k=(yy*c-xx*d)/den
        mask=(l>=-.00002)&(k>=-.00002)&(l+k<=1.00002)
        part=maps[name][v0:v1,u0:u1]
        if not mask.any():continue
        l=l[mask];k=k[mask]
        part[mask]=np.stack([1-l-k,l,k],axis=1)@attrs[list(tri.vertices)]
    return maps
def sat(x):return np.clip(x,0,1)
def smooth(x):
    a=sat(x);return a*a*(3-2*a)
def g(t):return exp(-t*t)
def step(a,x,w=.8):return smooth(.5+(x-a)*(.5/w))
def band(x,a,b,w=.8):return step(a,x,w)*step(x,b,w)
def stripe(d,w,blur=.7):return step(abs(d),w,blur)
def ellipse(x,y,w,h,s=1):
    return step(sqrt((x/w)**2+(y/h)**2),1,s/min(w,h))
def gauss(x,y,w,h):return g(x/w)*g(y/h)
def rgb(r,g,b):return np.stack(np.broadcast_arrays(r,g,b),axis=1)
def blend(c,a,b):
    if np.ndim(c)==1:c=c[:,None]
    return np.array(a)*(1-c)+np.array(b)*c
def color(a,b,t):
    return blend(sat(t),a,b)
def shade(lo,mid,hi,t):
    return color(color(lo,mid,t*2),hi,(t-.5)*2)
def begin(name,arr):
    global C,x,y,z,X,u,v,nx,ny,nz,occ,key,L,A,B,H
    key=name
    sel=arr[:,:,2]!=0
    sel|=arr[:,:,0]!=0
    Y,U=np.where(sel)
    u=(U.astype(np.float32)+.5)/arr.shape[1]
    v=(Y.astype(np.float32)+.5)/arr.shape[0]
    x,y,z,nx,ny,nz,occ=arr[sel].T
    loc=sqrt(nx*nx+ny*ny+nz*nz)+1e-6
    nx=nx/loc;ny=ny/loc;nz=nz/loc
    X=abs(x)
    # two broad warm sky lights, cool horizon, peach sand bounce
    A=nz*.84-ny*.43-nx*.29
    B=.74*nz+.61*ny+.37*nx
    H=sat(abs(nx)*.6+nz*.86-.18*ny)
    L=sat(.395+.40*A+.245*maxi(B,0)+.119*abs(ny)+.096*maxi(nx,0)-.77*occ)
    C=shade([86,36,43],[155,74,47],[214,125,75],L)
    add([17,6,4],g((nz+.77)/.48))
    add([27,20,15],H**4*.81)
    return sel
def ink(col,t):
    global C
    C=color(C,col,t)
def add(col,t):
    global C
    C=C+t[:,None]*np.asarray(col)
def fold(dist,sigma,alpha,light=(25,18,13),dark=(36,20,18)):
    add(-np.array(dark),g(dist/sigma)*alpha)
    add(light,g((dist-sigma*1.24)/(sigma*1.18))*alpha)
def visage():
    # warm honey light across the face
    front=step(-15,-y,64)
    add((19,9,4),front*step(1346,z,20)*step(X,150,27))
    ink([69,22,28],gauss(X-67,z-1521,62,41)*.64*front)
    add([54,20,11],gauss(X-79,z-1467,45,28)*front)
    ink([211,54,35],gauss(X-92,z-1460,48,21)*front*.41)
    add([21,12,5],gauss(X-28,z-1581,74,47)*front)
    add([32,16,7],gauss(X-22,z-1380,39,14)*front)
    # hairline warmth and soft occlusion
    ink([80,33,28],(g((v-1)/.06)+.66*g((abs(u-.5)-.5)/.037)*step(1495,z,17))*.78)
    wisps=.012+.008*cos(2*pi*u*6)+.002*cos(2*pi*u*54)
    ink([46,23,27],.87*step(1-wisps,v,.006))
    ink([52,24,24],.86*step(.5-wisps,abs(u-.5),.005)*step(1502,z,10))
    # faint freckles dusted over bridge
    for a,b,r in [(83,1463,2.1),(91,1456,1.5),(105,1461,2.1),(96,1468,1.7),(76,1459,1.2),(62,1463,1.1),(39,1466,1.25),(27,1469,1.3),(14,1472,1.35),(113,1467,1.25)]:
        ink([99,36,26],.78*ellipse(X-a,z-b-sin(x*6)*.4,r,r,.86)*front)
    # expressive brows, more lifted on the left
    a=(X-67)/40
    line=1565+14*(1-a*a)+3*a-3*sin(x*.021)
    d=z-line
    thick=(8.4-2.7*a)*sqrt(sat(1-(a*.96)**4))
    ink([91,32,27],g((d+3)/13)*band(a,-1,1,.19)*.36*front)
    brow=stripe(d,thick,.92)*stripe(a,1,.015)*front
    ink(shade([34,15,23],[53,22,22],[93,40,29],d*.052+.45),brow)
    add([17,8,5],brow*g((d-4)/1.3))
    # eyes are tapered toward nose and raised at outer corner
    a=(X-66.5)/42.2
    q=1-sat(a*a)
    mid=1505+6.0*a+1.2*sin(x*.024)
    hi=mid+30*q**.71
    low=mid-19.7*q**.68
    edge=band(a,-.995,1,.024)*front
    # soft makeup and accented lids
    ink([85,28,28],g((z-hi-4)/15)*edge*.68)
    ink([249,148,83],g((z-hi-10)/5.3)*edge*.69)
    ink([49,17,23],g((z-hi-15)/2.1)*edge*.73*g((a-.1)/.78))
    ink([251,151,87],g((z-low+4)/3.7)*edge*.7)
    ink([76,24,27],g((z-low)/2.1)*edge*.96)
    eye=edge*band(z,low,hi,.74)
    sclera=shade([157,91,74],[248,211,164],[255,248,222],.99-.39*abs(a)**2-.82*g((z-hi)/10)-.11*g((z-low)/4))
    ink(sclera,eye)
    # limbal ring, rich amber irises, soft pupil shadow
    xx=X-62; zz=z-1509-1.3*sin(x*.024)
    r=sqrt((xx/24)**2+(zz/26)**2)
    iris=step(r,1,.035)*eye
    ink([39,15,25],iris)
    radial=np.arctan2(xx,zz)
    ring=sat(.44-zz/43+.05*sin(24*radial)-.12*g((r-.44)/.25))
    ink(shade([50,22,28],[98,44,25],[212,120,42],ring),iris*step(r,.865,.048))
    ink([255,183,69],iris*g((r-.743)/.082)*sat(-zz/22)*.67)
    ink([30,14,24],ellipse(xx,zz-1,14.9,18,1)*eye)
    ink([23,12,28],g((z-hi)/11)*eye*.62)
    # eyelashes with outer flicks
    w=(4.6+2.4*a)*q**.18
    ink([36,14,22],stripe(z-hi-1.9,w,.77)*edge)
    for xc,yc,dx,dy,w in [(96,1527,24,8,5),(100,1522,25,4,4.7),(105,1517,14,1,2.4)]:
        t=(X-xc)/dx
        ink([37,14,22],stripe(z-(yc-6*t+dy*t**2+4*t**4),w*(1.3-t),.8)*band(t,0,1,.04)*front)
    ink([50,16,20],stripe(z-low-.75,1.5+1.9*sat(a),.6)*edge)
    glare=xx+7*np.sign(x)
    add([84,86,72],gauss(glare,zz-9,10,10)*eye)
    ink([255,255,250],ellipse(glare,zz-9,5.6,6.5,.75)*eye)
    ink([255,253,205],ellipse(xx-8*np.sign(x),zz+9,2.7,2.5,.84)*eye)
    # soft nose and tip
    ink([86,26,21],gauss(X,z-1443,28,6)*.66*front)
    add([43,24,12],gauss(X,z-1463,12,10)*front)
    add([75,55,31],gauss(X-3,z-1464,6,2.9)*front)
    ink([82,24,20],ellipse(X-14.8,z-1446-.9*sin((X-9)/3),5.8,2.2,1.22)*front)
    add([35,17,9],gauss(X-22,z-1454,6,4)*front)
    # open smile, lip planes, dimples, teeth and tongue
    t=X/61.5
    top=1417.5+10*t**2+1.9*sin(x/41)
    bottom=1385+42.5*t**2.32+1.9*sin(x/41)
    bounds=step(t,1,.024)*front
    ink([91,27,23],gauss(X-57,z-1426,12,10)*.8*front)
    ink([85,27,24],gauss(X,z-1376,40,6)*.75*front)
    ink([139,39,31],band(z,bottom-7,top+5+2*g((X-10)/9))*bounds)
    ink([233,98,70],stripe(z-bottom+4.3,4.4,1.4)*bounds*(1-t**2))
    ink([253,161,101],gauss(X-6,z-bottom+4,21,1.65)*front)
    mask=band(z,bottom,top,.88)*bounds
    ink(shade([112,29,32],[69,17,29],[44,12,22],(z-1386)/28),mask)
    ink([223,81,70],mask*step(z,1394-.008*X**2,1.35))
    dent=top-12.8+7*t**2+1.5*g((X-19)/1.7)+2*g((X-38)/1.7)+.8*g(X/1.3)
    ink(shade([159,79,52],[255,222,163],[255,248,214],.99-.59*t*t-.72*g((z-top)/3.8)),mask*step(dent,z,.73)*step(t,.86,.03))
    ink([72,16,27],stripe(z-top-1,1.7,.9)*bounds)
    ink([82,25,26],gauss(X-60,z-1428,4,4)*front)
def coiffure():
    global C
    if key=='hair':
        # thick swept flat twists and finer individual comb strokes
        t=v
        k=13*u+.05*sin(16*t+u*2*pi*5)
        width=sin(k*pi)**2
        diag=t*12+.4*cos(k*pi*2)+.17*sin(k*pi*2)+.1*sin(2*pi*u)
        detail=sin(2*pi*diag)
        sheen=g((v-.29+.046*cos(2*pi*k)+.063*sin(u*6*pi))/.085)
        f=sat(.28+.63*L+.29*(width-.62)+.057*detail-.26*g(v/.10)-.22*g((1-v)/.11)-.29*occ)
        C=shade([20,12,23],[43,22,31],[84,42,53],f)
        add([46,23,21],sheen*(.23+.72*width)*(.5+L))
        add([24,11,8],(width-.56)*g((v-.55)/.31))
        add([25,13,9],g((detail-.76)/.35)*width*(.25+L)*g((v-.36)/.38))
        add([-17,-10,-6],g((detail+.83)/.32)*width*(.29+L))
        add([9,6,4],(sin(79*k+detail*1.6)+sin(k*41+3*t))*.39*width)
        ink([29,14,24],g((sin(k*pi))/.23)*.62)
    elif key=='tie':
        a=v+.023*sin(4*pi*u)
        f=L+.21*g((a-.41)/.22)-.20*g(a/.19)-.26*g((1-a)/.22)
        C=shade([7,64,74],[11,174,181],[105,250,231],f)
        add([50,48,36],g((a-.29)/.064))
        fold((a-.72),.05,.75)
    else:
        # Alternating ribbons of reflected light run around each sculpted lock
        side=int(key[-2:]) if key[-2]=='-' else int(key[-1])
        phase=u*2+3.92*v+.115*sin(2*pi*u+.3)+.079*sin(v*18+side)+.15*side
        k=cos(2*pi*phase)
        value= .18+.63*L+.206*k-.145*g((k+1)/.32)-.3*occ-.12*g(v/.1)
        C=shade([22,12,23],[56,27,38],[113,58,63],value)
        add([53,18,22],g((k-.74)/.58)*(.2+.63*L)*g((v-.51)/.5))
        add([14,9,9],(sin(64*phase+6*v)+sin(110*phase))*.29)
        ink([23,11,20],g((v-.713)/.035)*.65)
        gold=shade([120,48,12],[231,138,12],[255,220,56],.26+.61*L+.23*sin(6.28*u*3+.55)+.21*cos(2*pi*u))
        ink(gold,band(v,.711,.935,.004))
        add([96,79,55],(g((v-.745)/.009)+.7*g((v-.864)/.01))*(1-.62*occ))
        ink([106,44,23],g((v-.896)/.016)*.68)
        add([69,89,79],g(((u+.12)%1-.46)/.035)*band(v,.72,.88,.007))
def shorts():
    global C
    C=shade([56,16,37],[127,30,57],[193,54,74],.085+.78*L-.38*occ)
    add([22,4,3],g((X-110)/53)*g((y+106)/72))
    if key=='core':
        ink([54,12,32],g((z-831)/26)*.72)
        ink([60,16,37],stripe(y+4,8,2)*step(145,X,7))
        ink([231,110,103],stripe(y+4,3.5,1.1)*step(145,X,7)*sat((841-z)/37))
        fold(z-724-.68*X,16,.78*sat(1-X/124))
        fold(z-769-.44*X,13,.75*g((X-90)/66))
        fold(z-761+.33*X,9,.95*g((X-56)/54))
        ink([61,16,31],g(x/2.6)*.81)
        add([35,18,13],g((X-5)/1.6))
    else:
        # draped pull folds and side seam
        a=X-110
        fold(z-667+.49*a,12,.76*g((a+21)/73))
        fold(z-630-.51*a,16,.8*g((a-32)/91))
        fold(z-590-.0021*a*a-.22*a,11,.64*g((a+59)/63))
        add([19,10,9],g((a-40+10*cos(z*.027))/18)*sat(.74+ny*.24))
        # graphic hibiscus-reef stripe laid out in pattern space
        hem=(.94-v)*276
        side=step(145,X,7)
        ink([60,16,37],stripe(y+4,8,2)*side)
        ink([231,110,103],stripe(y+4,3.5,1.1)*side)
        trim=shade([111,32,53],[198,67,72],[255,134,97],L)
        ink(trim,band(hem,2,48,1))
        add((35,23,22),g((hem-46)/1.3)+.65*g((hem-7)/1.5))
        ink([80,15,40],g((hem-2)/1.55)*.7)
        triangle=1-abs((u*14+.5)%1-.5)*2
        ink(shade([148,64,57],[255,160,116],[255,231,175],.19+.78*L),band(hem,11,11+32*triangle,1.15))
        ink([54,13,29],step(v,.942,.007)*0+step(.94,v,.008)*.69)
        # curling breaker, with two strokes of surf
        if key=='pantR':
            b=x-120;h=z-598
            wavecol=shade([194,85,64],[250,149,105],[255,226,158],L+.19)
            rad=sqrt((b-16)**2+(h+1)**2)
            big=step(rad,29,1.3)
            slope=step(h,27-((b-11)/9)**2,1.2)*step(b,17,1)
            low=step(-25+.35*(b+40)-.008*(b+6)**2,h,1)
            curl=maxi(big,slope*low)
            curl*=step(17.4,sqrt((b-25)**2+(h+6)**2),1.1)
            curl=maxi(curl,ellipse(b-37,h+4,7.7,8.2,1.1))
            curl*=step(-55,b,3)
            curl=maxi(curl,stripe(h+37+5*sin((b+10)*.068)-.033*b,4*sat(1-(b/57)**2),1.2)*stripe(b,56,1))
            curl=maxi(curl,ellipse(b-48,h-22,4,4))
            ink(wavecol,curl*step(y,-18,5))
def jersey():
    global C
    add([20,9,4],g((z-1240)/61)*g((y+32)/55))
    base=C.copy()
    shorts()
    pant=C.copy()
    side=abs(nx)
    C=shade([158,29,39],[240,67,43],[255,128,69],L+.025)
    add([22,24,10],g((z-1111)/71)*g((X-60)/99)*step(y,0,30))
    add([16,6,4],g((X-61)/64))
    # tension diagonals from the side and bottom, each paired with a lit roll
    a=x*np.tanh(y*.038)
    fold(z-(942-.28*a+.0009*a*a),13,g((a-44)/87),[29,30,17],[58,25,14])
    fold(z-(932+.40*a+.0012*a*a),10,.99*g((a+91)/54),[20,22,16],[51,20,12])
    fold(z-(892-.21*a-.0013*a*a),11,.79*g((a-10)/125),[22,21,12],[55,22,14])
    fold(z-(985+.31*a),9,.78*g((a+56)/50))
    fold(z-(989-.17*a),9,.56*g((a-122)/49))
    fold(z-1060-.19*X,9,g((X-120)/32)*.68)
    # rib knit neck, armhole and hem bindings
    collar=mini(89-sqrt((x*1.13)**2+(y+6)**2),z-1150)
    armpit=104+maxi(0,1180-z)**2*.005
    d=armpit-X+.0022*(z-1215)**2
    d=mini(d,500)
    # sides widen below the upper arm
    hem=(v-.183)*717
    stripe1=z-1020+8*(X/165)**2
    cream=shade([164,84,71],[255,217,172],[255,250,213],L+.09)
    ink([122,40,30],g((hem-30)/7)*.69+g((stripe1+2)/7)*.68+g((stripe1-34)/6)*.76)
    ink(cream,band(hem,-3,31,1)+band(stripe1,0,31,1))
    add([34,32,22],g((hem-27)/1.75)+g((stripe1-28)/1.6))
    ink(pant,step(hem,-3,1.2))
    # edges of the tank, scoop neckline
    D=mini(-collar,d)
    ink([135,38,28],g((D-12)/5)*.66)
    ink(cream,band(D,0,10,1))
    add([30,28,22],g((D-3)/1.7))
    ink(base,step(D,0,1))
    ink([105,36,28],step(D,0,1)*g(D/5)*.47)
    # tiny back badge, a sunset on water
    a=z-1170
    badge=ellipse(x,a,21,21)*step(3,a,1)
    badge=maxi(badge, stripe(a+2-3*sin(x*.14),2.8,1)*stripe(x,26,1))
    badge=maxi(badge,stripe(a+12-3*sin(x*.14),2.5,1)*stripe(x,17,1))
    ink(cream,badge*step(0,y,1))
def limb():
    global C
    if key.startswith('ear'):
        ink([119,44,33],.65*step(.42,v,.19))
        add([28,16,8],g((v-.34)/.14))
        ink([214,107,61],gauss(y+19,z-1469,7,12)*.79)
        add([29,18,10],g((v-.48)/.033)*step(1481,z,13))
        add([-49,-21,-9],g((v-.76)/.134))
    if key.startswith('arm'):
        add([25,13,8],g((z-1240)/61)*g((y+32)/55))
        add([17,9,6],g((z-904)/65)*g((y+42)/24))
        add([-24,-11,-8],g((z-975)/14)*g((y+45)/20))
        d=(v-.86)*615
        ink([100,42,32],g((d-32)/42)*.77)
        warp=.5+.5*cos(u*pi*90)
        ink(shade([145,73,55],[251,208,157],[255,247,217],L+.137*warp+.025),band(d,.8,66,.95))
        ink([177,91,61],(g((d-8)/1.28)+g((d-57)/1.46))*.82)
        add([31,27,17],g((d-13)/2.7)+g((d-52)/2.7))
    if key.startswith('digit') or key.startswith('thumb'):
        add([-19,-9,-5],g((v-.24)/.19))
        add([28,10,5],g((v-.88)/.26))
        ink([120,49,28],.44*g((v-.48)/.03))
        if key.startswith('digit'):
            ink([244,162,110],ellipse(u-.25,v-.805,.083,.104,.021)*.69)
    if key.startswith('shin'):
        add([-30,-13,-7],g((z-479)/41))
        add([28,14,9],g((z-428)/23)*g((y+61)/25))
        add([-22,-12,-6],g((z-398)/16)*g((y+49)/13)*.47)
        add([23,13,8],g((X-133)/31)*g((z-301)/91)*g((y+39)/26))
    if key.startswith('foot'):
        add([21,11,6],g((y+88)/65)*step(z,64,16))
        ink(shade([148,65,47],[209,112,75],[251,176,111],.29+.23*g((y+122)/55)+.3*g((y-29)/47)),.76*step(z,13,6))
        add([19,9,6],gauss(X-134,y-37,37,30))
        # painted toe divisions sweep around the front
        for a in (119,141,161,177):
            d=X-a+.082*(y+150)-2*sin(z*.084)
            mask=step(y,-115+(a-140)*.05,13)*step(X,190,12)*step(9,z,4)
            add([-73,-37,-23],mask*g(d/2.7))
            add([43,26,15],mask*g((d-5)/3.4))
        for a,h,w in [(104,-134,8),(132,-148,7),(152,-145,6),(170,-139,5),(184,-121,4)]:
            ink([239,165,113],ellipse(X-a,y-h,w,7,2)*.82*step(23,z,3))
def bake(mesh,scale=2):
    start=time.time()
    attrs=ambient(mesh)
    maps=raster(mesh,attrs,scale)
    img=np.zeros((1024,1024,4),np.float32)
    print('raster',time.time()-start)
    for name,arr in maps.items():
        mask=begin(name,arr)
        if name=='face':visage()
        elif name=='hair' or name=='tie' or name.startswith('lock'):coiffure()
        elif name=='core':jersey()
        elif name.startswith('pant'):shorts()
        else:limb()
        if name=='core' or name.startswith('pant'):
            add([3.2,2.6,1.9],sin(1010*u)*sin(844*v))
        dest=np.zeros((*arr.shape[:2],4),np.float32)
        dest[mask,:3]=C
        dest[mask,3]=1.
        U,V,w,h=rect[name]
        img[V:V+h,U:U+w]=dest.reshape(h,scale,w,scale,4).mean(axis=(1,3))
    print('paint',time.time()-start,'coverage',img[:,:,3].mean())
    img[:,:,:3]/=maxi(.0001,img[:,:,3:])
    for i in range(7):
        # grow island colors for mips
        occupied=img[:,:,3]>0
        for axis,sign in [(0,1),(0,-1),(1,1),(1,-1)]:
            move=np.roll(occupied,sign,axis=axis)&(img[:,:,3]==0)
            row,col=np.where(move)
            img[move]=img[(row-sign*(axis==0))%1024,(col-sign*(axis==1))%1024]
    img[:,:,3]=255
    im=bpy.data.images.new('Paint',width=1024,height=1024,alpha=False)
    im.pixels.foreach_set(np.clip(img/255,0,1).ravel())
    im.file_format='PNG';im.filepath_raw=os.path.abspath('tmp/paint.png');im.save()
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=98
    im.save_render(os.path.abspath('tmp/court.jpg'),scene=sc)
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    return bpy.data.images.load(os.path.abspath('tmp/court.jpg'))
