"""Preserve the approved near GLB, rebuild the far insert, and render both from disk.
    The original near generator runs only if its output is absent.
    node blender.mjs make.py -- review
    node blender.mjs make.py
"""
import bpy, sys, math, struct, json, hashlib
import numpy as np
from pathlib import Path
from mathutils import Vector, Matrix, geometry
from math import radians, sin, cos, tan
from collections import Counter, defaultdict

base = Path(__file__).resolve().parent
refs, tmp, out = (base / p for p in ['refs','tmp','out'])
for directory in (out,tmp):directory.mkdir(exist_ok=True)
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
atlas=(refs/'walls.jpg').read_bytes()
sha=lambda b: hashlib.sha256(b).hexdigest()
print('walls.jpg',sha(atlas))
names=['sw-holes','sw-holes-far']

# All measurements in metres. UV layout is specified in pixels from the top left.
def unit(v): return v/np.linalg.norm(v)
def add(v):
    verts.append(np.array(v,dtype=float))
    return len(verts)-1

def face(f,uv,tag):
    # Vertex normals are the planes of the hewn stone.
    p,q,r=(verts[i] for i in f)
    e=unit(q-p)
    h=unit(np.cross(np.cross(e,r-p),e))
    d=np.stack((q-p,r-p))@np.stack((e,h)).T
    s=np.linalg.svd(np.linalg.solve(d,np.subtract(uv[1:],uv[0])),compute_uv=False)
    lengths=[np.linalg.norm(verts[i]-verts[j]) for i,j in zip(f, f[1:]+f[:1])]
    if s[0]/s[1]>1.50001 or min(lengths)<.039999:
        print('check',tag,f, np.round(s,1), 'stretch',round(s[0]/s[1],2), 'shortest',round(min(lengths),4))
    stats.append((s[0]/s[1],min(lengths),s[1],s[0]))
    tris.append(tuple(f))
    coords.append(np.array(uv))
    tags.append(tag)

def patch(faces,edge,origin,scale,tag,angle=0,sign=1):
    # Unroll each little connected strip around its common edges. Metric in
    # a triangle is exact, even when one of the two cuts is much steeper.
    c,s=cos(radians(angle)),sin(radians(angle))
    a,b=edge
    u={a:np.array(origin), b:np.array(origin)+scale*np.linalg.norm(verts[b]-verts[a])*np.array([c,s])}
    for f in faces:
        if any(i not in u for i in f):
            m=next(i for i in range(3) if f[i] not in u)
            a,b,k=f[m-2],f[m-1],f[m]
            e=unit(verts[b]-verts[a])
            v=verts[k]-verts[a]
            x=v@e
            h=np.linalg.norm(v-e*x)
            d=unit(u[b]-u[a])
            u[k]=u[a]+scale*(d*x+sign*h*np.array([-d[1],d[0]]))
        face(f,[u[i] for i in f],tag)

# Counterclockwise in the front view. Millimetres from the hold centre.
# Two lip corners and five points on the fractured arch.
cuts=[
 [(-112,-111),(83,-103),(137,-37),(117,53),(64,88),(-44,97),(-129,24)],
 [(-94,-103),(106,-114),(145,-34),(94,53),(-23,101),(-109,57),(-137,-17)],
 [(-105,-112),(84,-116),(128,-35),(121,25),(36,92),(-85,62),(-135,-8)],
 [(-102,-106),(87,-103),(141,-38),(100,12),(17,102),(-87,76),(-137,14)]
]
# seat L, R, rise, then the two back corners and crown
holds=[
 (-83,73,-62, -81,59, 18,54),
 (-72,89,-62, -54,77,-23,64),
 (-87,73,-65, -71,70,  7,43),
 (-78,83,-64,-57,81, 25,60)]
left=[(-.407,-.074,0),(-.427,-.056,.362),(-.375,-.065,1.157),(-.407,-.074,1.8)]
right=[(.402,-.065,0),(.423,-.072,.679),(.377,-.072,1.357),(.402,-.065,1.8)]

def surface(x,z):
    return -.094 + .026*abs(x)/.42 + np.interp(z,[0,.53,.97,1.54,1.8],[0,.014,-.012,.006,0]) -.006*x

