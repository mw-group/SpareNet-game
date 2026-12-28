# The joinery is laid out in millimetres from the centres of the six legs.
# Each bay is a sweep between adjacent legs. The end profiles of the sweeps
# are also the boundary curves for the returns, shoes and leather sockets.
from math import pi, sin, cos, atan2, acos, hypot, sqrt
from mathutils.bvhtree import BVHTree
from collections import Counter
# One unique layout per bay. Each rectangle reserves five pixels of bleed 
# on each side, giving ten pixels of separation at the original mip level.
atlas={}
for i in range(6):
    c='M' if i%3==2 else 'C'
    ox,oy=512*(i%2),341*(i//2)
    def region(name,x,y,w,h):
        atlas[name+str(i)]=(x+ox+5,y+oy+5,w-10,h-10)
    region('rail',0,0,512,118)
    region('skirt',0,118,366,93)
    region('post',0,211,159,130)
    region('case'+c,159,211,182,69)
    region('neck'+c,159,280,182,61)
    region('wall'+c,341,211,25,130)
    if c=='C':
        region('topC',366,118,146,146)
        region('low',366,264,146,36)
        region('cup',366,300,48,41)
        region('sole',414,300,40,41)
        region('backC',454,300,58,41)
    else:
        region('topM',366,118,146,93)
        region('low',366,211,146,65)
        region('cup',366,276,50,65)
        region('sole',416,276,38,65)
        region('backM',454,276,58,65)
bay_index=0
verts=[]; ids={}; polys=[]; uvdata=[]; groups=[]
def idx(p):
    xyz=tuple(round(k,5) for k in p)
    if xyz not in ids:
        ids[xyz]=len(verts)
        verts.append(tuple(k/1000 for k in xyz))
    return ids[xyz]
def face(panel,*pv):
    inds=[idx(g(*p[:3])) for p in pv]
    assert len(set(inds))==len(inds),(panel,pv)
    panel=panel+str(bay_index)
    x,y,w,h=atlas[panel]
    tex=[((x+u*w)/1024,1-(y+v*h)/1024) for *_,u,v in pv]
    assert all(-.00001<=u<=1.00001 and -.00001<=v<=1.00001 for *_,u,v in pv),(panel,pv)
    polys.append(inds)
    uvdata.append(tex)
    groups.append(panel)
def stitch(panel,a,b):
    assert len(a)==len(b)
    for i in range(len(a)-1): face(panel,a[i],a[i+1],b[i+1],b[i])
def strip(panel,rows):
    for a,b in zip(rows,rows[1:]):stitch(panel,a,b)
def join(panel,a,b,pa=None,pb=None):
    # Stitch loops with different numbers of intervals, keeping the diagonals short
    i=j=0
    if pa is None: pa=np.linspace(0,1,len(a))
    if pb is None: pb=np.linspace(0,1,len(b))
    while i<len(a)-1 or j<len(b)-1:
        if j==len(b)-1 or (i<len(a)-1 and pa[i]+pa[i+1]<pb[j]+pb[j+1]):
            face(panel,a[i],a[i+1],b[j]);i+=1
        else:
            face(panel,a[i],b[j+1],b[j]);j+=1
def fill_cap(panel,inside,outside):
    # Triangulate the horseshoe with the shortest available transverse edges.
    # Require a positive signed area on the top so a rolled lip cannot fold over.
    best={(0,0):(0,[])}
    for i,a in enumerate(inside):
        for j,b in enumerate(outside):
            if (i,j) not in best:continue
            score,fs=best[i,j]
            for k,l in ((i+1,j),(i,j+1)):
                if k>=len(inside) or l>=len(outside):continue
                tip=inside[k] if k>i else outside[l]
                area=(tip[0]-a[0])*(b[1]-a[1])-(tip[1]-a[1])*(b[0]-a[0])
                if area<1:continue
                val=score+math.dist(inside[k][:3],outside[l][:3])**2
                if (k,l) not in best or best[k,l][0]>val: best[k,l]=val,fs+[(a,tip,b)]
    for tri in best[len(inside)-1,len(outside)-1][1]: face(panel,*tri)
W=116
rear=-98
footZ=-293
rail=[(85,-40,0),(85,0,8),(75,0,12),(75,44,34),(173,44,132),(184,41,143),(190,31,154),(190,-38,221),(184,-51,234),(168,-59,247),(168,-74,260),(151,-84,275)]
# The lower moulding follows the cut of the arch while the top stays level.
def apron(raiseZ=0):
    return [(151,-84,0),(124,-102,23),(117,-241+raiseZ,160),(128,-254+raiseZ,176),(128,-274+raiseZ,196),(109,-293+raiseZ,220)]
arch=[(0,0),(.026,8),(.069,38),(.117,65),(.159,79),(.199,84),(.239,82),(.288,68),(.343,49),(.387,42),(.414,37),(.443,18),(.469,2),(.5,-2)]
arch=arch+[(1-u,r) for u,r in reversed(arch[:-1])]
cross=[109,40,-29,rear]
def bay(length,kind):
    span=length-2*W
    def at(k):return W+k*span
    marks=[(0,0),(.19,(length*.5-317.5-W)/span),(.5,.5),(.81,(length*.5+317.5-W)/span),(1,1)]
    if length==1245:
        marks=[(0,0),(.19,201.5/span),(.5,519/span),(.81,836.5/span),(1,1)]
    plank=[[(at(k),y,z,u,v/275) for u,k in marks] for y,z,v in rail[1:-1]]
    join(kind,[(at(u),85,-40,u,0) for u in (0,1)],plank[0])
    strip(kind,plank)
    join(kind,plank[-1],[(at(u),151,-84,u,1) for u,r in arch])
    mould=[[(at(u),y,z,u,v/220) for y,z,v in apron(r)] for u,r in arch]
    for j,(a,b) in enumerate(zip(mould,mould[1:])):
        stitch('skirt',a[:2],b[:2])
        # Keep the inlay registered to the shorter of the two diagonals.
        if arch[j][1]<=arch[j+1][1]:
            face('skirt',a[1],a[2],b[2])
            face('skirt',a[1],b[2],b[1])
        else:
            face('skirt',a[1],a[2],b[1])
            face('skirt',b[1],a[2],b[2])
        stitch('skirt',a[2:],b[2:])
    # Underside, inner wall and rebate for the independent slate
    def point(u,y,z,t):return (at(u),y,z,u,t)
    outer=[point(u,109,footZ+r,0) for u,r in arch]
    inner=[point(u,rear,footZ+r,.33) for u,r in arch]
    for i in range(1,len(arch)-2):
        face('low',outer[i],outer[i+1],inner[i+1],inner[i])
    for k,h in [(0,1),(-1,-2)]:
        u=arch[k][0]
        cut=[point(u,y,footZ,.33*i/3) for i,y in enumerate(cross)]
        face('low',cut[0],cut[1],outer[h])
        face('low',cut[1],cut[2],inner[h],outer[h])
        face('low',cut[2],cut[3],inner[h])
    top=[point(u,rear,-40,.75) for u,r in arch]
    stitch('low',inner,top)
    join('low',top,[point(u,85,-40,1) for u in (0,1)])
for s in (-1,1):
    for q in (-1,1):
        def g(x,y,z):return (q*x,s*(610+y),z)
        bay(1245,'rail')
        bay_index+=1
    def g(x,y,z):return (s*(1245+y),x-610,z)
    bay(1220,'rail')
    bay_index+=1
def cutpath(C,y,r,steps):
    d=47 if C else 91
    h=47 if C else 0
    start=acos((y-d)/r)
    stop=pi/2-start if C else -start
    return [(h+r*sin(a),d+r*cos(a)) for a in np.linspace(-start, -stop,steps+1)] if not C else [(h+r*sin(a),d+r*cos(a)) for a in np.linspace(-start,pi/2+start,steps+1)]
def outside(C,y,z,level,case):
    # paths on the rounded corners, and across the centre pocket
    if C:
        k=43
        line=[(-116,y),(-76,y),(-20,y)]
        path=line+[(k+(y-k)*sin(i*pi/16),k+(y-k)*cos(i*pi/16)) for i in range(9)]+[(v,u) for u,v in line[::-1]]
        dist=[0,40,96]+[159+i*147*pi/16 for i in range(9)]
        l=318+147*pi/2
        d=dist+[l-96,l-40,l]
        us=[t/l for t in d]
    else:
        path=[(x,y) for x in (-116,-93,-72,-42,0,42,72,93,116)]
        us=[.5+x/232 for x,y in path]
    ring=[]
    for (x,y),u in zip(path,us):
        f=max(0,1-(abs(u-.5)/(.321 if C else .481))**3)
        if case:
            drop=[0,0,0,31,45,46,41,38][level]
            bulge=[0,0,0,0,6,10,13,18][level]
        else:
            drop=[38,47,14,11,4,0][level]
            bulge=[18,38,9,4,2,0][level]
        if not C:y+=bulge*f
        if C:
            # let the leather and its binding project on the rounded front
            delta=f*([0,0,0,0,6,9,9,10][level] if case else [10,16,6,3,2,0][level])
            a=atan2(max(x-43,0),max(y-43,0))
            x+=delta*sin(a);y+=delta*cos(a)
        ring.append((x,y,z-f*drop,u))
    return ring
def housing(C):
    typ='C' if C else 'M'
    h,d=(47,47) if C else (0,91)
    r=62 if C else 60
    N=16 if C else 14
    def ends(y):return [(-W,y), (y,-W) if C else (W,y)]
    def arc(y,r,z):
        a,b=ends(y)
        return [(x,y,z) for x,y in [a]+cutpath(C,y,r,N)+[b]]
    a0=arc(85,r,-40)
    a1=arc(85,r,0)
    a2=arc(75,r,0)
    a3=arc(75,r+4,44)
    a4=arc(75,r+(15 if C else 14),48.075)[1:-1]
    a4[0]=(*a4[0][:2],44)
    a4[-1]=(*a4[-1][:2],44)
    # Use the same circular edge at both heights. Join the corner of the step
    # to the two additional segments of lip that meet the back of the cushion.
    a2=a2[:2]+a1[1:-1]+a2[-2:]
    a3mid=a3[1:-1]
    a3=[a3[0],a4[0],*a3mid,a4[-1],a3[-1]]
    def length(path):
        ll=np.cumsum([0]+[math.dist(p,q) for p,q in zip(path,path[1:])])
        return ll/ll[-1]
    wall='wall'+typ
    def lining(path,v):return [(*p,v,u) for p,u in zip(path,length(path))]
    # vertical leather lining and stepped shoulder for cushion
    stitch(wall,lining(a0,0),lining(a1,8/34))
    up=lining(a1,8/34)
    lip=lining(a2,12/34)
    lip[2:-2]=up[1:-1]
    lip[1]=(*lip[1][:4],up[1][4]*.80)
    lip[-2]=(*lip[-2][:4],1-up[1][4]*.80)
    stitch(wall,lip,lining(a3,1))
    # The change in angle at the ledge is confined to its ends.
    # (middle of the two arcs has the same radius)
    top='top'+typ
    def t(p):return (*p,(p[0]+W)/(300 if C else 232),(184-p[1])/(300 if C else 109))
    # Cap and the rolled brass lip
    outer=[p[:3] for p in outside(C,173,44,0,True)]
    strip(top,[[t(p) for p in a] for a in (a3mid,a4)])
    # Split spans on the cap where the circular opening changes into a flat
    ring=[a3[0],*a4,a3[-1]]
    fill_cap(top,list(map(t,ring)),list(map(t,outer)))
    case=[]
    for i,(y,z,v) in enumerate(rail[4:]):
        edge=outside(C,y,z,i,True)
        case.append([(x,y,z,u,(v-132)/143) for x,y,z,u in edge])
    strip('case'+typ,case)
    neck=[]
    for i,(y,z,v) in enumerate(apron()):
        edge=outside(C,y,z,i,False)
        neck.append([(x,y,z,u,v/220) for x,y,z,u in edge])
    strip('neck'+typ,neck)
    # internal return of the top. Only the ends of the two edges move at z=0.
    for n,j,k in [(0,1,2),(-1,-2,-3)]:
        face(wall,lip[n],up[n],up[j],lip[j])

    # inner half arc of the leather cup, continuous with the rebate
    start=acos((85-d)/r)
    stop=pi/2+start if C else start
    inner=[(h+r*sin(a),d+r*cos(a),-40) for a in np.linspace(2*pi-start,stop,11 if C else 13)]
    rim=a0[1:-1]+inner[-2:0:-1]
    def cup(p):
        x,y,z=p
        return (*p,.5+(x-h)/126,.5+(y-d)/126)
    lower=[(h+.84*(x-h),d+.84*(y-d),-110) for x,y,z in rim[::2]]
    deep=[(h+.56*(x-h),d+.56*(y-d),-148) for x,y,z in rim[::2]]
    for i in range(len(deep)):
        j=(i+1)%len(deep)
        a,b,c=rim[i*2],rim[i*2+1],rim[j*2]
        face('cup',cup(a),cup(b),cup(lower[i]))
        face('cup',cup(b),cup(lower[j]),cup(lower[i]))
        face('cup',cup(c),cup(lower[j]),cup(b))
        face('cup',cup(lower[i]),cup(lower[j]),cup(deep[j]),cup(deep[i]))
        face('cup',cup(deep[i]),cup(deep[j]),cup((h,d,-160)))
    # interior back of the block and shelf for the felt
    back='back'+typ
    shelf=[a0[0],*inner,a0[-1]]
    if C: ridge=[(-W,rear),(rear,-W)]
    else: ridge=[(-W,rear),(-58,rear),(0,rear),(58,rear),(W,rear)]
    def shelfpoint(p):
        x,y,z=p
        if C:return (*p,.5+(x-y)/410,(170-x-y)/450)
        return (*p,.5+x/232,(85-y)/330)
    ridgeTop=[shelfpoint((*p,-40)) for p in ridge]
    join(back,list(map(shelfpoint,shelf)),ridgeTop,length(shelf))
    footedge=[(x,y,footZ,u,1) for x,y,z,u,v in ridgeTop]
    stitch(back,ridgeTop,footedge)
    loop=[p[:3] for p in neck[-1]]
    loop+=[(y,-W,footZ) if C else (W,y,footZ) for y in cross[1:-1]]
    loop+=[p[:3] for p in footedge[::-1]]
    loop+=[(-W,y,footZ) for y in cross[-2:0:-1]]
    leg(loop)
# Lathe profile. A soft square shoulder, turned bead, ogee, long acorn,
# cincture, cove and a slightly spreading brass foot.
profile=[
 (103,-309),(103,-328),(91,-339),
 (74,-344),(71,-359),(83,-369),(84,-383),
 (96,-396),(104,-420),(103,-448),(87,-495),
 (65,-562),(54,-611),(54,-628),
 (64,-638),(64,-656),(52,-667),
 (47,-698),(47,-720),(58,-750),(64,-762),(63,-779),(54,-790)]
def leg(loop):
    n=20
    order=sorted([(atan2(x,y)%(2*pi),(x,y,z)) for x,y,z in loop])
    first=min(range(len(order)),key=lambda i:abs(order[i][0]-pi))
    order=order[first:]+order[:first]
    offset=order[0][0]
    col=[]
    for a,p in order:
        u=((a-offset)%(2*pi))/(2*pi)
        col.append((*p,u,0))
    assert col[0][3]<.001
    col.append((*col[0][:3],1,0))
    def lathe(r,z):
        a=np.array([offset+2*pi*i/n for i in range(n+1)])
        flute=8*max(0,min(1,(-z-385)/38,(623+z)/132))
        return [((r-flute*(i%2))*sin(k),(r-flute*(i%2))*cos(k),z,i/n,(-293-z)/497) for i,k in enumerate(a)]
    rows=[lathe(*p) for p in profile]
    join('post',col,rows[0],[p[3] for p in col])
    strip('post',rows)
    def sole(p):return (*p[:3],.5+p[0]/108,.5+p[1]/108)
    for a,b in zip(rows[-1],rows[-1][1:]):
        face('sole',sole(a),sole(b),sole((0,0,-790)))
bay_index=0
for e in (-1,1):
    for s in (-1,1):
        def g(x,y,z):return (s*(1245+x),e*(610+y),z)
        housing(True)
        bay_index+=1
    def g(x,y,z):return (x,e*(610+y),z)
    housing(False)
    bay_index+=1

me=bpy.data.meshes.new('frame')
me.from_pydata(verts,[],polys)
me.update()
uv=me.uv_layers.new(name='UVMap')
uv.data.foreach_set('uv',np.array([c for p in uvdata for c in p],np.float32).ravel())
obj=bpy.data.objects.new('frame',me)
scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
bm=bmesh.new()
bm.from_mesh(me)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.normal_update()
bad=[ed for ed in bm.edges if not ed.is_manifold]
print('open/non-manifold edges',len(bad),'volume',bm.calc_volume(signed=True))
for ed in bad[:8]:print([list(v.co) for v in ed.verts])
print('min edge',min(e.calc_length() for e in bm.edges),[list(v.co) for v in min(bm.edges,key=lambda e:e.calc_length()).verts])
uvlay=bm.loops.layers.uv.active
for name in atlas:
    areas=[]
    for f in bm.faces:
        if groups[f.index]!=name:continue
        poly=[l[uvlay].uv for l in f.loops]
        a=sum(u.cross(v) for u,v in zip(poly,poly[1:]+poly[:1]))*524288
        areas.append(a)

    assert min(areas)*max(areas)>0,name
for ed in bm.edges:
    if ed.is_manifold: ed.smooth=ed.calc_face_angle()<.74
for f in bm.faces:f.smooth=True
bm.to_mesh(me)
bm.free()
me.calc_loop_triangles()
print('TRIS',len(me.loop_triangles))
def checkmesh(me):
    tris=[tuple(t.vertices) for t in me.loop_triangles]
    bvh=BVHTree.FromPolygons([v.co for v in me.vertices],tris,all_triangles=True)
    hits=[(i,j) for i,j in bvh.overlap(bvh) if i<j and set(tris[i]).isdisjoint(tris[j])]
    print('intersections',len(hits))
    assert not hits
    for i,j in hits[:5]:
        print([[np.round(np.array(me.vertices[k].co)*1000).tolist() for k in tris[t]] for t in (i,j)])
    print('min tri area mm2',min(t.area for t in me.loop_triangles)*1e6)
checkmesh(me)
setup()
if 'clay' in args:
    scene.display.shading.light='STUDIO'
    scene.display.shading.color_type='SINGLE'
    scene.display.shading.show_cavity=True
    scene.display.shading.cavity_type='BOTH'
    allviews('clay')
    readmodel('refs/felt-green')
    view('claycorner',(-1.4,-1.7,2),.62,(810,670),(-1.27,-.61,-.05))
else:
    exec(Path('finish.py').read_text())
