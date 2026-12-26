"""Run with node blender.mjs make.py. The -- proof and -- gallery flags
also import the delivered binaries and render them with emission."""
import os,sys,subprocess,json,struct,math
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import numpy as np
from math import sin,cos,pi,tau
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
args=sys.argv[sys.argv.index('--')+1:]
complete=not [t for t in args if t!='--'] or 'all' in args
if complete:args.extend(['paint','stages','gallery','detail'])
OUT=ROOT/'out'
OUT.mkdir(exist_ok=True)
TMP=ROOT/'tmp'
TMP.mkdir(exist_ok=True)
if 'paint' in args or not Path('paint/set.jpg').exists():
    subprocess.run(['/opt/homebrew/bin/python3','atlas.py'],check=True)
TEX=Path('paint/set.jpg').read_bytes()
trims=json.loads(Path('paint/trims.json').read_text())
def tex(key,uv):
    if isinstance(key,str):key=(key,0,0,1,1)
    k,u,v,r,b=key
    if k=='lead':
        k='ingot'
        if abs(r-u)<.8:
            span=min(.99,abs(r-u)*3.92)
            u,r=((1-span)*u,(1-span)*u+span) if r>u else ((1-span)*u+span,(1-span)*u)
    x,y,X,Y=trims[k]
    return [((x+(X-x)*(u+a*(r-u)))/1024,1-(y+(Y-y)*(v+j*(b-v)))/1024) for a,j in uv]
def tile(k,j=0,w=.32,t=.02,b=.99):
    q=(j*.38196601+.062)%(1-w) if w<1 else 0
    return (k,q+w if j%2 else q,t,q if j%2 else q+w,b)
