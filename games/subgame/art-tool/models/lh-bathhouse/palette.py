"""Painted base colour. Rasterise the artist's UV charts, bake ambient occlusion,
then paint in millimetre space so that motifs travel through the seams."""
import bpy, mathutils, os, math
import numpy as np
from math import pi
from numpy import exp,sqrt,cos,sin,arctan2 as atan, minimum as mn, maximum as mx
from mathutils import Vector

def occlusion(me,xyz,normals):
    tree=mathutils.bvhtree.BVHTree.FromPolygons(xyz,[t.vertices[:] for t in me.loop_triangles],all_triangles=True)
    a=np.arange(104)*2.39996323
    z=np.linspace(-.99,.99,len(a))
    r=np.sqrt(1-z*z)
    dirs=[Vector(t) for t in zip(r*cos(a),r*sin(a),z)]
    shadow=[]
    for p,n in zip(xyz,normals):
        N=Vector(n);o=Vector(p)+N*.9
        occ=total=0
        for d in dirs:
            dot=d.dot(N)
            if dot<=0: continue
            total+=dot
            hit=tree.ray_cast(o,d,230)[3]
            if hit is not None:occ+=dot*(1-hit/230)**1.7
        shadow.append(occ/total)
    return np.array(shadow)

def bake(me,regions,res=1024):
    me.calc_loop_triangles()
    xyz=1000*np.array([v.co[:] for v in me.vertices])
    normals=np.array([v.normal[:] for v in me.vertices])
    ao=occlusion(me,xyz,normals)
    prop=np.column_stack((xyz,normals,ao))
    uu=np.array([d.uv[:] for d in me.uv_layers.active.data])*res
    coords=np.zeros((res,res,7),np.float32)
    mask=np.zeros((res,res),np.int16)
    names=['-']+list(dict.fromkeys(regions))
    overlaps=0
    for t in me.loop_triangles:
        pts=uu[list(t.loops)]
        a,b,c=pts
        low=np.ceil(pts.min(0)-.5).astype(int)
        high=np.floor(pts.max(0)-.5).astype(int)
        u=np.arange(low[0],high[0]+1)+.5
        v=np.arange(low[1],high[1]+1)[:,None]+.5
        e,f=b-a;c1,c2=c-a
        d=e*c2-f*c1
        if abs(d)<.0001:print('zero uv',t.index); continue
        U=((u-a[0])*c2-(v-a[1])*c1)/d
        V=(e*(v-a[1])-f*(u-a[0]))/d
        j,i=np.nonzero((U>=-1e-7)&(V>=-1e-7)&(U+V<=1.0000001))
        if not len(i):continue
        a,b,c=prop[list(t.vertices)]
        u=U[j,i,None];v=V[j,i,None]
        I=i+low[0];J=j+low[1]
        overlaps+=((mask[J,I]>0)&(u[:,0]>.0001)&(v[:,0]>.0001)&((u+v)[:,0]<.9999)).sum()
        mask[J,I]=names.index(regions[t.polygon_index])
        coords[J,I]=a+(b-a)*u+(c-a)*v
    print('UV coverage',np.count_nonzero(mask)/res**2,'conflicts',overlaps)
    canvas=np.zeros((res,res,3),dtype=np.float32)
    for k,name in enumerate(names[1:],1):
        j,i=np.nonzero(mask==k)
        if not len(i):continue
        canvas[j,i]=paint(name,*coords[j,i].T,(i+.5)*1024/res,(j+.5)*1024/res)
    # bleed colours to the nearest empty texels, including down-mip guards
    valid=mask>0
    for j in range(8):
        orig=valid.copy()
        for y,x in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            m=(~valid)&np.roll(orig,(y,x),(0,1))
            yy,xx=np.nonzero(m)
            canvas[yy,xx]=canvas[(yy-y)%res,(xx-x)%res]
            valid|=m
    canvas[~valid]=(47,44,61)
    if res==2048:canvas=canvas.reshape(1024,2,1024,2,3).mean((1,3))
    img=bpy.data.images.new('Indigo Cotton',1024,1024,alpha=False)
    rgb=np.clip(canvas/255,0,1)
    out=np.ones((1024,1024,4),np.float32)
    out[:,:,:3]=rgb
    img.pixels.foreach_set(out.ravel())
    img.update()
    img.file_format='JPEG'
    img.filepath_raw=os.path.abspath('tmp/cotton.jpg')
    img.save(quality=98)
    return bpy.data.images.load(img.filepath_raw)
