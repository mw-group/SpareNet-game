import bpy,os,json,random
from math import *
from mathutils import Vector,Matrix
random.seed(107)
V=Vector
I=Matrix.Identity(4)
T=Matrix.Translation
def rot(deg,axis='Z'):return Matrix.Rotation(radians(deg),4,axis)
def place(matrix=I):
    global XF
    XF=matrix
sides={'north':T((0,3.2,0)),'west':T((-4.2,0,0))@rot(90),'east':T((4.2,0,0))@rot(-90),'south':T((0,-3.2,0))@rot(180)}
def begin(n):
    global vv,ff,tt,vm,atlas,name
    name=n;vv=[];ff=[];tt=[];vm={}
    atlas=json.load(open('tmp/'+n+'.json'))
    place()
def finish():
    me=bpy.data.meshes.new(name)
    me.from_pydata(vv,[],ff)
    me.update()
    me.polygons.foreach_set('use_smooth',[True]*len(ff))
    me.set_sharp_from_angle(angle=radians(43))
    layer=me.uv_layers.new(name='UVMap')
    layer.data.foreach_set('uv',[q for a in tt for u in a for q in u])
    ob=bpy.data.objects.new(name,me)
    bpy.context.scene.collection.objects.link(ob)
    ma=bpy.data.materials.new(name+'_shine')
    ma.use_nodes=True
    ma.use_backface_culling=True
    nd=ma.node_tree
    tex=nd.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(os.path.abspath('tmp/'+name+'.jpg'))
    tex.image.name=name
    nd.links.new(tex.outputs[0],nd.nodes.get('Principled BSDF').inputs['Base Color'])
    me.materials.append(ma)
    print(name,len(vv),'vertices',sum(len(f)-2 for f in ff),'triangles',flush=True)
def index(p):
    k=tuple(round(t,6) for t in XF@V(p))
    if k not in vm:vm[k]=len(vv);vv.append(k)
    return vm[k]
def uv(key,u,v):
    x,y,w,h,tr=atlas[key]
    assert -.002<=u<=1.002 and -.002<=v<=1.002,(key,u,v)
    if tr:return ((x+v*h)/2048,1-(y+u*w)/2048)
    return ((x+u*w)/2048,1-(y+(1-v)*h)/2048)
def face(points,key,coords=None,flip=False):
    if isinstance(key,tuple):
        key,*sub=key
        a,b,d,e=sub
    else:a,b,d,e=0,0,1,1
    if coords is None:coords=[(0,0),(1,0),(1,1),(0,1)]
    assert len(points)==len(coords)
    f=[];t=[]
    for p,(u,v) in zip(points,coords):
        i=index(p)
        if i in f:continue
        f.append(i);t.append(uv(key,a+u*(d-a),b+v*(e-b)))
    if len(f)>2:
        ff.append(f[::-1] if flip else f)
        tt.append(t[::-1] if flip else t)
def quad(a,b,d,e,k,lo=0,hi=1,j=0,l=1,flip=False):
    face([a,b,d,e],k,[(lo,j),(hi,j),(hi,l),(lo,l)],flip)
def front(x,X,y,z,Z,k,flip=False):
    quad((x,y,z),(X,y,z),(X,y,Z),(x,y,Z),k,flip=flip)
def horiz(x,X,y,Y,z,k,flip=False):
    quad((x,y,z),(X,y,z),(X,Y,z),(x,Y,z),k,flip=flip)
# Rib loft - rings run CCW from below, or left to right on the visible side
def bridge(a,b,k,loop=True,v=0,Vt=1,flip=False,us=None):
    n=len(a) if loop else len(a)-1
    for j in range(n):
        l=(j+1)%len(a)
        quad(a[j],a[l],b[l],b[j],k,j/n if us is None else us[j],(j+1)/n if us is None else us[j+1],v,Vt,flip)
def lid(ring,k,flip=False,axes=(0,1)):
    xs,ys=[[p[i] for p in ring] for i in axes]
    pts=[((x-min(xs))/(max(xs)-min(xs)),(y-min(ys))/(max(ys)-min(ys))) for x,y in zip(xs,ys)]
    face(ring,k,pts,flip)
def rr(width,depth,r,n,z=0,x=0,y=0):
    pts=[]
    for i,(a,b) in enumerate([(1,-1),(1,1),(-1,1),(-1,-1)]):
        for j in range(n+1):
            ang=(i-1+j/n)*pi*.5
            pts.append((x+a*(width/2-r)+r*cos(ang),y+b*(depth/2-r)+r*sin(ang),z))
    return pts
def slab(x,y,w,d,r,profile,n=3,base=None,top=None):
    prev=None
    for z,off,k in profile:
        a=rr(w-2*off,d-2*off,r-off,n,z,x,y)
        if prev:bridge(prev,a,k)
        elif base:lid(a,base,True)
        prev=a
    if top:lid(a,top)