def rect(x,y,z,dx=0,dy=0):
    return [(dx+a*x,dy+b*y,z) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def strip(P,Q):return [P[0],P[1],Q[1],Q[0]]
def pairs(P):return list(zip(P,P[1:]+P[:1]))
def bounds(P,ax):
    return [(min(p[i] for p in P),max(p[i] for p in P)) for i in ax]
def project(P,k,ax=(0,1),box=None):
    (a,b),(c,d)=box or bounds(P,ax)
    return tex(k,[((p[ax[0]]-a)/(b-a),1-(p[ax[1]]-c)/(d-c)) for p in P])
def poly(P,k='lead',uv=None):
    if uv is None:
        if len(P)==4:uv=tex(k,[(0,1),(1,1),(1,0),(0,0)])
        elif len(P)==3:uv=tex(k,[(0,1),(1,1),(.5,0)])
        else:uv=project(P,k)
    geo.append(([tuple(round(v+d,6) for v,d in zip(p,offset)) for p in P],uv))
def cap(P,k='lead',holes=None,ax=(0,1),box=None):
    # Triangulate a joint with a shared perimeter, including every mortise
    loops=[P]+(holes or [])
    V=sum(loops,[])
    uv=project(V,k,ax,box)
    if not holes:
        poly(V,uv=uv)
        return
    def flat(p):return (p[ax[0]],p[ax[1]])
    ed=[]
    m=0
    for l in loops:
        ed+=pairs(list(range(m,m+len(l))))
        m+=len(l)
    verts,edges,fs,orig,_,_=delaunay_2d_cdt([Vector(flat(p)) for p in V],ed,[],0,1e-6)
    def inside(x,y,L):
        return sum(1 for (r,s),(t,u) in pairs(list(map(flat,L))) if (s>y)!=(u>y) and r+(t-r)*(y-s)/(u-s)>x)%2
    for f in fs:
        x,y=(sum(verts[j][i] for j in f)/3 for i in range(2))
        if inside(x,y,P) and not any(inside(x,y,l) for l in holes or []):
            ids=[orig[j][0] for j in f]
            poly([V[t] for t in ids],uv=[uv[t] for t in ids])
def join(A,B,k='lead',skip=()):
    assert len(A)==len(B)
    for j,(p,q) in enumerate(zip(pairs(A),pairs(B))):
        if j in skip:continue
        key=k(j) if callable(k) else k
        if key: poly(strip(p,q),key)
def stack(R,K,top=None,bot=None):
    for l,h,k in zip(R,R[1:],K):join(l,h,k)
    if top:cap(R[-1],top)
    if bot:cap(R[0],bot)
def sweep(rings,k='rail',start=False,end=False):
    for j,(A,B) in enumerate(zip(rings,rings[1:])):
        for i,(p,q) in enumerate(zip(pairs(A),pairs(B))):
            poly([p[0],q[0],q[1],p[1]],k(i,j) if callable(k) else k)
    if start:poly(rings[0],k if not callable(k) else k(0,0))
    if end:poly(rings[-1],k if not callable(k) else k(0,0))
def hring(x,y,z,a,b,n=8,phase=0):
    return [(x+a*cos(phase+tau*j/n),y+b*sin(phase+tau*j/n),z) for j in range(n)]
def profile(points,depth,axis=1):
    return [[(x,v,z) if axis==1 else (v,x,z) for x,z in points] for v in [-depth,depth]]
def shift(x=0,y=0,z=0):
    global offset
    offset=(x,y,z)
def pack(name,limit,opening=False):
    verts={}
    F=[]
    for pts,uv in geo:
        f=[verts.setdefault(p,len(verts)) for p in pts]
        assert len(set(f))==len(f),(name,pts)
        F.append(f)
    me=bpy.data.meshes.new('hard')
    me.from_pydata(list(verts),[],F)
    me.update()
    layer=me.uv_layers.new(name='UVMap')
    for p,(_,uv) in zip(me.polygons,geo):
        for t,uv0 in zip(p.loop_indices,uv):layer.data[t].uv=uv0
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    loose=0;costs=[]
    seen=set()
    for f in bm.faces:
        if f in seen:continue
        loose+=1
        todo=[f];g=[]
        while todo:
            a=todo.pop()
            if a in seen:continue
            g.append(a);seen.add(a)
            for e in a.edges:todo.extend(e.link_faces)
        costs.append(len(g))
        if name.startswith('sw-groove') and g[0].normal.z<0:bmesh.ops.reverse_faces(bm,faces=g)
        if name.startswith('sw-six-gap') and len(g)<=10 and max(v.co.z for a in g for v in a.verts)<.016 and g[0].normal.z<0:bmesh.ops.reverse_faces(bm,faces=g)
        if name.startswith('sw-chain') and sum(f.normal.xy.dot(f.calc_center_median().xy) for f in g)<0:
            bmesh.ops.reverse_faces(bm,faces=g)
        if name.startswith('sw-trim') and any(e.is_boundary for f in g for e in f.edges) and max(g,key=lambda f:f.calc_center_median().z).normal.z<0:
            bmesh.ops.reverse_faces(bm,faces=g)
    bd=[e for e in bm.edges if e.is_boundary]
    bad=[e for e in bm.edges if not e.is_manifold and not e.is_boundary]
    deg=[f for f in bm.faces if f.calc_area()<1e-7]
    if bad or (bd and not opening) or deg:
        print('WARN',name,'nonmanifold',len(bad),'flat',len(deg),'boundary',len(bd),[str([tuple(round(c,3) for c in v.co) for v in e.verts]) for e in (bad+bd)[:7]])
    bm.to_mesh(me)
    bm.free()
    me.update()
    nt=len(me.polygons)
    print(name,nt,'/',limit,costs,loose,'shells',len(bd),'open', 'OVER BUDGET' if nt>limit else '')
    assert not bad and not deg and (not bd or opening) and nt<=limit,name
    report[name]=[nt,limit,loose,len(bd)]
    # Explicit glTF packing preserves the exact same JPEG stream in all files.
    uri={}
    faces=[]
    for f in me.polygons:
        tri=[]
        for a in f.loop_indices:
            loop=me.loops[a]
            x,y,z=me.vertices[loop.vertex_index].co
            nx,ny,nz=f.normal
            u,v=me.uv_layers.active.data[a].uv
            key=(x,z,-y,nx,nz,-ny,u,1-v)
            tri.append(uri.setdefault(key,len(uri)))
        faces.append(tri)
    buf=bytearray();views=[];acc=[]
    def chunk(data,target=None):
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)))
        if target:views[-1]['target']=target
        buf.extend(data);buf.extend(b'\0'*(-len(buf)%4))
    ar=np.array(list(uri),dtype='<f4')
    for vals,kind in zip([ar[:,:3],ar[:,3:6],ar[:,6:],np.array(faces,dtype='<u2').flatten()],['VEC3','VEC3','VEC2','SCALAR']):
        ind=kind=='SCALAR'
        chunk(vals.tobytes(),34963 if ind else 34962)
        acc.append(dict(bufferView=len(views)-1,componentType=5123 if ind else 5126,count=len(vals),type=kind))
        if not ind:acc[-1].update(min=vals.min(0).tolist(),max=vals.max(0).tolist())
    chunk(TEX)
    ext='KHR_materials_unlit'
    gl=dict(asset=dict(version='2.0',generator='Cold Foundry / Blender'),scene=0,scenes=[dict(nodes=[0])],
        nodes=[dict(name='hard',mesh=0)],meshes=[dict(name='hard',primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0)])],
        extensionsUsed=[ext],materials=[dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0),extensions={ext:{}})],
        textures=[dict(source=0)],images=[dict(bufferView=4,mimeType='image/jpeg',name='Foundry')],buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=acc)
    js=json.dumps(gl,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    (OUT/(name+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    bpy.data.meshes.remove(me)
def build():
    for k,(fun,near,far,op) in specs.items():
        for flag in [False,True]:
            shift()
            geo.clear()
            fun(flag)
            if not geo: continue
            pack('sw-'+k+('-far' if flag else ''),far if flag else near,op)
    (TMP/'counts.json').write_text(json.dumps(report))
specs={}
report={}
geo=[]
for part in ['forge','casts']:
    if Path(part+'.py').exists():exec(compile(Path(part+'.py').read_text(),part+'.py','exec'))
if 'read' not in args:build()
if any(a in args for a in ['gallery','proof','stages','studies','detail']):
    exec(compile(Path('studio.py').read_text(),'studio.py','exec'))

if complete:
    subprocess.run(['/opt/homebrew/bin/python3','publish.py'],check=True)
