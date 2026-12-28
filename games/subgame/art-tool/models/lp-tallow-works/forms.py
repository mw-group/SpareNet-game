import math,os,json,struct
from math import sin,cos,pi,sqrt
import numpy as np
import bpy,bmesh,atlas
from mathutils import Vector
from collections import Counter
tau=2*pi
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,m):return tuple(x*m for x in a)
def mix(a,b,m):return add(a,mul(sub(b,a),m))
def norm(a):return mul(a,1/math.dist(a,(0,0,0)))
def cross(x,y):return tuple(Vector(x).cross(Vector(y)))
def move(ps,v):return [add(p,v) for p in ps]
def off(p,u,x,v,y):return add(p,add(mul(u,x),mul(v,y)))
def mean(ps):return tuple(np.mean(ps,axis=0))
def scale(ps,s,c=None):
    if c is None:c=mean(ps)
    return [mix(c,p,s) for p in ps]
Z=(0,0,1);X=(1,0,0);Y=(0,1,0)
def start(tag):
    global verts,fs,lookup,part,model
    model=tag; verts=[];fs=[];lookup={};part='hard'
def vid(p):
    p=tuple(round(float(c),6) for c in p)
    if p not in lookup:
        lookup[p]=len(verts)
        verts.append(p)
    return lookup[p]
def face(ps,k='iron',uvs=None,ob=None):
    if uvs is None:uvs=[(0,0),(1,0),(1,1),(0,1)]
    ids=tuple(map(vid,ps))
    assert len(set(ids))==len(ids) and len(ids)==len(uvs),(ids,ps,k)
    fs.append((ids,ob or part,[atlas.uv(k,*uv) for uv in uvs]))
def flat(ps,k='iron',axes=(0,1),ob=None):
    p=np.array(ps)[:,axes]
    face(ps,k,(p-p.min(0))/np.ptp(p,axis=0),ob)
def quad(a,b,i):
    j=(i+1)%len(a)
    return [a[i],a[j],b[j],b[i]]
def tile(ps,k,x=0,y=0,r=1,t=1,ob=None):
    face(ps,k,[(x,y),(r,y),(r,t),(x,t)],ob)
def wrap(a,b,k,rep=1,lo=0,hi=1,skip=(),ob=None):
    n=len(a)
    assert n==len(b)
    for i in range(n):
        if i in skip:continue
        u=(i*rep)%n/n
        tile(quad(a,b,i),k,u,lo,u+rep/n,hi,ob)
def rect(w,d,c,z,x=0,y=0):
    return [(a+x,b+y,z) for a,b in [(-w+c,-d),(w-c,-d),(w,-d+c),(w,d-c),(w-c,d),(-w+c,d),(-w,d-c),(-w,-d+c)]]
def plane(w,d,z,x=0,y=0):
    return [(x-w,y-d,z),(x+w,y-d,z),(x+w,y+d,z),(x-w,y+d,z)]