def carving(k):
    x=(-.17,.17)[k%2]
    z=.225+.45*k
    y=surface(x,z)
    ring=[]
    for i,(a,b) in enumerate(cuts[k]):
        u,w=x+a*.001,z+b*.001
        depth=surface(u,w)+[[-.004,.003,.006,-.002,.003],[.002,-.005,.004,.001,-.006],[.006,.003,-.005,-.002,.002],[-.004,.005,-.004,.002,.005]][k][i-2] if i>=2 else -.117+.004*((i+2*k)%3)
        ring.append(add((u,depth,w)))
    A,B,C,D,E,F,G=ring
    l,r,h,bl,br,top,t=holds[k]
    L=add((x+l*.001,y+.005,z+h*.001))
    R=add((x+r*.001,y+.005,z+h*.001))
    # One plane across the whole tread, a slight drainage slope into the cut.
    depth=y+.149
    I=add((x+bl*.001,depth,z+h*.001-.016))
    J=add((x+br*.001,depth,z+h*.001-.016))
    T=add((x+top*.001,depth+.004,z+t*.001))
    # lip, inner floor, back and flanks
    patch([(A,B,R),(A,R,L),(A,L,G),(B,C,R)],(A,B),([32,160,209,298][k],[938,936,938,937][k]),132,'lip',[-3,-1,-3,-1][k],-1)
    patch([(L,R,J),(L,J,I)],(L,R),([38,133,224,323][k],987),128,'floor')
    patch([(I,J,T)],(I,J),(1001,427+24*k),98,'back',0,-1)
    patch([(C,D,R),(R,D,J),(D,T,J)],(C,D),(75+95*k,1001),72,'right',-6)
    patch([(G,L,I),(G,I,F),(F,I,T)],(L,G),(106+95*k,1002),67,'left',0,-1)
    patch([(D,E,T),(E,F,T)],(D,E),(913+28*k,789),70,'roof',0,1)
    return ring

def skin(rim,holes,runs=()):
    # Constrained planar triangulation, then keep only the exterior of the cuts.
    ids=rim+sum(holes,[])
    pc=[Vector((verts[i][0],verts[i][2])) for i in ids]
    edges=[(ids.index(a),ids.index(b)) for loop in [rim]+holes for a,b in zip(loop,loop[1:]+loop[:1])]
    for a,m,b,d,_,_ in runs:
        edges.extend((ids.index(i),ids.index(j)) for i,j in [(a,m),(m,b),(a,d),(b,d),(m,d)])
    p,_,fs,*_=geometry.delaunay_2d_cdt(pc,edges,[list(range(len(rim)))],1,1e-7)
    lookup=[ids[min(range(len(pc)),key=lambda k:(v-pc[k]).length)] for v in p]
    faces=[[lookup[i] for i in t] for t in fs]
    for a,m,b,d,_,_ in runs:
        for tri in ({a,m,d},{m,b,d}):
            faces.remove(next(f for f in faces if set(f)==tri))
        faces.append([a,b,d])
    for f in faces:
        if any(set(f)<=set(loop) for loop in holes):continue
        a,b,c=[verts[i] for i in f]
        if np.cross(b-a,c-a)[1]>0:f.reverse()
        face(f,[(311+235*verts[i][0],885-240*verts[i][2]) for i in f],'cliff')

def sides(row,isleft,far):
    d=-1 if isleft else 1
    rear=[add((d*.359,.45,z)) for z in [0,1.8]]
    quads=[]
    if far:
        quads=[(row[0],rear[0],row[1]),(row[1],rear[0],rear[1])]
    else:
        a,b,c,e=row
        u,v=rear
        quads=[(a,u,b),(b,u,c),(c,u,v),(c,v,e)]
        if isleft: quads=[(a,u,b),(b,u,v),(b,v,c),(c,v,e)]
    for q in quads:
        f=list(q if not isleft else q[::-1])
        face(f,[((23 if isleft else 183)+166*verts[i][1]*(-d),885-240*verts[i][2]) for i in f],'return')