def sat(x):return np.clip(x,0,1)
def smooth(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def g(x):return exp(-mn(12,x*x))
def G(x,y):return g(x)*g(y)
def ink(x,b=1.1):return smooth(b,-b,x)
def dist(x,y,a,b=None,p=2):
    if b is None:b=a
    return ((abs(x/a)**p+abs(y/b)**p)**(1/p)-1)*mn(a,b)
def dim(c):return np.asarray(c,dtype=np.float32)
def C(s):return dim(list(bytes.fromhex(s))) if type(s)==str else dim(s)
def mix(a,b,t):return C(a)+(C(b)-C(a))*sat(t)[...,None]
def add(a,b,t):return C(a)+C(b)*np.asarray(t)[...,None]
def grain(x,y,z):
    return (sin(x*1.145+y*.31+z*.45)+cos(x*.777-y*1.24+z*1.34)+
        sin((x+y)*.68-z*.83)*cos(y*.62+x*1.7-z*1.5)+.6*sin(2.67*y+x*1.86+z*2.3))
def paint(name,x,y,z,nx,ny,nz,ao,u,v):
    length=sqrt(nx*nx+ny*ny+nz*nz)+.00001
    nx/=length;ny/=length;nz/=length
    X=abs(x)
    grainy=grain(x,y,z)
    key=.72*nz-.34*nx-.15*ny
    rim=smooth(.5,1,-nx)*smooth(-.4,.55,nz)
    bounce=smooth(-.2,-1,nz)*(.48+.5*nx)
    d=sat(.53+.46*key+.1*rim-.76*ao)
    def finish(c,strength=1):
        return add(c,(1,1,.96),grainy*strength)
    def skin():
        base=mix('c06a49','ffb571',smooth(.02,.56,d))
        base=mix(base,'ffe2a5',smooth(.46,1,d))
        base=add(base,(16,7,2),bounce)
        return mix(base,'94422f',ao*.68)
    if name in ('face','ear','chin'):
        c=skin()
        if name=='ear':
            R=sqrt(((u-np.where(u<940,895,980))/38)**2+((v-258)/72)**2)
            c=mix(c,'bf542d',.65*g(R/.58))
            c=add(c,(32,21,11),g((R-.57)/.12))
            earX=(u-np.where(u<940,895,980))/38
            earY=(v-258)/72
            c=mix(c,'f98952',.31*smooth(.95,.73,R))
            c=mix(c,'a54428',.49*G((earX+.07)/.31,(earY-.09)/.35))
            c=mix(c,'ffb672',.74*G((earX+.26)/.24,(earY+.13)/.21))
            c=add(c,(24,21,13),g((R-.585)/.081)*smooth(-.32,.61,earY))
            return finish(c)
        if name=='chin':return finish(c)
        # Airbrushed cheek colour with tiny reflected highlights and hatched strokes
        side=G((X-128)/53,(z-1104)/38)*smooth(0,-100,y)
        c=mix(c,'ff673c',side*.9)
        c=mix(c,'ff9c5d',G((X-114)/96,(z-1112)/81)*.17)
        for i in range(4):
            xx=X-114-i*9;h=z-1102+2*sin(i*2.)
            c=mix(c,'dc5030',G((xx-h*.58)/1.6,h/9)*.58)
        c=mix(c,'ffe1a2',G((X-131)/7,(z-1116)/2.7)*.86)
        # caramel button nose, lit lip underneath
        a=X;b=z-1115
        c=mix(c,'a83820',G(a/23,(b+14)/6)*.53)
        r=dist(a,b,18,15,2.18)
        c=mix(c,mix('c9512c','ff9e52',smooth(-15,8,b)),ink(r,2)*.89)
        c=mix(c,'ffe8ad',ink(dist(x+5,b-7,4.1,2.2)))
        # open smile with curved corners
        h=z-1068
        sn=X/60
        hi=h-6-10*sn**2
        lo= -h-44*sqrt(sat(1-sn**2))+8*sn**2
        mouth=mx(mx(hi,lo),X-60)
        corner=dist(X-55,h-12,5.2,5.8)
        mouth=mn(mouth,corner)
        c=add(c,(16,18,9),G(X/42,(h+49)/7))
        c=mix(c,'ab3924',.56*g(mx(mouth,0)/5))
        c=mix(c,'88301d',ink(mouth-1.4))
        cavern=mix('461622','a43a32',smooth(6,-34,h))
        tongue=mn(dist(x-12,h+40,35,19),dist(x+12,h+40,35,19))
        cavern=mix(cavern,mix('e76550','ff9a70',g((h+31)/9)),ink(tongue))
        tooth=dist(x,h-7,26,14,3.2)
        cavern=mix(cavern,mix('fff4d7','cc876b',smooth(-5,5,h)),ink(tooth))
        cavern=mix(cavern,'c3836d',.43*g(x/1.1)*smooth(0,-7,h)*ink(tooth))
        c=mix(c,cavern,ink(mouth+.8))
        # oval inked eyes. deep warm iris, lower amber crescent, two catchlights
        ex=X-78+(z-1153)*.03;ez=z-1152
        eye=dist(ex,ez,23,41,2.28)
        c=mix(c,'aa4f2c',G(ex/35,(ez-14)/46)*.46)
        c=add(c,(25,26,19),G(ex/24,(ez+42)/5))
        c=mix(c,'b6532e',g(eye/3.1)*.49)
        c=mix(c,'371920',ink(eye-1))
        iris=mix('221823','8f4e27',smooth(4,-37,ez))
        iris=add(iris,(65,41,11),G((ex-2)/14,(ez+32)/7))
        iris=mix(iris,'201421',ink(dist(ex,ez-4,15.4,28)))
        iris=add(iris,(54,33,23),G((ex+3)/23,(ez-20)/12))
        iris=mix(iris,'fff8e5',ink(dist(ex+6,ez-19,6.7,8.4)))
        iris=mix(iris,'ffd996',ink(dist(ex-9,ez+22,3.3,3.9)))
        c=mix(c,iris,ink(eye+2.5))
        # brush-shaped brows
        ax=(X-82)/35
        by=z-1224+12*ax**2+1*ax
        brow=dist(X-82,by,34,11-3*np.clip(ax,-1,1),2.2)
        c=mix(c,'9a4926',ink(brow-3,3)*.51)
        c=mix(c,'2a1720',ink(brow))
        c=add(c,(43,25,19),g((by-4)/4)*ink(brow+3))
        return finish(mix(skin(),c,smooth(-35,-109,y)),.94)
    if name=='hair':
        # directional painted locks. Spiral the grain to follow the swept crown
        a=(u-6)/1012*36-18
        t=(v-345)/181
        k=a+.14*sin(t*6+a*.87266)+.086*cos(t*12+a*.3491)+.24*sin(t*4.7+a*1.0472)*smooth(7,13,abs(a))
        p=np.interp(k,[-18,-15,-12,-9,-6.8,-5.1,-2.15,1.96,5.6,8.1,10.6,13.3,15.6,18],np.arange(14))
        lock=sin(pi*p)**2
        fine=sin(k*12+cos(2*t+k*3))+cos(k*24+t*6)+.55*sin(k*48-t*9)
        spec=g((t-.55-.03*sin(k*3)-.069*cos(k*1.5))/ .122)
        high=g((t-.57-.028*sin(k*5)-.06*cos(k*1.5))/.052)
        edge=sin(2*pi*p)
        c=mix('180f1b','50312b',.15+.68*d+.24*lock+.12*edge-ao*.49)
        c=add(c,(42,26,20),spec*(.16+.73*lock+.22*edge))
        c=add(c,(36,25,17),high*lock*sat(.7-fine*.4))
        c=add(c,(10,6.2,4.6),fine*(.15+.36*lock+.4*spec))
        c=add(c,(74,39,15),rim*.77*(.2+.8*lock))
        c=add(c,(16,11,9),g((t-.46-.08*cos(k*2))/.031)*sat(sin(k*16)+.27)*lock)
        c=add(c,(22,12,8),g((t-.27)/.22)*lock*sat(cos(k*4)))
        c=mix(c,'201321',smooth(.23,0,t)*.33)
        c=mix(c,'100d17',g(sin(pi*p)/.158)*.56+ao*.5)
        # broken warm bounce strokes on the upper third
        glint=G((t-.63-.03*cos(2.5*k))/.093,(k+5.9)/3.1)+G((t-.62-.03*cos(3*k))/.115,(k-12.7)/2.9)
        c=add(c,(75,39,16),glint*(.36+.74*lock)*sat(.78+.36*sin(19*k+1.5*sin(8*t))))
        c=add(c,(17,9,6),g((t-.51)/.18)*sat(.45+.33*fine)*lock)
        c=mix(c,'1c101a',g((1-t)/.103)*.55)
        return finish(c,.73)
    if name=='cloth':
        band=mn(abs(x-44)-10,abs(x-89)-9)
        cream=mix('b39b91','fff7e5',smooth(.04,.63,d))
        blue=mix('36568d','7fbcee',d)
        c=mix(cream,blue,ink(band))
        c=mix(c,'613d31',.39*g((z-1438)/3.8))
        c=add(c,(9,9,10),g((z-1453)/5))
        c=mix(c,'826756',.24*g((abs(x)-126)/1.9)*smooth(1399,1412,z))
        c=add(c,(4,4,4),sin(1.46*x-1.3*z+1.21*y)*cos(x*1.6-z))
        return finish(c,3.7)
    if name in ('fist','wrist','thumb','thumbtip'):
        c=skin()
        if name=='fist':
            r=sqrt((X-322)**2+(z-416)**2)
            c=mix(c,'8a3926',smooth(30,14,r)*np.where(x<0,.54,.07))
            finger=mx(smooth(431,397,z),smooth(312,292,X)*smooth(457,422,z))
            for q in [-31,-5,21]:
                delta=y-q+.004*(X-319)**2-.038*(z-400)
                c=mix(c,'994126',finger*.7*g(delta/2.1))
                c=add(c,(13,8,3),finger*g((delta-6)/5))
            c=mix(c,'fd8862',G((X-349)/22,(z-385)/16)*.37)
            # palm creases at the crook of the index finger and inside the fist
            k=z-421-.44*(X-320)-.005*(X-310)**2
            cup=smooth(348,305,X)*smooth(271,301,X)
            c=mix(c,'9a3f25',.71*g(k/2.6)*cup)
            c=add(c,(23,16,9),g((k+5)/4)*cup)
            c=mix(c,'88361c',.51*G((X-291)/7,(z-403)/16)*smooth(-35,-54,y))
        if name in ('thumb','thumbtip'):
            c=mix(c,'ff9871',smooth(416,386,z)*.5)
            nail=dist(X-267,z-404,7,9,2.8)
            c=mix(c,'ffdaad',ink(nail)*smooth(-61,-70,y)*.55)
        return finish(c,1.3)
    return outfit(name,x,y,z,nx,ny,nz,ao,u,v,skin(),d,grainy)

def outfit(name,x,y,z,nx,ny,nz,ao,u,v,flesh,d,noise):
    X=abs(x)
    if name=='bottom':return add('7a402d',(12,7,3),sin(y*.3+x*.04)+.15*noise)
    def silk(f):
        a=mix('97411f','f1961c',smooth(0,.43,f))
        a=mix(a,'ffd14a',smooth(.32,.7,f))
        return mix(a,'fff098',smooth(.64,.99,f))
    def crepe(f):
        return mix(mix('101735','264280',smooth(.03,.49,f)),'5284d9',smooth(.4,1.1,f))
    def cotton(f):
        return mix(mix('925039','e9bf93',smooth(.04,.44,f)),'fff4db',smooth(.29,.74,f))
    def waves(c,x,y,per=102):
        # Overlapped semicircles of the seigaiha stencil
        Y=y/per; X=x/per
        stamp=0
        for dx,h in [(.5,.0),(0,-.22),(.5,-.44)]:
            r=sqrt(((X+dx+.5)%1-.5)**2+(Y-h)**2)
            stamp=stamp*smooth(.46,.49,r)+mx(g((r-.46)/.027),g((r-.341)/.027))
        return mix(c,'aec6fc',stamp*.27*smooth(-.01,.07,Y)*smooth(.51,.34,Y))
    def piping(c,h,lum):
        c=mix(c,'151732',ink(abs(h)-7,1.5))
        return mix(c,silk(lum+.22*g((h-2)/2)),ink(abs(h)-4.8,1.3))
    if name=='leg':
        h=(v-795)*234/223
        t=atan(X-115,-y)
        folds=sin(t*7+z*.028)+.4*sin(11*t-z*.016)
        cloth=crepe(d*.91+.035*folds-.18*g(h/26)-.08*smooth(.6,0,X/65))
        cloth=waves(cloth,t*112,72-h,2*pi*112/8)
        cloth=piping(cloth,h-71,d)
        cloth=mix(cloth,'151638',.63*g((h-81)/3))
        c=mix(cloth,flesh,smooth(101,104,h))
        c=mix(c,'b35525',smooth(138,104,h)*smooth(103,106,h)*.37)
        dx=X-123
        # toes, web shadows and varnished straw thong
        visible=smooth(-81,-122,y)*smooth(46,54,z)*smooth(92,74,z)
        toe=np.ones(len(x))*400
        for edge in [-24,-3,16,33]:
            toe=mn(toe,abs(dx-edge+(y+142)*.075))
        c=mix(c,'a34423',g(toe/2.3)*visible*.9)
        c=add(c,(15,13,8),g((toe-6)/5)*visible)
        strapY=-114+abs(dx+19)*.91+(78-z)*.79
        hstrap=abs(y-strapY)*.77
        c=mix(c,'7b341d',g(hstrap/17)*.74)
        c=mix(c,silk(d+.19*g((hstrap-4)/2.5)),ink(hstrap-9))
        c=mix(c,'713821',g((z-44)/3)*.6)
        grain=sin(z*1.11+1.55*sin(y*.043)+x*.071)+.65*sin(.58*z+x*.05+cos(y*.10))
        wood=mix('793e29','e6a55d',sat(d+.20*grain+.13))
        wood=add(wood,(36,23,12),g((z-38)/2))
        wood=mix(wood,'642e23',g((z-21)/1.75)*.7)
        c=mix(c,wood,smooth(46,42,z))
    if name=='arm':
        h=(v-539)*292/243
        t=((u-np.where(x<0,593,812))/205)*2*pi
        fold=sin(4*t+h*.009-.7)+.35*sin(9*t+h*.028)
        crease=h-35-21*cos(2*t+.4)
        lum=d+.052*fold-.135*g(crease/7)+.082*g((crease-15)/10)
        lum+=.084*sin(5*t+.3+h*.019)*smooth(20,110,h)
        lum+=.043*cos(9*t+.6-h*.026)*smooth(10,125,h)
        # shoulder seam and an asymmetric cotton highlight
        lum+=.041*g((h-17)/6)-.082*g((h-23)/2.1)
        lum+=.066*g((h-74)/46)*g((t-3.7)/.61)
        c=crepe(lum)
        c=waves(c,t*103,135-h,2*pi*103/7)
        c=piping(c,h-135,lum)
        c=mix(c,'151937',smooth(143,154,h)*.78)
        c=mix(c,flesh,smooth(169,173,h))
        c=mix(c,'a94421',.31*g((h-173)/24)*smooth(169,173,h))
    if name=='wrap':
        h=(v-539)*283/243
        # radial folds pulled towards sash and shoulders
        t=atan(x,-y)
        side=smooth(94,190,X)
        w=cos(t*7+h*.026)*.55+sin(5*t-h*.046)
        lower=(.5*sin(8*t+.8+h*.021)+.3*cos(t*16+h*.025))*smooth(81,65,h)
        lm=d+.029*w+.08*lower
        for at,r,tilt,m in [(121,6,.052,.18),(128,11,.22,.16),(149,8,-.14,.1),(161,10,.29,.09),(216,8,-.3,.08)]:
            k=h-at-tilt*(X-130)-cos(t*5+.2)*4
            lm+=(-m*g(k/r)+m*.68*g((k-r*1.3)/r))*side
        # edge seam, hem, indigo seigaiha repeat
        lm-=.18*g((h-72)/7)+.32*g((h-14)/9)
        lm+=.06*sin(t*8+h*.17)*smooth(119,141,h)*smooth(178,140,h)
        # folded darts rising from the sash, and gathered underlap
        for sign in [-1,1]:
            for cx,cy,tilt,width in [(109,126, .145,48),(147,147,.56,35),(143,135,-.22,58),(83,128,-.22,75),(-12,119,.12,75)]:
                distx=x*sign-cx
                crease=h-cy-tilt*distx+distx*distx*.0015+4*sign*cos(cy*.126)
                lm+=(.12*g((crease-6)/4.6)-.13*g(crease/4.4))*g(distx/width)
        lm+=.096*sin(9*t+h*.035)*smooth(28,37,h)*smooth(76,57,h)
        lm+=.078*g((t+.6)/.42)*g((h-210)/51)
        c=crepe(lm)
        c=waves(c,218*t,(h-27)*2.11,2*pi*218/13)
        c=add(c,(18,20,24),g((h-26)/2))
        c=mix(c,'111635',g((h-30)/.91)*.6)
        split=(t-1.08-.001*(h-30))*220
        c=mix(c,'0f1532',g(split/5)*smooth(74,65,h)*smooth(19,24,h)*.81)
        c=add(c,(28,27,23),g((split-6)/4)*smooth(74,65,h)*smooth(19,24,h))
        # Double lapel, increasing in width towards the shoulder
        front=smooth(0,-80,y)
        overlap=x-(z-752)*.474
        under=x+(z-752)*.474
        inner=mx(837+1.16*X-z,-y*0)
        neck=mn(z-866-1.09*X,(h-266)*3)
        neck=mx(neck,z-877-1.14*X)
        clothshadow=G((X-8)/130,(z-951)/48)
        c=mix(c,'101530',clothshadow*.7)
        c=mix(c,'080e25',.5*g((under-49)/6)*front*smooth(754,843,z))
        c=mix(c,flesh,ink(-neck,2)*front)
        c=mix(c,flesh,smooth(267,273,h))
        bound=mx(abs(under),under)
        shape1=mx(bound-27,mx(751-z,overlap-6))
        shape2=abs(overlap)-27
        # towards the back the facing follows the nape
        back=mx((243-h)*2.35,(h-270)*2.35)
        collar=mn(shape1,shape2)
        factor=smooth(-104,-8,y)
        collar=collar*(1-factor)+back*factor
        collar=mx(collar,2*(h-270))
        collar=mx(collar,573-z)
        c=mix(c,'141529',.71*g(mx(0,collar-1)/7))
        linen=cotton(d+.03+.05*sin(x*.18-z*.11))
        linen=add(linen,(20,14,6),g((collar+4)/2.5))
        linen=mix(linen,'ac7254',g((collar+8)/1.25)*.43)
        stitch=g((collar+6)/1.3)*smooth(.10,.7,sin(.44*z+.11*x))
        linen=mix(linen,'fff9e1',stitch*.76)
        linen=mix(linen,'75482e' ,g((overlap+30)/5)*front*.57)
        c=mix(c,linen,ink(collar,1.7))
        # five-disc bath house mon
        mark=dist(x,z-779,56)
        for xx,zz in [(82,835),(91,716)]:mark=mn(mark,dist(X-xx,z-zz,25))
        c=mix(c,'111431',.82*g((mark-1)/4)*smooth(40,80,y))
        emblem=mix('d3c2b6','fff8eb',sat(d+.48))
        emblem=mix(emblem,'b59172',g((mark+4)/1.45)*.31)
        c=mix(c,emblem,ink(mark,1.7)*smooth(40,80,y))
        # tight silk sash with layered, slightly diagonal folds
        q=h+5*sin(4*t+.4)+3*cos(t*7-.6)
        sheen=.102*sin((q-4*t)*.47)+.052*cos(q*.96-6*t)+.045*sin(11*t-.71*h)
        belt=silk(.17+d*.78+sheen-.12*g((h-78)/3))
        belt=add(belt,(21,17,10),g((h-96)/1.6))
        c=mix(c,'180f24',g((h-100)/3)*.56)
        belt=mix(belt,'b95e18',.36*g((h-81)/1.1))
        c=mix(c,belt,ink(abs(h-89.3)-11.1,1))
    return add(c,(1,1,.96),noise*1.95)