def belt(a,b,k,corner=None,skip=(),lo=0,hi=1):
    for i in range(8):
        if i in skip:continue
        key=k if isinstance(k,str) else k[i//2]
        if i%2:tile(quad(a,b,i),corner or key,.34,lo,.43,hi)
        else:tile(quad(a,b,i),key,0,lo,1,hi)
def cyl(r,z,n=16,x=0,y=0,phase=0):
    return [(x+r*sin(i*tau/n+phase),y-r*cos(i*tau/n+phase),z) for i in range(n)]
def lathe(x,y,n,profile,cap=None,bottom=None):
    a=None
    for r,z,*args in profile:
        b=cyl(r,z,n,x,y)
        if a:wrap(a,b,*args)
        elif bottom:flat(b,bottom)
        a=b
    if cap:flat(a,cap)
    return a
def turned(prof,cap=None,bottom=None,x=0,y=0):
    a=None
    for w,d,c,z,*args in prof:
        b=rect(w,d,c,z,x,y)
        if a:belt(a,b,*args)
        elif bottom:flat(b,bottom)
        a=b
    if cap:flat(a,cap)
    return a
def section(p,u,v,n,r=1,ph=-pi*.75):
    return [off(p,u,r*cos(ph+tau*i/n),v,r*sin(ph+tau*i/n)) for i in range(n)]
def quarters(r):
    n=len(r)//4
    return [r[i*n:(i+1)*n]+[r[((i+1)*n)%len(r)]] for i in range(4)]
def connect(a,b,k,uv=None,ob=None):
    # Four monotone strips join two loops with different sampling.
    for A,B in zip(a,b):
        na,nb=len(A)-1,len(B)-1;i=j=0
        while i<na or j<nb:
            ii=(i+1)/na;jj=(j+1)/nb
            if i==na:ii=5
            if j==nb:jj=5
            if abs(ii-jj)<.00001 and na==nb:
                p=[A[i],A[i+1],B[j+1],B[j]];i+=1;j+=1
            elif (i+.5)/na<(j+.5)/nb and i<na or j==nb:
                p=[A[i],A[i+1],B[j]];i+=1
            else:p=[A[i],B[j+1],B[j]];j+=1
            if uv:face(p,k,[uv(q) for q in p],ob)
            else:
                if len(p)==4:face(p,k)
                else:face(p,k,[(0,0),(1,0),(.5,1)])
def frame(ps,cols=1,rows=1):
    return [ps[:cols+1],ps[cols:cols+rows+1],ps[cols+rows:2*cols+rows+1],ps[2*cols+rows:]+[ps[0]]]
def local(center,u,v,w,d):
    def project(q):
        q=sub(q,center)
        return (.5+sum(a*b for a,b in zip(q,u))/(w*2),.5+sum(a*b for a,b in zip(q,v))/(d*2))
    return project
def shell(a,u,v,p,w,h,k='iron',n=12):
    b=section(p,mul(u,w),mul(v,h),n)
    uv=local(p,u,v,w,h)
    def project(q):
        s,t=uv(q)
        return (max(0,min(1,.5+(s-.5)*.48)),max(0,min(1,.5+(t-.5)*.48)))
    connect(a,quarters(b),k,project)
    return b
def mount(q,tex,r,depth=.09,center=None,cols=1,n=16,bg='iron'):
    # circular bezel or arched firebox replaces the middle of a cast plate
    outer=frame(q,cols)
    u=norm(sub(q[cols],q[0]));v=norm(sub(q[-1],q[0]));w=norm(cross(u,v))
    if center is None:center=mean(q)
    uvback=local(mean([q[0],q[cols],q[cols+1],q[-1]]),u,v,math.dist(q[cols],q[0])/2,math.dist(q[0],q[-1])/2)
    fire=tex=='fire'
    if model=='boiler':
        bg='halo' if fire else 'shroud'
        def uvback(qp):
            dx=sum(a*b for a,b in zip(qp,u));dy=sum(a*b for a,b in zip(qp,w))
            return .5+math.atan2(dx,dy)/(pi*.5),(qp[2]-q[0][2])/(q[-1][2]-q[0][2])

    if fire:
        sel=[(-1,-1),(1,-1),(1,.05)]+[(cos(i*pi/10),.05+.95*sin(i*pi/10)) for i in range(1,11)]
        def split(ps):return [ps[:2],ps[1:5],ps[4:11],ps[10:]+[ps[0]]]
        light=[(-.71,-.77),(.71,-.77),(.71,.05)]+[(.71*cos(i*pi/10),.05+.67*sin(i*pi/10)) for i in range(1,11)]
    else:
        sel=[(cos(-pi*.75+tau*i/n),sin(-pi*.75+tau*i/n)) for i in range(n)]
        split=quarters
        light=[mul(t,.815 if tex=='dial' else .64) for t in sel]
    def loop(d,s,pts=sel):return [off(add(center,mul(w,d)),u,x*r*s,v,y*r*s) for x,y in pts]
    base=loop(0,1.055)
    connect(outer,split(base),bg,uvback)
    bevel=loop(depth*.78,1.035)
    wrap(base,bevel,'steel',1,.18,.87)
    top=loop(depth,1)
    wrap(bevel,top,'gold',1,.28,1)
    inset=loop(depth-.012,1,light)
    proj=local(center,u,v,r,r)
    connect(split(top),split(inset),tex,proj)
    if tex=='gem':
        glass=loop(depth+.019,.8,light)
        connect(split(inset),split(glass),tex,proj,'hard-light')
        inset=glass
    angle=0
    if tex=='dial':
        angle=.78 if center[0]>.6 else -.53 if center[1]>.6 else 0
    def rotate(st):
        x,y=sub(st,(.5,.5));return (.5+x*cos(angle)-y*sin(angle),.5+x*sin(angle)+y*cos(angle))
    face(inset,tex,[rotate(proj(t)) for t in inset],'hard-light')
def relief(q,k,s=.9,d=.02,edge='steel',outer='iron',inner=None,ob=None):
    a=scale(q,s)
    b=move(scale(q,s*.94),mul(norm(cross(sub(q[1],q[0]),sub(q[3],q[0]))),d))
    wrap(q,a,outer,4)
    wrap(a,b,edge,4)
    face(b,k,ob=ob)
def geo(tag):
    mesh=bpy.data.meshes.new(tag)
    # Fit the finished cage to the reference bounds about the original game pivot.
    with open('refs/p-'+tag+'.glb','rb') as glb:
        glb.seek(12)
        size=struct.unpack('<I',glb.read(4))[0];glb.seek(20)
        ref=json.loads(glb.read(size))
    boxes=[ref['accessors'][p['attributes']['POSITION']] for m in ref['meshes'] for p in m['primitives']]
    l,u=[np.stack([b[k] for b in boxes]) for k in ('min','max')]
    lower=l.min(0);upper=u.max(0)
    mn=np.array([lower[0],-upper[2],0])
    mx=np.array([upper[0],-lower[2],upper[1]])
    points=np.array(verts)
    cage=mn+(points-points.min(0))*(mx-mn)/np.ptp(points,axis=0)
    mesh.from_pydata(cage.tolist(),[],[f[0] for f in fs]);mesh.update()
    uv=mesh.uv_layers.new()
    for poly,(idx,name,tex) in zip(mesh.polygons,fs):
        for loop,t in zip(poly.loop_indices,tex):uv.data[loop].uv=t
    bm=bmesh.new();bm.from_mesh(mesh)
    for i,f in enumerate(bm.faces):f.material_index=['hard','hard-light','soft'].index(fs[i][1])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    open_edges=[e for e in bm.edges if len(e.link_faces)!=2 or not e.is_contiguous]
    if open_edges:print(tag,'open/nonmanifold edges',len(open_edges),[tuple(round(a,4) for a in v.co) for e in open_edges[:3] for v in e.verts])
    assert not open_edges, "Open or inconsistently wound surface"
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    from mathutils.bvhtree import BVHTree
    bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    hits=[]
    for i,j in tree.overlap(tree):
        if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts):
            hits.append((i,j))
    if hits:
        print(tag,'nonadjacent intersections',len(hits))
        with open('tmp/'+tag+'-intersections.txt','w') as check:
            for i,j in hits:print([[tuple(round(c,4) for c in v.co) for v in bm.faces[f].verts] for f in (i,j)],file=check)
    assert not hits, "Surface intersection"
    bm.to_mesh(mesh);bm.free();mesh.update()
    print(tag,len(mesh.polygons),'triangles',Counter(f.material_index for f in mesh.polygons),flush=True)
    return mesh
