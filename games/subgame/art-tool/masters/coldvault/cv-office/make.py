"""Rebuild with node blender.mjs make.py
Optional arguments after -- include quick (reuse baked atlas), check (unlit rotations), verify (reimport), analyse (BVH), noimg (skip renders) or asset names.
"""
import bpy,os,sys,math,struct,json,subprocess,bmesh
from pathlib import Path
import numpy as np
from math import pi,cos,sin,sqrt,ceil
from mathutils import Vector,Matrix
from collections import defaultdict, Counter
root=Path(__file__).resolve().parent
os.chdir(root)
Path('out').mkdir(exist_ok=True)
Path('tmp').mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def host(script,*args):
    subprocess.run(['/opt/homebrew/bin/python3',str(root/script),*args],check=True,cwd=str(root))
sys.path.insert(0,str(root))
from atlas import cells as tiles
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
mat=bpy.data.materials.new('Patina')
maps=['BaseColor','Normal','ORM']
limits={'desk':5600,'desk-down':5600,'computer':6400,'chair':4000,'cabinet':4000,'locker':4000,'fume':7200,'bench-lab':7200,'extinguisher':2400,'plant-dead':2400,'board':2400,'screen':2400}
def key(p):return tuple(round(float(v),6) for v in p)
def mix(p,q,t):return tuple(x*(1-t)+y*t for x,y in zip(p,q))
def dist(p,q):return math.dist(p,q)
def cut(name,u=0,v=0,U=1,V=1):return (name,u,v,U,V)
def flip(name):return cut(name,1,0,0,1)
def uv(m,u,v):
    if not isinstance(m,str):
        m,a,b,c,d=m
        u,v=a+(c-a)*u,b+(d-b)*v
    x,y,w,h=tiles[m]
    return ((x+.5+(w-1)*u)/4096,1-(y+.5+(h-1)*v)/4096)
def F(points,m,coords):
    data=[]
    for p,(x,y) in zip(points,coords):
        if not data or key(p)!=data[-1][0]:data.append((key(p),uv(m,x,y)))
    if len(data)>1 and data[0][0]==data[-1][0]:data.pop()
    if len(data)>2:faces.append(data)
def Q(a,b,c,d,m,nx=1,ny=1):
    # corners in reading order from top left, with reflected repetitions
    name=m if isinstance(m,str) else m[0]
    if name not in ('reel','diagram','glass','file','drawer','crt','red','back','vinyl'):
        w,h=tiles[name][2:]
        if not isinstance(m,str):w*=abs(m[3]-m[1]);h*=abs(m[4]-m[2])
        dx=max(dist(a,b),dist(c,d));dy=max(dist(a,d),dist(c,b))
        nx=max(1,ceil(dx*1206/(w-1)))
        ny=max(1,ceil(dy*1206/(h-1)))
        if name in ('rim','edge','lip','ochre','void','grill') and dy>dx*2 and dy>.1:
            return Q(d,a,b,c,m)
        if nx==1 and ny==1 and name in ('sea','steel','bone','iron','shade','rubber','slate') :
            if dy<h/1800 and dx<w/1800:
                cx=max(.032,dx*1300/w);cy=max(.032,dy*1300/h)
                a0,b0,c1,d1=(0,0,1,1) if isinstance(m,str) else m[1:]
                sx=(c1-a0)*cx;sy=(d1-b0)*cy
                ox=a0+(c1-a0-sx)*(.47+.23*sin(19*c[0]+25*c[1]+17*c[2]))
                oy=b0+(d1-b0-sy)*(.52+.2*sin(13*c[0]-19*c[1]-13*c[2]))
                m=cut(name,ox,oy,ox+sx,oy+sy)
    else:nx=ny=1
    if nx==ny==1:
        return F([a,b,c,d],m,[(0,0),(1,0),(1,1),(0,1)])
    for j in range(ny):
        l,r=mix(a,d,j/ny),mix(b,c,j/ny)
        L,R=mix(a,d,(j+1)/ny),mix(b,c,(j+1)/ny)
        for i in range(nx):
            x,y=i%2,j%2
            F([mix(l,r,i/nx),mix(l,r,(i+1)/nx),mix(L,R,(i+1)/nx),mix(L,R,i/nx)],m,[(x,y),(1-x,y),(1-x,1-y),(x,1-y)])