def circle(x,y,z,r,n,ph=-pi):
    return [(x+cos(ph+2*pi*j/n)*r,y+sin(ph+2*pi*j/n)*r,z) for j in range(n)]
def turn(x,y,prof,n=16,base=None,top=None):
    # z, radius, material, optional vertical chart endpoints
    prev=None
    for z,r,key,*vs in prof:
        a=circle(x,y,z,r,n)
        if prev:bridge(prev,a,key,True,*vs)
        elif base:lid(a,base,True)
        prev=a
    if top:lid(prev,top)
def pipe(path,rads,key,n=8,closed=False,cap=None,vec=None):
    pp=[V(p) for p in path]
    rings=[]
    ax=V(vec) if vec else None
    for i,p in enumerate(pp):
        tangent=(pp[(i+1)%len(pp) if closed or i<len(pp)-1 else -1]-pp[i-1 if closed or i>0 else 0]).normalized()
        if not ax:ax=tangent.orthogonal().normalized()
        ay=tangent.cross(ax).normalized();ax=ay.cross(tangent)
        r=rads if type(rads) in (float,int) else rads[i]
        a=[p+r*(ax*cos(j*tau/n)+ay*sin(j*tau/n)) for j in range(n)]
        rings.append(a)
        if i:bridge(rings[-2],a,key)
    if closed:bridge(rings[-1],rings[0],key)
    if cap and not closed:
        pts=[(.5+.5*cos(i*tau/n),.5+.5*sin(i*tau/n)) for i in range(n)]
        for j in (0,-1):face(rings[j],cap,pts,j==0)
def torus(x,y,z,r,t,k,m=20,n=6):
    for j in range(m+1):
        theta=j*tau/m
        a=[]
        for i in range(n):
            phi=tau*i/n
            rho=r+t*cos(phi)
            a.append((x+rho*cos(theta),y+rho*sin(theta),z+t*sin(phi)))
        if j:
            for i in range(n):
                l=(i+1)%n
                quad(prev[i],a[i],a[l],prev[l],k,(j-1)/m,j/m,i/n,(i+1)/n)
        prev=a
# extruded strips and mouldings. Cross section in depth/height, bottom up on near edge
def beam(x,X,prof,caps=True):
    for j,(y,z,k) in enumerate(prof):
        Y,Z,_=prof[j-1]
        if k:quad((x,Y,Z),(X,Y,Z),(X,y,z),(x,y,z),k)
    if caps:
        for u in [x,X]:lid([(u,y,z) for y,z,k in prof],'timber',u==X,(1,2))
def plank(x,X,y,Y,z,Z,k='rail',b=.012,back=True,caps=True):
    beam(x,X,[(y+b,z,'shadow'),(y,z+b,'timber'),(y,Z-b,k),(y+b,Z,'rim'),(Y,Z,'timber'),(Y,z,'shadow' if back else None)],caps)