def export(tag):
    mesh=geo(tag)
    # Write Blender's triangulated loops without exporter image conversions or material renaming
    g=dict(asset=dict(version='2.0',generator='Tallow Works / Blender '+bpy.app.version_string),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[],images=[],textures=[dict(source=0)],extensionsUsed=['KHR_materials_unlit'])
    blob=bytearray()
    def buffer(data):
        i=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=len(data)))
        blob.extend(data);blob.extend(bytes((-len(blob))%4))
        return i
    def accessor(data,dtype,kind):
        a=np.asarray(data,dtype)
        if kind=='VEC3':a=a[:,[0,2,1]].copy();a[:,2]*=-1
        if kind=='VEC2':a[:,1]=1-a[:,1]
        a=np.ascontiguousarray(a)
        k=len(g['accessors']);ac=dict(bufferView=buffer(a.tobytes()),componentType=5126 if dtype=='f' else 5123,count=len(data),type=kind)
        if kind=='VEC3':ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        g['accessors'].append(ac)
        return k
    g['images'].append(dict(name='Chandler',mimeType='image/jpeg',bufferView=buffer(open('tmp/chandler.jpg','rb').read())))
    for slot in [2,0,1]:
        ps=[p for p in mesh.polygons if p.material_index==slot]
        if not ps:continue
        i=len(g['nodes'])
        n,m,mat=[('hard','hard','solid'),('hard-light','hard.001','lit_shine'),('soft','soft','wax')][slot]
        g['scenes'][0]['nodes'].append(i)
        g['nodes'].append(dict(name=n,mesh=i))
        g['materials'].append(dict(name=mat,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0),extensions=dict(KHR_materials_unlit={})))
        v=[];uv=[];no=[];ix=[];table={}
        for p in ps:
            for li in p.loop_indices:
                loop=mesh.loops[li];vid=loop.vertex_index
                normal=tuple(mesh.corner_normals[li].vector); t=tuple(mesh.uv_layers.active.data[li].uv)
                key=(vid,normal,t)
                if key not in table:
                    table[key]=len(v);v.append(tuple(mesh.vertices[vid].co));no.append(normal);uv.append(t)
                ix.append(table[key])
        att=dict(POSITION=accessor(v,'f','VEC3'),NORMAL=accessor(no,'f','VEC3'),TEXCOORD_0=accessor(uv,'f','VEC2'))
        g['meshes'].append(dict(name=m,primitives=[dict(attributes=att,indices=accessor(ix,'H','SCALAR'),material=i)]))
    g['buffers']=[dict(byteLength=len(blob))]
    data=json.dumps(g,separators=(',',':')).encode();data+=b' '*((-len(data))%4)
    with open('out/p-'+tag+'.glb','wb') as file:
        file.write(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(blob),len(data),b'JSON'))
        file.write(data);file.write(struct.pack('<I4s',len(blob),b'BIN\0'));file.write(blob)
    bpy.data.meshes.remove(mesh)