def X(x,X,y,z,Z,m,n=1,k=1):Q((x,y,Z),(X,y,Z),(X,y,z),(x,y,z),m,n,k)
def Y(x,y,Y,z,Z,m,n=1,k=1):Q((x,y,Z),(x,Y,Z),(x,Y,z),(x,y,z),m,n,k)
def Z(x,X,y,Y,z,m,n=1,k=1):Q((x,Y,z),(X,Y,z),(X,y,z),(x,y,z),m,n,k)
def rect(x,X,y,Y,z,c=0):
    if not c:return [(x,y,z),(X,y,z),(X,Y,z),(x,Y,z)]
    return [(x+c,y,z),(X-c,y,z),(X,y+c,z),(X,Y-c,z),(X-c,Y,z),(x+c,Y,z),(x,Y-c,z),(x,y+c,z)]
def front(x,X,y,z,Z,c=0):
    return [(a,h,b) for a,b,h in rect(x,X,z,Z,y,c)]
def ring(p,q,ms,n=1,k=1,skip=(),wrap=None):
    # first loop low/inner, second high/outer
    for i in range(len(p)):
        if i in skip:continue
        j=(i+1)%len(p)
        if wrap:
            a,b=wrap[i:i+2]
            F([q[i],q[j],p[j],p[i]],ms,[(a,0),(b,0),(b,1),(a,1)])
        else:
            m=ms[i] if isinstance(ms,list) else ms
            if m:Q(q[i],q[j],p[j],p[i],m,n[i] if isinstance(n,list) else n,k)
def cap(p,m,axis=2):
    a,b=[i for i in [0,1,2] if i!=axis]
    l=min(i[a] for i in p);r=max(i[a] for i in p)
    h=min(i[b] for i in p);t=max(i[b] for i in p)
    F(p,m,[((i[a]-l)/(r-l),(t-i[b])/(t-h)) for i in p])
def deck(p,m,n=1,k=1,axis=2):
    if len(p)==4:Q(p[3],p[2],p[1],p[0],m,n,k);return
    # long center plateau with clipped corners
    l,r=p[0][0],p[1][0]
    Q(p[5],p[4],p[1],p[0],m,n,k)
    for i,j,a,b in [(0,5,7,6),(1,4,2,3)]:
        Q(p[j],p[b],p[a],p[i],m,1,k)
def bridge(p,q,m='iron'):
    # chamfered outside to four-sided opening
    if len(p)==len(q):return ring(q,p,m)
    for i in range(4):
        a,b=p[2*i:2*i+2];c=p[(2*i+2)%8]
        Q(a,b,q[(i+1)%4],q[i],m)
        F([b,c,q[(i+1)%4]],m,[(1,0),(1,1),(0,1)])
def block(x,X,y,Y,z,h,m,top=None,c=0,bottom=None,n=1):
    p=rect(x,X,y,Y,z,c);q=rect(x,X,y,Y,h,c)
    ring(p,q,m,n)
    if top:cap(q,top)
    if bottom:cap(p,bottom)
    return p,q
def circ(x,y,z,r,n,ax=2,start=0):
    def tr(a,b):
        return [(x,y+a,z+b),(x+a,y,z+b),(x+a,y+b,z)][ax]
    return [tr(r*cos(start+2*pi*i/n),r*sin(start+2*pi*i/n)) for i in range(n)]
def turn(x,y,levels,n,materials,top=None,bottom=None,ax=2,start=0,wraps=()):
    if HIGH:n*=2
    P=[]
    for h,r in levels:
        P.append(circ(*[(h,x,y),(x,h,y),(x,y,h)][ax],r,n,ax,start))
    for i,(p,q) in enumerate(zip(P,P[1:])):
        m=materials[i]
        ring(p,q,m,wrap=[j/n for j in range(n+1)] if i in wraps else None)
    if bottom:cap(P[0],bottom,ax)
    if top:cap(P[-1],top,ax)
    return P[0],P[-1]