# The far face uses the same planar projection and wash, texel for texel.
# A pale cut across the foot of each island is part of the original stone
# painting. It needs neither a second surface nor a transparency pass.
def flat_holds(l,r):
    loops=[]
    # Local millimetres. Two shoulder points are specified by tangency below.
    points=[
        [(-111, -104),(94, -99),(130, 39),(44, 100),(-145, 60)],
        [(-100, -101),(102, -109),(144, 6),(-41, 103),(-135, 48)],
        [(-110, -109),(95, -111),(130, 18),(33, 94),(-139, 24)],
        [(-106, -102),(88, -101),(156, -11),(15, 104),(-132, 63)]]
    for k,poly in enumerate(points):
        loops.append([add(((-.17,.17)[k%2]+x*.001,far_y,.225+.45*k+z*.001)) for x,z in poly])
    h1,h2,h3,h4=loops
    # The two straight runs are in uninterrupted rock, away from the cuts.
    # A shared point on one side is interior to a straight edge on the other.
    # Quantise in the exported float grid so that the meeting is exact.
    runs=[(l[0],h1[4],h3[1],h3[0],9,32),(r[-1],h4[2],h2[4],h2[3],7,32)]
    for a,m,b,d,n,k in runs:
        for ax in (0,2):
            start=float(np.float32(verts[a][ax]))
            step=round((verts[b][ax]-start)*2**23/k)/2**23
            verts[b][ax]=start+step*k
            verts[m][ax]=start+step*n
    # In the lower band of the atlas, follow the edge of the wash from
    # the worn lip into the shadow. Carry it through the adjoining corner.
    ledges=[
        [(53.16, 932.25),(32.71, 936.48),(28.5, 949.4)],
        [(149.81, 928.9),(130.95, 927.9),(128.16, 937.77)],
        [(234.8, 931.21),(216.03, 934.4),(236.95, 940.85)],
        [(292.62, 937.07),(311.11, 930.07),(319.36, 940.04)]]
    cheeks=[
        [(57.47, 995.28),(81.26, 1016.56),(45.7, 1014.97)],
        [(153.49, 996.39),(172.9, 1007.14),(150.51, 1012.19)],
        [(234.15, 991.22),(232.41, 1010.92),(263.28, 1015.67)],
        [(354.41, 997.79),(336.87, 1010.49),(361.93, 1013.34)]]
    for k,(A,B,C,D,E) in enumerate(loops):
        face((A,B,E if k==2 else C),ledges[k],'lip')
        face((B if k==2 else A,C,E),cheeks[k],'cheek')
        patch([(C,D,E)],(E,C),(99+95*k,1004),86,'arch')
    return loops,runs

far_y=-.095
def build(far):
    global verts,tris,coords,stats,tags
    verts,tris,coords,stats,tags=[],[],[],[],[]
    l=[add(v) for v in ([(-.409,far_y,h) for h in (0,1.8)] if far else left)]
    r=[add(v) for v in ([(.407,far_y,h) for h in (0,1.8)] if far else right)]
    if far:
        holes,runs=flat_holds(l,r)
        skin(l[::-1]+r,holes,runs)
    else:
        holes=[carving(i) for i in range(4)]
        skin(l[::-1]+r,holes)
    sides(l,True,far)
    sides(r,False,far)
    print(names[far],len(tris),'faces',Counter(tags),'stretch/min edge/scale',np.round(np.array(stats).max(0),4),np.round(np.array(stats).min(0),4))
    me=bpy.data.meshes.new('hard')
    me.from_pydata(verts,[],tris)
    assert not me.validate()
    me.update()
    layer=me.uv_layers.new(name='UVMap')
    for j,uv in enumerate(np.concatenate(coords)/1024):
        layer.data[j].uv=(uv[0],1-uv[1])
    ob=bpy.data.objects.new('hard',me)
    scene.collection.objects.link(ob)
    export(me,out/(names[far]+'.glb'))
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.meshes.remove(me)