def hall():
    begin('hall')
    # outside envelope
    horiz(-4.3,4.3,-3.3,3.3,-.89,'shadow',True)
    horiz(-4.3,4.3,-3.3,3.3,2.5,'shadow')
    # perimeter mouldings, recessed fields and wallpaper on one continuous profile
    profile=[(-.79,.058,''),(-.765,.058,'shadow'),(-.736,.058,'rail'),(-.723,.046,'rim'),(-.656,.046,'timber'),(-.638,.03,'rim'),(-.624,.024,'shadow'),(.035,.024,'panel'),(.046,.044,'shadow'),(.058,.061,'timber'),(.082,.061,'rail'),(.096,.079,'gold'),(.119,.079,'rail'),(.14,.057,'rim'),(.14,0,'timber'),(2.225,0,'paper'),(2.225,.031,'shadow'),(2.245,.052,'rail'),(2.261,.052,'gold'),(2.282,.074,'rim'),(2.365,.087,'timber'),(2.384,.108,'rim'),(2.4,.108,'shadow')]
    for side,mat in sides.items():
        place(mat)
        L=4.2 if side in ['north','south'] else 3.2
        front(-L-.1,L+.1,.1,-.89,2.5,'shadow',True)
        holes={'south':[(-2.6,-1.2,-.25,1.91),(1.2,2.6,-.25,1.91)],'west':[(-2.48,-1.42,-.79,1.36)]}.get(side,[])
        # The canvas recesses meet the outer frame rebates.
        holes += {'east':[(-2.705,-1.995,.495,1.405),(-1.005,.605,.57,1.53),(1.795,2.605,.45,1.51)],
                  'west':[(1.696,2.504,.471,1.529)],
                  'south':[(-.7065,.7065,.492,1.408)]}.get(side,[])
        for i,(Z,D,key) in enumerate(profile[1:]):
            z,d,_=profile[i]
            intervals=sorted({z,Z}|{v for h in holes for v in h[2:] if z<v<Z})
            for zi,zj in (zip(intervals,intervals[1:]) if z!=Z else [(z,Z)]):
                xs=[-L,L]+[u for A,B,l,t in holes if l<(zi+zj)/2<t for u in (A,B)]
                if key=='panel':xs+=[L*(2*j/round(2*L/.68)-1) for j in range(1,round(2*L/.68))]
                if i==len(profile)-2 and L>4:xs+=[1.4*j+s*.08 for j in range(-2,3) for s in [-1,1]]
                xs=sorted(set(xs))
                for a,b in zip(xs,xs[1:]):
                    mid=(a+b)*.5
                    if any(A<mid<B and l<(zi+zj)*.5<t for A,B,l,t in holes):continue
                    def pt(x,dep,h):return ((L-dep)*copysign(1,x) if abs(x)==L else x,-dep,h)
                    k=key
                    if k=='paper':
                        k=(side,.5+a/(2*L),(zi-.14)/2.085,.5+b/(2*L),(zj-.14)/2.085)
                    if k=='panel':
                        shade='panel'
                        if abs(mid)>L-.5 or (side=='north' and abs(mid)<1.85) or (side=='east' and abs(mid)<1.2):shade='darkpanel'
                        if (side in ['east','west'] and 1<abs(mid)<2):shade='litpanel'
                        k=(shade,0,(zi-z)/(.035-z),1,(zj-z)/(.035-z))
                    quad(pt(a,d,zi),pt(b,d,zi),pt(b,D,zj),pt(a,D,zj),k)
    place()
    # floor split at carpet edges
    xs=[-4.142,-2.25,2.25,4.142];ys=[-3.142,-1.55,1.55,3.142]
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        for j,(u,v) in enumerate(zip(ys,ys[1:])):
            if i==1 and j==1:continue
            if i==1 and j==2:
                # omit floor under the rounded counter footprint
                cut=rr(3.56,.46,.104,5,-.79,0,2.35)
                outer=[(b,u,-.79),(b,v,-.79),(a,v,-.79),(a,u,-.79)]
                for l in range(24):
                    q=outer[l//6];r=outer[((l+1)//6)%4]
                    pts=[q,r,cut[(l+1)%24],cut[l]]
                    face(pts,'floor',[(x/8.4+.5,y/6.4+.5) for x,y,z in pts])
            else:horiz(a,b,u,v,-.79,('floor',a/8.4+.5,u/6.4+.5,b/8.4+.5,v/6.4+.5))
    rug=[(x,y,-.778) for x,y in [(-2.25,-1.55),(2.25,-1.55),(2.25,1.55),(-2.25,1.55)]]
    bridge([(x,y,-.79) for x,y,z in rug],rug,'shadow')
    lid(rug,'rug')
    # ceiling bays
    last=-4.092
    for xx in [-2.8,-1.4,0,1.4,2.8]:
        horiz(last,xx-.08,-3.092,3.092,2.4,'cream',True)
        last=xx+.08
        place(T((xx,0,0))@rot(90))
        beam(-3.092,3.092,[(.08,2.4,None),(.08,2.29,'timber'),(.066,2.26,'rim'),(-.066,2.26,'rail'),(-.08,2.29,'rim'),(-.08,2.4,'timber')],False)
        for s in [1,-1]:
            place(T((xx,s*3.2,0))@rot(180 if s<0 else 0))
            beam(-.097,.097,[(-.104,2.203,None),(-.167,2.203,'gold'),(-.187,2.226,'rail'),(-.245,2.249,'timber'),(-.265,2.26,'gold'),(-.104,2.26,None)])
        place()
    horiz(last,4.092,-3.092,3.092,2.4,'cream',True)
    finish()
def stools():
    for x in (-1.25,-.42,.42,1.25):
        y=1.65
        turn(x,y,[(-.79,.092,None),(-.773,.169,'shadow'),(-.755,.17,'gold'),(-.737,.155,'brass',.6,1),(-.726,.124,'brass',.18,.56),(-.706,.085,'gold'),(-.683,.065,'brass'),(-.638,.042,'brass'),(-.575,.036,'brass'),(-.562,.046,'gold'),(-.538,.046,'brass'),(-.522,.032,'gold'),(-.253,.032,'brass',.22,.84),(-.236,.046,'gold'),(-.217,.046,'brass'),(-.197,.066,'gold'),(-.179,.086,'shadow'),(-.15,.109,'timber'),(-.138,.167,'shadow'),(-.123,.18,'gold'),(-.108,.18,'brass'),(-.094,.168,'gold'),(-.082,.187,'hide',0,.31),(-.047,.19,'studs'),(-.032,.188,'hide',.4,.63),(-.019,.175,'hide',.75,.88),(-.011,.151,'hide',.87,.97)],20,top='leather')
        torus(x,y,-.55,.131,.011,'gold',20,6)
        for i in range(3):
            pipe([(x+cos(i*tau/3)*r,y+sin(i*tau/3)*r,-.55) for r in (.045,.123)],.009,'brass',6)
def cup(x,y):
    turn(x,y,[(.31,.032,None),(.324,.037,'gold'),(.4,.041,'brass'),(.409,.04,'gold'),(.409,.03,'gold'),(.39,.029,'shadow')],12,top='patina')
def counter():
    # joined perimeter with seven panels, radiused ends and carved scallop front
    def loop(z,off=0,wave=0):
        r=.124-off
        a=rr(3.6-off*2,.5-off*2,r,5,z,0,2.35)
        l=1.676
        a=a+[(l*(2*i/56-1),2.1+off,z+wave*(sin(pi*i/8)**2)) for i in range(1,56)]
        return a
    last=None
    for z,o,w,k in [(-.79,.02,0,None),(-.762,0,0,'shadow'),(-.688,0,0,'rail'),(-.665,.01,0,'rim'),(-.648,.02,0,'gold'),(-.628,.026,0,'shadow'),(.025,.026,0,'panels'),(.038,.026,.054,'shadow'),(.052,.008,.054,'rim'),(.067,0,.054,'gold'),(.153,0,0,'timber'),(.17,.01,0,'rim'),(.202,.025,0,'rail'),(.232,.012,0,'shadow'),(.25,0,0,'timber')]:
        a=loop(z,o,w)
        if last:
            for j in range(len(a)):
                J=(j+1)%len(a)
                m=j-23
                mat=k
                p,q=j/len(a),(j+1)/len(a)
                if m>=0:
                    p=(m%8)/8;q=p+.125
                    if k=='panels':mat='crest' if m//8 in (1,3,5) else 'panel'
                elif k=='panels':mat='panel' if j in (5,11,17) else 'timber';p=0;q=1
                quad(last[j],last[J],a[J],a[j],mat,p,q)
        last=a
    lip=rr(3.724,.624,.156,5,.25,0,2.35)
    topedge=lip+[(1.706*(i/28-1),2.038,.25) for i in range(1,56)]
    bridge(last,topedge,'shadow')
    slab(0,2.35,3.76,.66,.174,[(.25,.018,None),(.265,0,'gold'),(.289,0,'rail'),(.302,.006,'rim'),(.31,.023,'rim')],5,top='counter')
    for x in (-1.6,1.15):cup(x,2.25)
    pipe([(-1.63,2.13,-.59),(-1.63,2.06,-.59),(-1.61,2.025,-.59),(-1.57,2.02,-.59),(1.57,2.02,-.59),(1.61,2.025,-.59),(1.63,2.06,-.59),(1.63,2.13,-.59)],.019,'gold',10,vec=(0,0,1))
    for x in (-.78,0,.78):pipe([(x,2.128,-.59),(x,2.034,-.59)],.014,'brass',8)
def scallop(path,y,depth,ks=('rim','gold','timber'),sign=1,caps=True):
    # strip following a carved edge with constant projection
    a=None
    for b,d,k in [(0,depth,None),(0,.012,'shadow'),(.012,0,ks[0]),(.03,0,ks[1]),(.063,.014,ks[2]),(.071,.029,'rim'),(.071,depth,'timber')]:
        q=[(x,y+d,z+sign*b) for x,z in path]
        if a:bridge(a,q,k,False,flip=sign<0)
        a=q
    if caps:
        for j in (0,-1):
            x,z=path[j]
            lid([(x,y+d,z+sign*b) for b,d in [(0,depth),(0,.012),(.012,0),(.03,0),(.063,.014),(.071,.029),(.071,depth)]],'timber',(j==-1)==(sign>0),(1,2))
def cabinet():
    # mirror backing and carved fanlight
    front(-1.466,1.466,3.166,.166,.584,'shadow')
    for i in range(3):
        z=.638+i*.43;Z=z+.376 if i<2 else 1.822
        front(-1.466,1.466,3.166,z,Z,'shelfback%d'%i)
        for u in (-1.466,1.466):
            lid([(u,v,h) for v,h in [(2.947,z-.054),(2.935,z-.042),(2.935,z-.012),(2.947,z),(3.04,z),(3.04,z-.054)]],'timber',u>0,(1,2))
        beam(-1.466,1.466,[(2.947,z-.054,'shadow'),(2.935,z-.042,'rim'),(2.935,z-.012,'rail'),(2.947,z,'gold'),(3.166,z,'shelf%d'%i),(3.166,z-.054,None)],False)
    for x in (-1.506,1.506):
        turn(x,3,[(.166,.04,None),(.189,.054,'gold'),(.258,.054,'rail'),(.287,.042,'gold'),(.356,.037,'timber'),(1.67,.037,'timber'),(1.709,.052,'gold'),(1.773,.051,'rail'),(1.816,.066,'gold')],12,'shadow')
        # bookmatched solid case ends, with openings where the shelves are let in
        outer=x+copysign(.04,x)
        inner=copysign(1.466,x)
        def cheek(u,z,Z,rev):
            quad((u,3.04,z),(u,3.186,z),(u,3.186,Z),(u,3.04,Z),'timber',flip=rev)
        cheek(outer,.166,1.822,x<0)
        for z,Z in [(.166,.584),(.638,1.014),(1.068,1.444),(1.498,1.822)]:
            cheek(inner,z,Z,x>0)
        front(x-.04,x+.04,3.04,.166,1.822,'rail')
        horiz(x-.04,x+.04,3.04,3.186,.166,'shadow',True)
        front(x-.04,x+.04,3.186,.166,1.822,'shadow',True)
    plank(-1.6,1.6,2.912,3.175,1.822,1.87,'rail',.018)
    # crest fan crown centered over mirror
    pts=[(.738*cos(pi*j/20),1.929+.146*sin(pi*j/20)) for j in range(20,-1,-1)]
    for (x,z),(X,Z) in zip(pts,pts[1:]):
        face([(x,3,1.859),(X,3,1.859),(X,3,Z),(x,3,z)],'fan',[((u+.738)/1.476,(v-1.859)/.216) for u,v in [(x,1.859),(X,1.859),(X,Z),(x,z)]])
    scallop(pts,2.933,.19,sign=-1)
    # varied decanters, ciders and wine bottles
    from cabinet import row
    for j in range(3):
        for x,y,h,r,key,style in row(j):
            z=.638+.43*j
            levels=[(0,.77),(.048,1),(.57,[.96,.806,1][style]),(.715,.43),(.88,.37),(.916,.48),(1,.48)]
            turn(x,y,[(z+b*h,m*r,key,levels[t-1][0],b) for t,(b,m) in enumerate(levels)],8,top='gold')
def things():
    begin('things')
    counter();cabinet();stools()
    windowwall()
    doorwall()
    lounge()
    plants()
    finish()
def frame(x,z,w,h,y,k,wide=.061,gilt=False,back=0,empty=False):
    # moulded rectangular surround, reveal and glazing
    def ring(r,d):
        A=w*.5+r;B=h*.5+r
        return [(x-A,d,z-B),(x+A,d,z-B),(x+A,d,z+B),(x-A,d,z+B)]
    last=ring(wide,back)
    for r,d,m in [(1,y+.012,'timber'),(.81,y,'gold' if gilt else 'rim'),(.56,y,'brass' if gilt else 'rail'),(.35,y+.012,'shadow'),(.14,y+.005,'gold'),(0,y+.014,'gold'),(0,y+.033,'shadow')]:
        a=ring(r*wide,d)
        for i in range(4):
            j=(i+1)%4
            quad(last[i],last[j],a[j],a[i],m)
        last=a
    if not empty:face(last,k)
def drape(sign):
    levels=[(-.751,.799,.344,.031),(-.644,.798,.337,.036),(-.372,.811,.294,.032),(-.139,.849,.232,.028),(.093,.866,.176,.025),(.191,.865,.139,.021),(.25,.865,.106,.015),(.303,.866,.144,.023),(.41,.856,.202,.03),(.67,.813,.289,.04),(1.06,.769,.383,.048),(1.5,.728,.435,.047),(1.88,.716,.464,.042),(2.04,.712,.472,.038)]
    prev=None
    for j,(z,x,w,a) in enumerate(levels):
        pts=[]
        for i in range(25):
            u=i/24
            d=(.161+.036*sin((z+.76)*pi*.74)**2+.018*sin(pi*u)+a*sin(8*pi*u+.09*sin(z*10)))
            pts.append((sign*x+(u-.5)*w,-d,z+(.016*sin(8*pi*u) if j==0 else 0)))
        pts+=[(pts[-1][0],-.116,z),(pts[0][0],-.116,z)]
        if prev:
            bridge(prev[:25],pts[:25],'curtain',False,v,(z+.751)/2.791)
            bridge(prev[24:]+[prev[0]],pts[24:]+[pts[0]],('curtain',.4,.08,.48,.14),False)
        else:lid(pts,'hide',True)
        prev=pts;v=(z+.751)/2.791
    x=sign*.865
    pipe([(x+sin(i*pi/7)*.082,-.159-.091*cos(i*pi/7),.248+.02*sin(i*pi/7)) for i in range(14)],.017,'gold',7,True,vec=(0,0,1))
    pipe([(x,-.248,.245),(x-.049*sign,-.267,.19),(x-.053*sign,-.243,.107)],.01,'brass',7)
    turn(x-.053*sign,-.243,[(-.046,.046,None),(-.023,.042,'gold'),(.076,.023,'brass'),(.09,.027,'gold'),(.112,.021,'brass'),(.125,.01,'gold')],10,'shadow',top='gold')
def windowwall():
    base=sides['south']
    for xx,key in [(-1.9,'left'),(1.9,'right')]:
        place(base@T((xx,0,0)))
        frame(0,.83,1.25,2,-.098,None,.075,False,.02,True)
        for a,b in [(-.625,-.024),(.024,.625)]:
            for z,Z in [(-.17,.564),(.616,1.164),(1.216,1.83)]:
                front(a,b,-.065,z,Z,(key,a/1.25+.5,(z+.17)/2,b/1.25+.5,(Z+.17)/2))
            for z in (.59,1.19):
                plank(a,b,-.095,-.065,z-.026,z+.026,'timber',.01,False,False)
        place(base@T((xx,0,.83))@rot(-90,'Y'))
        plank(-1,1,-.106,-.065,-.024,.024,'rail',.01,False,False)
        place(base@T((xx,0,0)))
        # inset sill and gilded pole
        plank(-.749,.749,-.22,.018,-.29,-.249,'rail',.013,False)
        pipe([(-1.051,-.172,2.06),(1.051,-.172,2.06)],.018,'gold',10,cap='brass')
        for s in (-1,1):
            drape(s)
            pipe([(s*.994,-.173,2.047),(s*.994,-.021,2.047)],.016,'brass',8)
        # scalloped valance with painted bead along the hem
        coords=[(i/20-1,1.881+.067*abs(sin(i*pi/10))-.047*(i in (0,20,40))) for i in range(41)]
        scallop(coords,-.246,.143,('gold','rim','rail'))
        for (x,z),(X,Z) in zip(coords,coords[1:]):
            quad((x,-.217,z+.071),(X,-.217,Z+.071),(X,-.217,2.041),(x,-.217,2.041),'timber',(x+1)/2,(X+1)/2)
        horiz(-1,1,-.217,-.1,2.041,'rail')
    place(base)
    frame(0,.95,1.275,.778,-.083,'score',.069)
    plank(-.655,.655,-.171,-.021,.444,.491,'rail')
    for x,i in [(.5,0),(.38,2),(-.3,1)]:
        slab(x,-.122,.033,.033,.006,[(.491,0,None),(.516,0,'grip'+str(i))],1,top='cue')
    path=[(.569*cos(pi*j/14),1.473+.15*sin(pi*j/14)**2) for j in range(14,-1,-1)]
    for (x,z),(X,Z) in zip(path,path[1:]):
        face([(x,-.056,1.408),(X,-.056,1.408),(X,-.056,Z),(x,-.056,z)],'inlay',[((u+.596)/1.192,max(0,(v-1.408)/.215)) for u,v in [(x,1.408),(X,1.408),(X,Z),(x,z)]])
    scallop(path,-.105,.10,sign=-1)
    place()
def lights(side,xs):
    for x in xs:
        M=sides[side]@T((x,0,0))
        place(M@T((0,0,1.0))@rot(90,'X'))
        turn(0,0,[(0,.092,None),(.016,.093,'rail'),(.027,.077,'gold'),(.039,.071,'timber'),(.05,.04,'brass')],14,top='gold')
        place(M)
        pipe([(0,-d,z) for d,z in [(.04,1),(.09,.975),(.119,.966),(.15,.97),(.175,.99),(.175,1.019)]],[.021,.014,.013,.014,.014,.018],'brass',8,vec=(1,0,0))
        turn(0,-.175,[(1.003,.021,None),(1.024,.042,'gold'),(1.056,.049,'brass'),(1.073,.054,'gold')],12,'brass')
        last=None
        # opaline flower shade, thickness rolled into the lip
        for z,r,amp,t,v in [(1.073,.054,0,None,0),(1.123,.07,.005,'lamp',.32),(1.183,.096,.01,'lamp',.7),(1.225,.126,.013,'lamp',.97),(1.24,.124,.013,'lamp',1),(1.236,.107,.013,'lamp',.81),(1.16,.068,0,'lamp',.5)]:
            a=[]
            for j in range(30):
                u=j*tau/30
                l=r+amp*cos(10*u)
                a.append((l*cos(u),-.175+l*sin(u),z+amp*cos(10*u)))
            if last:bridge(last,a,t,True,vv0,v)
            vv0=v;last=a
        lid(last,'lamp')
def doorwall():
    base=sides['west']
    place(base@T((-1.95,0,0)))
    # door recessed leaf and stepped jamb
    for j,s in enumerate([-.47,0]):
        front(s,s+.47,-.082,-.79,.111,'panel')
        front(s,s+.47,-.082,.111,1.282,'door')
    for j in (-1,1):
        place(base@T((-1.95+j*.506,0,.245))@rot(-90,'Y'))
        plank(-1.035,1.037,-.112,.023,-.036,.036,'rail',.011,False,False)
    place(base@T((-1.95,0,0)))
    beam(-.542,.542,[(-.098,1.282,'shadow'),(-.117,1.301,'rim'),(-.117,1.346,'rail'),(-.097,1.367,'gold'),(.02,1.367,None),(.02,1.282,None)])
    plank(-.598,.598,-.125,.005,1.367,1.441,'rail',.017,False)
    place(base@T((-1.599,-.082,.235))@rot(90,'X'))
    turn(0,0,[(0,.051,None),(.015,.051,'gold'),(.019,.02,'brass'),(.042,.017,'gold'),(.052,.033,'brass'),(.079,.039,'brass'),(.099,.026,'gold')],12,top='patina')
    place(base)
    frame(2.1,1,.7,.95,-.068,'moon',.054,True)
    place(base@T((0,0,1.55))@rot(90,'X'))
    turn(0,0,[(0,.21,None),(.028,.212,'rail'),(.053,.2,'rim'),(.068,.181,'gold'),(.068,.17,'brass'),(.062,.163,'shadow')],32,top='clock')
    place(base)
    frame(0,.076,1.178,.914,-.122,'rack',.057,back=-.018)
    plank(-.66,.66,-.178,-.018,-.489,-.396,'rail',.017,False)
    plank(-.66,.66,-.185,-.164,.514,.599,'rail',.018,True)
    for i,x in enumerate([-.54,-.36,0,.18,.36,.54]):
        turn(x,-.151,[(-.396,.016,None),(-.066,.014,'grip'+str(i%3)),(-.052,.014,'gold'),(1.043,.006,'cue'),(1.06,.006,'shadow')],8,top='grip1')
    lights('west',[-1.12,1.35])
    place()
def plants():
    for j,(x,y) in enumerate([(3.75,-2.7),(-3.75,2.7)]):
        place(T((x,y,0)))
        turn(0,0,[(-.79,.128,None),(-.769,.143,'gold'),(-.74,.148,'brass'),(-.721,.128,'gold'),(-.693,.147,'brass'),(-.635,.179,'vase',0,.31),(-.56,.191,'vase',.31,.65),(-.50,.181,'vase',.65,1),(-.475,.176,'gold'),(-.463,.204,'brass'),(-.437,.204,'gold'),(-.428,.168,'brass'),(-.469,.157,'shadow')],18,top='shadow')
        for i in range(15):
            a=(i%6)*pi/3+(i//6)*.55+.19*j
            tier=i//6
            r=[.412,.335,.214][tier]*random.uniform(.916,1.012)
            ht=[.68,.908,1.103][tier]*random.uniform(.837,1.045)
            width=random.uniform(.095,.127)
            f=V((cos(a),sin(a),0));side=V((-sin(a),cos(a),0));up=V((0,0,1))
            prev=None
            tilt=random.uniform(-.45,.45)
            dip=.34-.126*tier
            curve=[(.18,0,.072),(.29,.289,.076),(.386,.511,.093),(.433,.687,.481),(.51,.841,.848),(.627,.962,1),(.75,1,.94),(.863,1-.201*dip,.73),(.937,1-.54*dip,.41),(1,1-dip,0)]
            cts=[f*r*b+up*(-.469+h*ht) for b,h,w in curve]
            key=['leaf','fern','leaf','fern','fern'][i%5]
            for k,(b,h,w) in enumerate(curve):
                m=cts[k]
                tangent=(cts[min(k+1,9)]-cts[max(k-1,0)]).normalized()
                normal=tangent.cross(side)
                cross=side*cos(tilt*k/9)+normal*sin(tilt*k/9)
                normal=tangent.cross(cross)
                mid=m+normal*.008
                thickness=width*w
                if k==9:mid=m
                left=m-cross*thickness+normal*(.26*thickness)
                right=m+cross*thickness+normal*(.26*thickness)
                ring=[left,mid,right,(m-normal*.008 if k<9 else m)]
                if prev:
                    u=max(0,(k-3)/7)+.12 if k>2 else (k-1)*.06
                    v=1 if k==9 else (.12+max(0,(k-2)/7) if k>2 else k*.06)
                    bridge(prev[:3],ring[:3],key,False,u,v,True)
                    bridge(prev[2:]+prev[:1],ring[2:]+ring[:1],'fern',False,u,v,True)
                prev=ring
    place()
def coffee():
    # companion table and a pair of books
    place(T((2.85,.3,0))@rot(-90))
    for x in (-.38,.38):
        for y in (-.22,.22):
            turn(x,y,[(-.79,.025,None),(-.766,.033,'gold'),(-.742,.024,'timber'),(-.706,.018,'shadow'),(-.492,.038,'rail'),(-.454,.033,'gold'),(-.43,.041,'rim'),(-.396,.035,'timber')],10)
    slab(0,0,.896,.547,.071,[(-.416,.029,None),(-.397,.019,'rail'),(-.388,.018,'gold'),(-.38,0,'rim'),(-.363,0,'rail'),(-.35,.012,'rim')],4,'shadow','coffee')
    for i in [0,1]:
        place(T((2.9,.5,-.35+i*.028))@rot(-98+i*15))
        slab(0,0,.231-.025*i,.279-.024*i,.013,[(0,0,None),(.017,0,'cue'),(.028,0,'hide' if not i else 'grip1')],2,top='hide' if i==0 else 'book')
def sofa():
    # coordinates relative to centre of the settee. Back roll drawn through the crown
    M=sides['east']@T((-.2,0,0))
    place(M)
    for x in (-.936,.936):
        for y in (-.785,-.19):
            turn(x,y,[(-.79,.048,None),(-.774,.058,'gold'),(-.746,.062,'rim'),(-.712,.052,'timber'),(-.681,.051,'gold')],10)
    slab(0,-.497,2.206,.836,.086,[(-.69,.026,None),(-.669,.019,'rail'),(-.65,.017,'gold'),(-.64,0,'shadow'),(-.594,0,'studs'),(-.458,0,('roll',0,.58,1,.19)),(-.428,.014,('roll',0,.19,1,.04))],5,'shadow',top='shadow')
    # upholstered arched back
    last=None
    border=[[],[]]
    for y,z,w,puff in [(-.289,-.428,1.061,0),(-.323,-.295,1.084,0),(-.312,-.224,1.087,.12),(-.284,-.082,1.09,.51),(-.244,.004,1.088,.87),(-.195,.048,1.083,.97),(-.13,.049,1.074,1),(-.083,.023,1.068,.99),(-.069,-.054,1.061,.8),(-.085,-.428,1.054,0)]:
        pts=[]
        for i in range(37):
            t=i/18-1
            hump=.042*cos(t*3.71)**2+.034*exp(-(t*3.5)**2)+.01*cos(t*4*pi)
            pts.append((t*w,y-.035*t*t,z+puff*hump))
        border[0].append(pts[0]);border[1].append(pts[-1])
        if last:
            v=min(1,max(0,(z+.32)/.379))
            if y in (-.312,-.284,-.244,-.195):
                for n in [0,18]:
                    bridge(last[n:n+19],pts[n:n+19],'tuft',False,vl,v)
            else:bridge(last,pts,'roll',False,.22,.54)
        else:v=0
        last=pts;vl=v
    for j,r in enumerate(border):lid(r,'button',j==1,(1,2))
    for x in [-.68,0,.68]:
        slab(x,-.615,.674,.594,.103,[(-.428,.043,None),(-.416,.014,('roll',0,0,1,.14)),(-.393,0,('roll',0,.14,1,.3)),(-.322,0,('roll',0,.3,1,.63)),(-.303,.006,('roll',0,.63,1,.733)),(-.28,.021,('roll',0,.733,1,.813)),(-.27,.042,('roll',0,.813,1,1))],6,top='cushion')
    for sign in [-1,1]:
        # leather scroll arms use a rounded asymmetric cross section
        a=[(1.021,-.625),(1.198,-.625),(1.21,-.59),(1.212,-.406),(1.229,-.341),(1.249,-.306),(1.251,-.25),(1.231,-.205),(1.187,-.173),(1.118,-.159),(1.076,-.171),(1.043,-.201),(1.023,-.25),(1.018,-.296),(1.02,-.44)]
        prev=None
        for t,scale in [(0,.83),(.026,.932),(.052,1),(.126,1.018),(.36,1),(.593,.99),(.747,.975),(.794,.896)]:
            ring=[(sign*(1.126+(x-1.126)*scale),-.937+t,-.41+(z+.41)*scale+.16*(t/.8)**3*(z+.625)*1.74) for x,z in a]
            if prev:bridge(prev,ring,'studs' if t==.026 else 'arm',True,0 if t==.026 else prior/.794,1 if t==.026 else t/.794,flip=sign>0)
            else:lid(ring,'button',sign<0,(0,2))
            prev=ring;prior=t
        lid(prev,'hide',sign>0,(0,2))
    place(M@T((-.533,-.407,-.103))@rot(-13,'X')@rot(-6,'Y')@rot(90,'X'))
    slab(0,0,.409,.382,.084,[(-.072,.042,None),(-.056,.006,'button'),(-.009,0,'roll'),(.014,0,'hide'),(.058,.013,('roll',0,.3,1,.75)),(.08,.039,('roll',0,.75,1,1))],5,'button','pillow')
def lounge():
    place(sides['east'])
    for x,z,w,h,k in [(-2.35,.95,.6,.8,'fruit'),(-.2,1.05,1.5,.85,'vista'),(2.2,.98,.7,.95,'bird')]:
        frame(x,z,w,h,-.079,k,.055,True)
    lights('east',[-1.75,1.4])
    sofa()
    coffee()
    place()