def pipe(pts,r,m,n=6,end=None,base=None):
    if HIGH:n*=2
    prev=None
    for i,p in enumerate(pts):
        v=Vector(p)
        a=(v-Vector(pts[i-1])).normalized() if i else None
        b=(Vector(pts[i+1])-v).normalized() if i+1<len(pts) else None
        t=(a+b).normalized() if a and b else (a or b)
        if i==0:u=t.orthogonal().normalized()
        w=t.cross(u).normalized()
        u=w.cross(t).normalized()
        q=[tuple(v+(u*cos(2*pi*j/n)+w*sin(2*pi*j/n))*(r[i] if isinstance(r,list) else r)) for j in range(n)]
        if prev:ring(prev,q,m[i-1] if isinstance(m,list) else m,wrap=[j/n for j in range(n+1)])
        else:
            first=q
            if base:cap(q,base,max(range(3),key=lambda k:abs(t[k])))
        prev=q
    if end:cap(q,end,max(range(3),key=lambda k:abs(t[k])))
    return first,q
def stitch():
    # split all boundaries where adjacent panels have different tiling rates
    import mathutils
    # Only split T junctions on boundary edges. A spatial tree removes the quadratic scan.
    ed=Counter(tuple(sorted((poly[i-1][0],e[0]))) for poly in faces for i,e in enumerate(poly))
    pts=sorted(set(p for edge,count in ed.items() if count==1 for p in edge))
    if not pts:return faces
    tree=mathutils.kdtree.KDTree(len(pts))
    for j,p in enumerate(pts):tree.insert(p,j)
    tree.balance()
    A=np.array(pts)
    res=[]
    for f in faces:
        full=[]
        for j,(p,u) in enumerate(f):
            q,v=f[(j+1)%len(f)]
            full.append((p,u))
            line=np.array(q)-p
            if ed[tuple(sorted((p,q)))]!=1:continue
            possible=[idx for _,idx,_ in tree.find_range((np.array(q)+p)/2,math.dist(p,q)*.50001)]
            if len(possible)<=2:continue
            B=A[possible]-p
            t=B@line/(line@line)
            ids=np.flatnonzero((t>1e-5)&(t<.99999))
            ids=ids[np.sum((B[ids]-t[ids,None]*line)**2,axis=1)<1e-12]
            for l in sorted(ids,key=lambda b:t[b]):
                full.append((pts[possible[l]],mix(u,v,t[l])))
        res.append(full)
    return res
def compile_model(name,rotate=False):
    polys=stitch()
    idx={}
    loops=[[idx.setdefault(p,len(idx)) for p,u in poly] for poly in polys]
    P=np.array(list(idx))
    if rotate:
        P=P[:,[0,2,1]]*[1,-1,1]
    P-=np.r_[(P[:,:2].min(axis=0)+P[:,:2].max(axis=0))*.5,P[:,2].min()]
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(P.tolist(),[],loops)
    mesh.update()
    uvset=mesh.uv_layers.new(name='Enamel')
    uvset.data.foreach_set('uv',np.float32([v for poly in polys for p,u in poly for v in u]))
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    if name in ('desk','desk-down','locker','cabinet','bench-lab','fume','chair'):
        fold_edges(bm,name)
    if HIGH:
        edges=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>.48 and e.calc_length()>.016]
        bmesh.ops.bevel(bm,geom=edges,offset=.0018,segments=4,profile=.55,affect='EDGES',clamp_overlap=True)
        bm.normal_update()
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    if HIGH:return bm
    bm.normal_update()
    reproject(bm,name)
    for f in bm.faces:f.smooth=True
    for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle(0)<math.radians(51)
    loose=set(bm.faces)
    shells=[]
    while loose:
        chunk={loose.pop()}
        todo=list(chunk)
        while todo:
            for e in todo.pop().edges:
                for f in e.link_faces:
                    if f in loose:loose.remove(f);chunk.add(f);todo.append(f)
        shells.append(chunk)
    issues=Counter(len(e.link_faces) for e in bm.edges)
    bad=[f for f in bm.faces if f.calc_area()<1e-9]
    print(name,len(bm.faces),len(shells),'shells',issues,'bad',len(bad),'bounds',np.round(P.max(0)-P.min(0),4))
    for e in bm.edges:
        if len(e.link_faces)>2:print('MULTI',*[key(v.co) for v in e.verts])
    assert not bad and (name=='plant-dead' or set(issues)=={2})
    if 'analyse' in args:test(mesh,bm,shells)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    # angle and area weighting keeps formed sheet metal broad and flat
    mod=obj.modifiers.new('Sheet normals','WEIGHTED_NORMAL')
    mod.keep_sharp=True;mod.weight=35
    mod.mode='FACE_AREA_WITH_ANGLE'
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    mesh=obj.data
    stats[name]=[len(mesh.polygons),len(shells),[round(v,4) for v in P.max(0)-P.min(0)]]
    return obj