def grid(q,us=(0,1),vs=(0,1),s=.964,k='iron',push=0):
    # Inset and partition a plate without T-junctions.
    if isinstance(s,tuple):
        x,y=(1-s[0])/2,(1-s[1])/2
        a,b,c,d=[mix(mix(q[0],q[1],u),mix(q[3],q[2],u),v) for u,v in [(x,y),(1-x,y),(1-x,1-y),(x,1-y)]]
    else:
        a,b,c,d=move(scale(q,s),mul(norm(cross(sub(q[1],q[0]),sub(q[3],q[0]))),push))
    rows=[[mix(mix(a,d,v),mix(b,c,v),u) for u in us] for v in vs]
    bd=[rows[0],[row[-1] for row in rows],rows[-1][::-1],[row[0] for row in rows[::-1]]]
    axis=norm(sub(q[1],q[0]))
    perp=norm(cross(cross(axis,sub(q[3],q[0])),axis))
    connect(frame(q),bd,k,local(mean(q),axis,perp,max(math.dist(q[0],q[1]),math.dist(q[2],q[3]))/2,math.dist(q[0],q[3])/2))
    return [[ [L[i],L[i+1],H[i+1],H[i]] for i in range(len(us)-1)] for L,H in zip(rows,rows[1:])]
def squared(r,k,s=.94):
    a=scale([r[i] for i in [0,1,4,5]],s)
    connect([r[:2],r[1:5],r[4:6],r[5:]+[r[0]]],quarters(a),k,local(mean(r),X,Y,math.dist(r[2],r[7])*.5,math.dist(r[0],r[5])*.5))
    return a