def export(mesh,path):
    # Explicit GLB packing preserves the original JPEG bitstream. Share
    # corners only across coplanar, texture-continuous triangles.
    attributes={}; inds=[]
    y_up=lambda v:(v[0],v[2],-v[1])
    for poly in mesh.polygons:
        for i in poly.loop_indices:
            pos=mesh.vertices[mesh.loops[i].vertex_index].co
            u,v=mesh.uv_layers.active.data[i].uv
            k=y_up(pos)+y_up(poly.normal)+(u,1-v)
            inds.append(attributes.setdefault(k,len(attributes)))
    binary=bytearray()
    views=[]; acc=[]
    def chunk(data,target=0):
        idx=len(views)
        views.append(dict(buffer=0,byteOffset=len(binary),byteLength=len(data)))
        if target: views[-1]['target']=target
        binary.extend(data)
        binary.extend(b'\0'*(-len(binary)%4))
        return idx
    arr=np.array(list(attributes),dtype='<f4')
    for a,t in zip([arr[:,:3],arr[:,3:6],arr[:,6:],np.array(inds,dtype='<u2')],['VEC3','VEC3','VEC2','SCALAR']):
        ix=t=='SCALAR'
        acc.append(dict(bufferView=chunk(a.tobytes(),34963 if ix else 34962),
                componentType=5123 if ix else 5126,count=len(a),type=t))
    acc[0].update(min=arr[:,:3].min(0).tolist(),max=arr[:,:3].max(0).tolist())
    tex=chunk(atlas)
    j=dict(asset=dict(version='2.0',generator='Blender '+bpy.app.version_string+' / Hewn stone'),
        scenes=[dict(nodes=[0])],scene=0,nodes=[dict(name='hard',mesh=0)],
        meshes=[dict(name='hard',primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,mode=4,material=0)])],
        extensionsUsed=['KHR_materials_unlit'],materials=[dict(name='set',extensions=dict(KHR_materials_unlit={}),
            pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0))],
        samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
        images=[dict(name='ink',mimeType='image/jpeg',bufferView=tex)],textures=[dict(source=0,sampler=0)],
        accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(binary))])
    js=json.dumps(j,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    path.write_bytes(struct.pack('<4s4I',b'glTF',2,len(js)+len(binary)+28,len(js),0x4e4f534a)+js+struct.pack('<I4s',len(binary),b'BIN\0')+binary)

def audit(name):
    # Inspect the serialized data, joining split normals by exact position.
    glb=(out/(name+'.glb')).read_bytes()
    n=struct.unpack_from('<I',glb,12)[0]
    doc=json.loads(glb[20:20+n])
    def view(index):
        desc=doc['bufferViews'][index]
        offset=28+n+desc['byteOffset']
        return glb[offset:offset+desc['byteLength']]
    image=view(doc['images'][0]['bufferView'])
    assert image==atlas and len(doc['images'])==1
    assert len(doc['meshes'])==len(doc['materials'])==len(doc['nodes'])==1
    assert doc['meshes'][0]['name']=='hard' and doc['materials'][0]['name']=='set'
    primitive=doc['meshes'][0]['primitives'][0]
    def attribute(k):
        a=doc['accessors'][k]
        return np.frombuffer(view(a['bufferView']),dtype='<f4' if a['componentType']==5126 else '<u2').reshape(a['count'],-1)
    triangles=attribute(primitive['indices']).reshape(-1,3)
    p,norm,uv=[attribute(primitive['attributes'][k])[triangles].astype(float) for k in ('POSITION','NORMAL','TEXCOORD_0')]
    uv*=1024
    assert len(triangles)<=(110 if name==names[0] else 44)
    sides=p[:,1:]-p[:,:1]
    direction=np.cross(sides[:,0],sides[:,1])
    direction/=np.linalg.norm(direction,axis=1,keepdims=True)
    assert np.max(abs(norm-direction[:,None,:]))<1e-5
    assert np.min(np.linalg.norm(p-np.roll(p,1,axis=1),axis=2))>=.04
    mapping=np.linalg.solve(uv[:,1:]-uv[:,:1],sides)
    s=np.linalg.svd(mapping,compute_uv=False)
    stretch=np.max(s[:,0]/s[:,1])
    assert stretch<=1.5
    def groups(arr):
        edges=defaultdict(list)
        groups=[{i} for i in range(len(arr))]
        for t,points in enumerate(arr):
            for j in range(3):
                a,b=tuple(points[j-1]),tuple(points[j])
                e=tuple(sorted((a,b)))
                edges[e].append((t,a<b))
                u=edges[e][0][0]
                merged=groups[u]|groups[t]
                for k in merged:groups[k]=merged
        return set(map(frozenset,groups)),edges
    shells,edges=groups(p)
    # Both detail levels must use precisely the same affine map for the cliff.
    rock=(uv[:,:,0].min(1)>205)&(uv[:,:,0].max(1)<430)&(uv[:,:,1].max(1)<900)
    assert rock.sum()==(42 if name==names[0] else 28)
    assert np.max(abs(uv[rock]-(p[rock,:,:2]*[235,-240]+[311,885])))<.0001
    if name==names[1]:
        # Confirm shared edges around all twenty sides, with no overlays.
        assert np.all(direction[:40,2]>.99999) and np.ptp(p[:40,:,2])==0
        assert abs(np.sum(np.cross(sides[:40,0],sides[:40,1])[:,2])*.5-.816*1.8)<1e-6
        for start in range(0,12,3):
            group,cut=groups(p[start:start+3])
            rim=[e for e,t in cut.items() if len(t)==1]
            assert len(group)==1 and len(rim)==5
            for e in rim:
                assert len(edges[e])==2 and sum(rock[i] for i,_ in edges[e])==1
        print('Four coplanar pentagons, 20 shared rim edges, matching cliff UVs')
    boundary=[]
    for e,adj in edges.items():
        if len(adj)==1:boundary.append(e)
        else:assert len(adj)==2 and adj[0][1]!=adj[1][1]
    # A triangle can meet two shorter edges along a straight segment.
    # Check exact collinearity and opposite winding, and discard only
    # such matched internal joins when tracing the open perimeter.
    internal=[]
    if name==names[1]:
        for a,b in boundary:
            for c in {v for edge in boundary for v in edge}:
                if a<c<b and (a,c) in boundary and (c,b) in boundary:
                    assert not np.any(np.cross(np.subtract(b,a),np.subtract(c,a)))
                    assert edges[a,c][0][1]==edges[c,b][0][1]!=edges[a,b][0][1]
                    internal.extend([(a,c),(c,b),(a,b)])
        assert len(internal)==len(set(internal))==6
        boundary=[e for e in boundary if e not in internal]
    assert len(shells)==1 and len(boundary)==8
    def profile(h):
        return {tuple((x,z) for x,y,z in e) for e in boundary if all(abs(v[1]-h)<1e-6 for v in e)}
    assert len(profile(0))==3 and profile(0)==profile(1.8)
    islands,_=groups(uv)
    # Closest approach of different chart boundaries in the original JPEG.
    gap=np.inf
    for chart in islands:
        a=uv[list(chart)].reshape(-1,1,2)
        other=np.delete(uv,list(chart),axis=0)
        x=other.reshape(-1,2)
        d=(np.roll(other,1,axis=1)-other).reshape(-1,2)
        scale=np.clip(((a-x)*d).sum(2)/(d*d).sum(1),0,1)
        gap=min(gap,np.min(np.linalg.norm(a-(x+scale[:,:,None]*d),axis=2)))
    assert gap>=8
    print(name,'verified',len(triangles),'triangles',len(shells),'shell',len(islands),'charts, gap',gap,'stretch',stretch)
    return f'| {name}.glb | {len(triangles)} | {len(shells)} | {gap:.2f} px | {stretch:.3f}× |',sha(image)

def notes():
    results=[audit(name) for name in names]
    table='\n'.join(row for row,digest in results)
    proof='\n'.join([f'{sha(atlas)}  refs/walls.jpg']+[f'{digest}  {name}.glb JPEG' for name,(_,digest) in zip(names,results)])
    (out/'notes.md').write_text(f"""# Cliff footholds

| File | Triangles | Connected shells | Minimum UV gap | Max UV stretch |
|---|---:|---:|---:|---:|
{table}

Each mesh has one shell, zero loose pieces and matching open ends at 1.80 m. Both fronts sample the same rock wash at 235 × 240 pixels per metre. Each far hold shares five edges with the front. Its pale lip comes from the original JPEG.

The far silhouette has straighter sides and more angular arches. To fit 44 triangles with full-depth side returns, two flat rock edges meet shorter edges at T-junctions. The exported positions are exactly collinear. The two 25 m views use the same camera, cliff and 1.80 m figure.

The accepted near file is unchanged. Its SHA-256 is `{accepted}`.

## Original 1024 × 1024 JPEG

SHA-256 of the original and each extracted image buffer, excluding GLB padding

```
{proof}
```
""")

accepted='7a8bd1de2634f1e5b770fd820a48ddbd7ec30abad46c0ae84c3ac9ed07a57a20'
near_path=out/'sw-holes.glb'
if not near_path.exists():build(0)
assert sha(near_path.read_bytes())==accepted
build(1)
notes()
def read_glb(path):
    bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=False)
    ob=bpy.context.object
    print('loaded',path.name,len(ob.data.polygons),'faces',list(ob.dimensions))
    m=ob.data.materials[0]
    nodes=m.node_tree.nodes
    im=next(n.image for n in nodes if n.type=='TEX_IMAGE')
    nodes.clear()
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=im
    emit=nodes.new('ShaderNodeEmission')
    link=m.node_tree.links.new
    link(tex.outputs[0],emit.inputs[0])
    link(emit.outputs[0],nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return ob

def lin(v):
    v=np.asarray(v)/255
    return tuple(np.where(v<.04045,v/12.92,((v+.055)/1.055)**2.4))+(1,)
def setup():
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=1 if "review" in argv else 4
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.cycles.filter_width=1
    scene.view_settings.view_transform='Standard'
    scene.display_settings.display_device='sRGB'
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.world=bpy.data.worlds.new('Paper')
    if scene.world.node_tree is None: scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=lin([233,227,216])
    cam=bpy.data.objects.new('Viewer',bpy.data.cameras.new('Viewer'))
    scene.collection.objects.link(cam)
    scene.camera=cam
    return cam

def render(dest,visible,size,eye,aim,span=0,fov=40):
    for ob in scene.objects:
        if ob.type!='CAMERA':ob.hide_render=ob not in visible
    cam.location=eye
    cam.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.sensor_fit='VERTICAL'
    if span:
        cam.data.type='ORTHO'
        cam.data.ortho_scale=span
    else:
        cam.data.type='PERSP'
        cam.data.lens=cam.data.sensor_height/(2*tan(radians(fov)*.5))
    scene.render.resolution_x,scene.render.resolution_y=size
    scene.render.filepath=str((out if dest=='sheet' else tmp)/(dest+'.png'))
    bpy.ops.render.render(write_still=True)
def copy(ob,x,y,z):
    c=ob.copy()
    scene.collection.objects.link(c)
    c.location=(x,y,z)
    return c
def studies():
    group=[]
    for i,(o,angle,tilt) in enumerate([(near,0,0),(near,37,0),(near,-72,0),(near,180,0),(far,0,0),(far,-48,0)]):
        c=copy(o,0,0,0)
        c.matrix_world=Matrix.Translation((1.16*(i-2.5),0,0)) @ Matrix.Rotation(radians(tilt),4,'X') @ Matrix.Rotation(radians(angle),4,'Z') @ Matrix.Translation((0,-.16,-.9))
        group.append(c)
    render('inspect',group,(2040,630),(0,-5,0),(0,0,0),2.15)
    render('preview25',cliffs+stack,(630,880),(0,-25,1.55),(0,0,5.4),0,44)
    render('closefar',[far],(510,1080),(0,-5,.9),(0,0,.9),1.84)
    render('across',[near],(720,920),(-.52,-1.19,1.46),(0,-.075,.915),0,54)
    render('under',[near],(620,920),(.325,-1.05,.13),(0,-.08,.97),0,68)
    render('faraway',cliffs+[copy(far,0,0,1.8*j) for j in range(6)],(630,880),(0,-25,1.55),(0,0,5.4),0,44)
    render('path',cliffs+stack,(750,1080),(.57,-15,1.55),(0,0,5.4),0,44)
if 'test' not in argv:
    near,far=[read_glb(out/(n+'.glb')) for n in names]
    cliff=read_glb(refs/'sw-cliff.glb')
    cam=setup()
    cliffs=[copy(cliff,i*4+2,.19,j*4) for j in range(-2,9) for i in range(-5,5)]
    stack=[copy(near,0,0,1.8*j) for j in range(6)]
    if "review" in argv:
        studies()


# Presentation objects exist only in the scene that reads the finished files.
def paper_material(name,rgb=None,texture=None):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    tree=m.node_tree
    tree.nodes.clear()
    emit=tree.nodes.new('ShaderNodeEmission')
    if texture:
        node=tree.nodes.new('ShaderNodeTexImage')
        node.image=bpy.data.images.load(str(tmp/(texture+'.png')))
        node.extension='EXTEND'
        tree.links.new(node.outputs[0],emit.inputs[0])
    else: emit.inputs[0].default_value=lin(rgb)
    tree.links.new(emit.outputs[0],tree.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return m

def prop(name,points,faces,mat,uv=None):
    me=bpy.data.meshes.new(name)
    me.from_pydata(points,[],faces)
    me.materials.append(mat)
    if uv:
        layer=me.uv_layers.new(name='Print')
        for i,l in enumerate(me.loops):layer.data[i].uv=uv[l.vertex_index]
    ob=bpy.data.objects.new(name,me)
    scene.collection.objects.link(ob)
    return ob

def witness():
    # A small, plain back-view scale figure with weight on his left foot.
    ink=paper_material('Silhouette',(44,41,40))
    v=[]; f=[]
    def body(*rows):
        n=16
        first=len(v)
        for x,y,z,w,d in rows:
            for i in range(n):
                a=math.tau*i/n
                v.append((x+cos(a)*w,y+sin(a)*d,z))
            if len(v)-first>n:
                a=len(v)-2*n
                for i in range(n):
                    j=(i+1)%n
                    f.append((a+i,a+j,a+j+n,a+i+n))
        f.extend([tuple(range(first+n-1,first-1,-1)),tuple(range(len(v)-n,len(v)))])
    for k in [-1,1]:
        foot=k*.153+.016
        y=k*.054
        body((foot,y+.048,0,.068,.138),(foot,y+.052,.036,.072,.142),(foot,y+.044,.075,.066,.114),(foot,y,.126,.057,.073),
             (foot,y,.164,.064,.07),(foot,y,.18,.055,.065),(foot*.91,y,.315,.077,.09),(foot*.89,y,.379,.074,.091),
             (foot*.90,y,.437,.081,.091),(foot*.86,y,.461,.07,.07),(foot*.89,y+.02,.526,.069,.078),
             (foot*.95,y,.563,.079,.085),(k*.124,y,.71,.093,.102),(k*.083,0,.937,.118,.123))
        body((k*.24-.015,0,1.415,.067,.092),(k*.25-.015,-.005,1.362,.081,.105),
             (k*.286-.02,.016,1.193,.055,.073),(k*.289-.018,.014,1.157,.066,.075),
             (k*.313-.014,.037,1.068,.065,.064),(k*.328-.019,.092,.972,.041,.052),
             (k*.331-.019,.095,.941,.049,.054),(k*.341-.02,.105,.867,.043,.047),
             (k*.335-.02,.119,.821,.024,.033))
    body((-.017,-.01,.644,.273,.197),(.005,-.023,.781,.237,.187),(-.002,0,1.014,.165,.134),
         (0,0,1.059,.179,.148),(-.021,0,1.105,.168,.137),(-.029,0,1.335,.23,.16),
         (-.025,0,1.427,.24,.152),(-.022,.01,1.49,.14,.133),(-.02,.01,1.528,.082,.10))
    body((-.03,-.029,1.406,.173,.135),(-.03,-.048,1.5,.158,.168),(-.013,-.035,1.547,.136,.143),
         (-.008,.012,1.563,.108,.11),(-.004,.024,1.61,.082,.088),(.004,.02,1.635,.105,.12),
         (.003,.03,1.703,.105,.124),(.0,.02,1.765,.085,.098),(.012,.025,1.8,.048,.048))
    man=prop('1.80 m',v,f,ink)
    man.location=(-.982,-.45,.001)
    man.rotation_euler.z=-.32
    ground=prop('Stone underfoot',[(-20,-32,0),(20,-32,0),(20,.84,0),(-20,.84,0)],[(0,1,2,3)],
                cliff.data.materials[0],[(u/1024,1-v/1024) for u,v in [(450,880),(880,880),(880,455),(450,455)]])
    # A quiet contact mark locates the boots on the ground in the unlit view.
    angles=[i*math.tau/24 for i in range(24)]
    contact=prop('Footprint',[(-.988+.331*cos(t),-.433+.175*sin(t),.0005) for t in angles],
                 [tuple(range(len(angles)))],paper_material('Contact',(113,108,102)))
    return [man,ground,contact]

def publication():
    group=witness()
    high=cliffs+group+stack
    low=cliffs+group+[copy(far,0,0,1.8*j) for j in range(6)]
    # Vertical field of view. Both end courses are in frame at standing eye height.
    size=(726,1800)
    render('three',high,size,(-.39,-2.975,1.38),(-.315,0,2.44),0,111)
    render('fifteen',high,size,(-2.08,-14.855,1.55),(-.27,0,5.04),0,43)
    for label,objects in [('near25',high),('far25',low)]:
        render(label,objects,size,(.88,-24.985,1.55),(-.26,0,5.19),0,30)
    portraits=[
        (near,'front',(0,-6,.9),(0,0,.9),2.07),
        (near,'flank',(5.8,-1.76,1.08),(0,.153,.9),2.07),
        (near,'below',(-2,-4.15,-2.24),(0,.135,.9),2.15),
        (far,'flat',(0,-6,.9),(0,0,.9),2.07),
        (far,'turned',(4,-4.2,1.36),(0,.15,.9),2.194)]
    for ob,name,eye,aim,span in portraits:
        render(name,[ob],(600,1240),eye,aim,span)
    render('grip',high,(1512,620),(-.24,-.61,1.36),(-.156,-.07,1.093),0,30)
    render('step',high,(1512,620),(.034,-.596,.577),(.164,-.076,.674),0,31)
    width,height=1600,2193
    scene.cycles.samples=16
    items=[]
    ink=paper_material('Type',(49,45,41))
    dim=paper_material('Caps',(98,88,78))
    rule=paper_material('Dividers',(173,162,146))
    def rect(x,y,w,h,m):
        items.append(prop('Panel',[(x,0,-y-h),(x+w,0,-y-h),(x+w,0,-y),(x,0,-y)],[(0,1,2,3)],m,[(0,0),(1,0),(1,1),(0,1)]))
    def panel(x,y,w,h,name):
        rect(x,y,w,h,paper_material(name,texture=name))
    def caption(x,y,s,size,mat=ink,align='LEFT',spacing=1):
        data=bpy.data.curves.new('Letter','FONT')
        data.body=s
        data.align_x=align
        data.align_y='CENTER'
        data.size=size
        data.space_character=spacing
        data.resolution_u=12
        obj=bpy.data.objects.new('Caption',data)
        scene.collection.objects.link(obj)
        data.materials.append(mat)
        obj.rotation_euler.x=radians(90)
        obj.location=(x,-1,-y)
        items.append(obj)
    for x,end,title,details in [(44,939,'sw-holes','110 TRIANGLES'),(966,1556,'sw-holes-far','44 TRIANGLES')]:
        caption(x,62,title,50)
        caption(end,67,details,19,dim,'RIGHT',1.2)
        rect(x,107,end-x,1,rule)
    for j,(_,name,*_) in enumerate(portraits):
        x=36+307*j
        panel(x,110,300,620,name)
        caption(x+150,747,['FRONT','RIGHT SIDE','FROM BELOW','FRONT','THREE-QUARTER'][j],18,dim,'CENTER',1.17)
    for x,name,legend in [(44,'grip','Inside the cut'),(810,'step','Worn edge')]:
        panel(x,794,746,306,name)
        caption(x,1127,legend,25)
        caption(x+746,1128,'0.5 M',17,dim,'RIGHT',1.14)
    for x,name,m,label in [(44,'three',3,'sw-holes'),(427,'fifteen',15,'sw-holes'),
                           (810,'near25',25,'sw-holes'),(1193,'far25',25,'sw-holes-far')]:
        panel(x,1246,363,900,name)
        caption(x,1216,str(m)+' m',29)
        caption(x+363,1216,label+'   /   6 modules',21,dim,'RIGHT',1.06)
    caption(44,2174,'sw-cliff   /   4 m modules',18,dim)
    caption(1556,2174,'Figure   1.80 m',18,dim,'RIGHT')
    render('sheet',items,(width,height),(width/2,-100,-height/2),(width/2,0,-height/2),height)

if 'review' in argv:
    render('fit',cliffs+stack+witness(),(490,900),(-.39,-2.975,1.38),(-.315,0,2.44),0,111)
if 'test' not in argv and 'review' not in argv:
    cam.data.clip_end=2000
    publication()