def export(obj):
    # Serialize Blender's split loop data without recompressing the shared JPEG.
    me=obj.data
    me.calc_tangents()
    streams={}
    index=[]
    for face in me.polygons:
        normal=face.normal
        for l in face.loop_indices:
            p=me.vertices[me.loops[l].vertex_index].co
            u,v=me.uv_layers.active.data[l].uv
            normal=me.corner_normals[l].vector
            t=me.loops[l].tangent
            value=(p.x,p.z,-p.y,normal.x,normal.z,-normal.y,u,1-v,t.x,t.z,-t.y,-me.loops[l].bitangent_sign)
            index.append(streams.setdefault(value,len(streams)))
    A=np.array(list(streams),dtype='<f4')
    views=[];access=[];data=bytearray()
    def add(b,target=None):
        view=dict(buffer=0,byteOffset=len(data),byteLength=len(b))
        if target:view['target']=target
        views.append(view)
        data.extend(b);data.extend(b'\0'*(-len(data)%4))
        return len(views)-1
    for a,ty in [(A[:,:3],'VEC3'),(A[:,3:6],'VEC3'),(A[:,6:8],'VEC2'),(np.array(index,dtype='<u2'),'SCALAR'),(A[:,8:],'VEC4')]:
        ind=ty=='SCALAR'
        access.append(dict(bufferView=add(a.tobytes(),34963 if ind else 34962),componentType=5123 if ind else 5126,count=len(a),type=ty))
        if len(access)==1:access[0].update(min=a.min(0).tolist(),max=a.max(0).tolist())
    jpg=[add(Path('hd/'+n+'.jpg').read_bytes()) for n in maps]
    doc=dict(asset={'version':'2.0','generator':'Blender | Canyon station'},scene=0,scenes=[dict(nodes=[0])],
        nodes=[dict(name=obj.name,mesh=0)],meshes=[dict(name=obj.name,primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2,TANGENT=4),indices=3,material=0)])],
        materials=[dict(name="Patina",pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2),metallicFactor=1,roughnessFactor=1),normalTexture=dict(index=1),occlusionTexture=dict(index=2),doubleSided=obj.name=='plant-dead')],
        textures=[dict(source=i) for i in range(3)],images=[dict(name=n,mimeType='image/jpeg',bufferView=jpg[i]) for i,n in enumerate(maps)],
        buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=access)
    j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    Path('out/'+obj.name+'.glb').write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(j)+len(data),len(j),0x4E4F534A)+j+struct.pack('<I4s',len(data),b'BIN\0')+data)

for source in ['buildlib.py','models.py','casting.py']:
    exec(compile(Path(source).read_text(),source,'exec'))
if 'analyse' in args:exec(Path('inspect_mesh.py').read_text())
stats={};models={}
todo=[a for a in args if a in library] or list(library)
if 'quick' not in args:
    HIGH=True
    for name in todo:
        if name=='desk-down':continue
        faces=[]; library[name]()
        high=compile_model(name)
        print(name,'high triangles',len(high.faces))
        transfer(name,high)
        high.free()
    host('paint.py')
HIGH=False
for name in todo:
    faces=[]
    library[name]()
    ob=compile_model(name,name=='desk-down')
    export(ob)
    models[name]=ob
    ob.hide_render=True
if len(todo)==12:
    json.dump(stats,open('tmp/count.json','w'))
    if 'draft' not in args:host('audit.py')
if 'verify' in args:
    exec(compile(Path('roundtrip.py').read_text(),'roundtrip.py','exec'))
if 'noimg' not in args:
    exec(compile(Path('review.py').read_text(),'review.py','exec'))
