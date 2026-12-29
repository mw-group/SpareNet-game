"""Rebuild with node blender.mjs make.py
Optional arguments after -- : quick (reuse atlas), check (angles), names (subset), noimg.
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
if 'quick' not in args:host('paint.py')
tiles=json.load(open('tiles.json'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
tex=bpy.data.images.load(str(root/'enamel.jpg'))
mat=bpy.data.materials.new('Patina')
mat.use_nodes=True
nodes=mat.node_tree.nodes
nodes.clear()
output=nodes.new('ShaderNodeOutputMaterial')
emit=nodes.new('ShaderNodeEmission')
img=nodes.new('ShaderNodeTexImage')
img.image=tex
mat.node_tree.links.new(emit.inputs[0],img.outputs[0])
mat.node_tree.links.new(output.inputs[0],emit.outputs[0])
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
    return ((x+.5+(w-1)*u)/1024,1-(y+.5+(h-1)*v)/1024)
def F(points,m,coords):
    data=[]
    for p,(x,y) in zip(points,coords):
        if not data or key(p)!=data[-1][0]:data.append((key(p),uv(m,x,y)))
    if len(data)>1 and data[0][0]==data[-1][0]:data.pop()
    if len(data)>2:faces.append(data)
def Q(a,b,c,d,m,nx=1,ny=1):
    # corners in reading order from top left, with reflected repetitions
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
        elif base:cap(q,base,max(range(3),key=lambda k:abs(t[k])))
        prev=q
    if end:cap(q,end,max(range(3),key=lambda k:abs(t[k])))
def stitch():
    # split all boundaries where adjacent panels have different tiling rates
    pts=list(set(p for f in faces for p,u in f))
    A=np.array(pts)
    res=[]
    for f in faces:
        full=[]
        for j,(p,u) in enumerate(f):
            q,v=f[(j+1)%len(f)]
            full.append((p,u))
            line=np.array(q)-p
            if line@line<.00016:continue
            B=A-p
            t=B@line/(line@line)
            ids=np.flatnonzero((t>1e-5)&(t<.99999))
            ids=ids[np.sum((B[ids]-t[ids,None]*line)**2,axis=1)<1e-12]
            for l in sorted(ids,key=lambda b:t[b]):
                full.append((pts[l],mix(u,v,t[l])))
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
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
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
    if 'analyse' in args:test(mesh,bm,shells)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    stats[name]=[len(mesh.polygons),len(shells),[round(v,4) for v in P.max(0)-P.min(0)]]
    return obj
def export(obj):
    # Serialize Blender's split loop data without recompressing the shared JPEG.
    me=obj.data
    streams={}
    index=[]
    for face in me.polygons:
        normal=face.normal
        for l in face.loop_indices:
            p=me.vertices[me.loops[l].vertex_index].co
            u,v=me.uv_layers.active.data[l].uv
            value=(p.x,p.z,-p.y,normal.x,normal.z,-normal.y,u,1-v)
            index.append(streams.setdefault(value,len(streams)))
    A=np.array(list(streams),dtype='<f4')
    views=[];access=[];data=bytearray()
    def add(b,target=None):
        view=dict(buffer=0,byteOffset=len(data),byteLength=len(b))
        if target:view['target']=target
        views.append(view)
        data.extend(b);data.extend(b'\0'*(-len(data)%4))
        return len(views)-1
    for a,ty in [(A[:,:3],'VEC3'),(A[:,3:6],'VEC3'),(A[:,6:],'VEC2'),(np.array(index,dtype='<u2'),'SCALAR')]:
        ind=ty=='SCALAR'
        access.append(dict(bufferView=add(a.tobytes(),34963 if ind else 34962),componentType=5123 if ind else 5126,count=len(a),type=ty))
        if len(access)==1:access[0].update(min=a.min(0).tolist(),max=a.max(0).tolist())
    jpg=add(Path('enamel.jpg').read_bytes())
    doc=dict(asset={'version':'2.0','generator':'Blender | Canyon station'},scene=0,scenes=[dict(nodes=[0])],
        nodes=[dict(name=obj.name,mesh=0)],meshes=[dict(name=obj.name,primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0)])],
        materials=[dict(name="Patina",pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),doubleSided=True)],
        textures=[dict(source=0)],images=[dict(name="Enamel",mimeType='image/jpeg',bufferView=jpg)],
        buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=access)
    doc['extensionsUsed']=['KHR_materials_unlit']
    doc['materials'][0]['extensions']={'KHR_materials_unlit':{}}
    j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    Path('out/'+obj.name+'.glb').write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(j)+len(data),len(j),0x4E4F534A)+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
# model library
exec(compile(Path('models.py').read_text(),'models.py','exec'))
if 'analyse' in args:exec(Path('inspect_mesh.py').read_text())
stats={};models={}
todo=[a for a in args if a in library] or list(library)
for name in todo:
    faces=[]
    library[name]()
    ob=compile_model(name,name=='desk-down')
    export(ob)
    models[name]=ob
    ob.hide_render=True
if len(todo)==12:
    json.dump(stats,open('tmp/count.json','w'))
    host('audit.py')
if 'noimg' not in args:
    # Re-open the shipping geometry, checking Blender-space positions and corner UVs.
    def corners(obj):
        data=obj.data
        return Counter((key(obj.matrix_world@data.vertices[l.vertex_index].co),
                        tuple(round(t,5) for t in data.uv_layers.active.data[l.index].uv))
                       for l in data.loops)
    for name in todo:
        original=models[name]
        before=corners(original)
        bpy.data.objects.remove(original,do_unlink=True)
        result=bpy.ops.import_scene.gltf(filepath=str(root/'out'/(name+'.glb')))
        imported=bpy.context.view_layer.objects.active
        assert result=={'FINISHED'} and imported.type=='MESH'
        assert corners(imported)==before,name
        assert len(imported.data.polygons)==stats[name][0]
        imported.data.materials.clear()
        imported.data.materials.append(mat)
        imported.hide_render=True
        models[name]=imported
        print('Reimport verified',name)
    exec(compile(Path('review.py').read_text(),'review.py','exec'))
