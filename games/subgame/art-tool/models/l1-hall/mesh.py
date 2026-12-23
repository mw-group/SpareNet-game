run("density.py")
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
from collections import Counter
models={}; stats={}; soup={}
def start(name):
    global bm,vt,tex,model
    model=name;bm=bmesh.new();tex=bm.loops.layers.uv.new('UVMap');vt={}
def vertex(p):
    key=tuple(round(float(a),5) for a in p)
    if key not in vt:vt[key]=bm.verts.new(p)
    return vt[key]
def face(P,U,slot=0):
    pts=[vertex(p) for p in P]
    I=[j for j in range(len(pts)) if pts[j]!=pts[j-1]]
    if len(I)<3:return
    try:f=bm.faces.new([pts[j] for j in I])
    except:log('bad polygon',P);raise
    f.material_index=slot
    for l,j in zip(f.loops,I):
        u,v=U[j]
        if not (0<=u<=1024 and 0<=v<=1024):raise ValueError((model,u,v,P))
        l[tex].uv=(u/1024,1-v/1024)
def mapped(P,k,coords,slot=0):
    face(P,[uv(k,u,v) for u,v in coords],slot)
def cut(out,holes,project,paint,extra=[]):
    V=[]; loops=[]
    for loop in [out]+holes:
        loops.append(list(range(len(V),len(V)+len(loop))))
        V+=loop
    V+=extra
    P=[Vector(project(v)) for v in V]
    verts,_,tris,index,_,_=delaunay_2d_cdt(P,[],loops,3,1e-6,True)
    for tri in tris:
        if any(len(index[i])!=1 for i in tri):raise ValueError(('cut',[(verts[i][:],index[i]) for i in tri]))
        pts=[V[index[i][0]] for i in tri]
        c=sum((verts[i] for i in tri),Vector((0,0)))/3
        def inside(ids):
            x,y=c; count=0
            for n,i in enumerate(ids):
                a,b=P[ids[n-1]];d,e=P[i]
                if (b>y)!=(e>y) and x<a+(y-b)*(d-a)/(e-b):count+=1
            return count%2
        if not any(inside(loop) for loop in loops[1:]) and inside(loops[0]):
            face(pts,[paint(p) for p in pts])
def planar(P,k='pave',axes=(0,1),rect=None):
    if rect==None:
        X,Y=zip(*[(p[axes[0]],p[axes[1]]) for p in P])
        rect=min(X),max(X),min(Y),max(Y)
    x0,x1,y0,y1=rect
    mapped(P,k,[((p[axes[0]]-x0)/(x1-x0),1-(p[axes[1]]-y0)/(y1-y0)) for p in P])
def loopbridge(A,B,k,va=0,vb=1,span=1,closed=True,phase=0):
    n=len(A) if closed else len(A)-1
    for i in range(n):
        j=(i+1)%len(A)
        a=mirror((i%span)/span+phase) if phase else i%span/span
        b=mirror((i%span+1)/span+phase) if phase else (i%span+1)/span
        mapped([A[i],A[j],B[j],B[i]],k,[(a,va),(b,va),(b,vb),(a,vb)])
def quad(P,k,va=1,vb=0,l=0,r=1,slot=0):
    mapped(P,k,[(l,va),(r,va),(r,vb),(l,vb)],slot)
def dist(a,b):return (Vector(a)-Vector(b)).length
def side(s,x,d,z):
    return [(x,-d,z),(d,x,z),(-x,d,z),(-d,-x,z)][s%4]
def un(s,p):return [p[0],p[1],-p[0],-p[1]][s%4]
def outline(w,b,t,bevel):
    a=bevel
    return [(-w+a,b),(w-a,b),(w,b+a),(w,t-a),(w-a,t),(-w+a,t),(-w,t-a),(-w,b+a)]
def ringrad(n,cx,cz,r,phase=0):
    return [(cx+r*cos(i*2*pi/n+phase),cz+r*sin(i*2*pi/n+phase)) for i in range(n)]
def end():
    bm.normal_update()
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.normal_update();bm.faces.ensure_lookup_table();bm.faces.index_update()
    groups=[]
    todo=set(bm.faces)
    while todo:
        f=todo.pop(); group=[f]
        for g in group:
            for e in g.edges:
                for h in e.link_faces:
                    if h in todo:group.append(h);todo.remove(h)
        groups.append(group)
        bmesh.ops.recalc_face_normals(bm,faces=group);bm.normal_update()
        vol=sum(f.calc_area()*f.normal.dot(f.calc_center_median()) for f in group)
        # A detached underside is viewed from inside the room. It has no
        # closing rim on the bearing strip, so orient it toward the floor.
        if model=='hall-roof':
            underside=max(v.co.z for f in group for v in f.verts)<5.2
            projected=sum(f.calc_area()*f.normal.z for f in group)
            flip=(projected<0)!=underside
        else:flip=vol<0
        if flip:bmesh.ops.reverse_faces(bm,faces=group)
    bm.normal_update()
    bad=[e for e in bm.edges if len(e.link_faces)>2 or e.is_manifold and not e.is_contiguous]
    ed=[e for e in bm.edges if e.is_boundary]
    def endpoints(e):return [tuple(round(x,3) for x in v.co) for v in e.verts]
    tree=BVHTree.FromBMesh(bm)
    clashes=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
    er=[e for e in ed if max(v.co.z for v in e.verts)>-0.89]
    log(model, len(bm.faces),'triangles',len(groups),'shells',len(ed),'open edges',len(er),'high',len(bad),'bad',len(clashes),'hits','shortest',round(min(e.calc_length() for e in bm.edges),4))
    if er and model!='hall-roof': log('  boundaries',list(map(endpoints,er[:6])))
    if bad:log('  bad',list(map(endpoints,bad[:6])))
    if min(e.calc_length() for e in bm.edges)<.08:log("short",[endpoints(e) for e in bm.edges if e.calc_length()<.08][:9])
    if clashes:log('  hits',[[tuple(round(t,4) for t in bm.faces[q].calc_center_median()) for q in pair] for pair in clashes[:6]])
    assert not bad and not clashes and (not er or model=='hall-roof'),model
    stats[model]=(len(bm.faces),len(groups),len(ed))
    for f in bm.faces:f.smooth=True
    for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle(0)<1.19
    refine_uv()
    me=bpy.data.meshes.new(model);bm.to_mesh(me);bm.free();me.update()
    models[model]=me
    soup[model]=(np.array([[me.vertices[i].co[:] for i in p.vertices] for p in me.polygons]),np.array([[(1024*l.uv.x,1024-1024*l.uv.y) for l in [me.uv_layers[0].data[j] for j in p.loop_indices]] for p in me.polygons]))
