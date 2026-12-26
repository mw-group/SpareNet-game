import sys,os
import bpy,bmesh
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)))
os.chdir(sys.path[0])
for dirname in ('tmp','out'):os.makedirs(dirname,exist_ok=True)
from geometry import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
def create(m):
    mesh=bpy.data.meshes.new(m.name)
    mesh.from_pydata(m.V,[],m.F)
    uv=mesh.uv_layers.new(name='Ink')
    for face,u,n in zip(mesh.polygons,m.U,m.reg):
        x,y,w,h=charts[n]
        for l,(a,b) in zip(face.loop_indices,u):uv.data[l].uv=((x+w*a)/1024,1-(y+h*b)/1024)
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh);bm.free()
    mesh.update()
    ob=bpy.data.objects.new(m.name,mesh);bpy.context.collection.objects.link(ob)
    for n in bones:
        indices=[(i,w[n]) for i,w in enumerate(m.W) if n in w]
        if indices:
            group=ob.vertex_groups.new(name=n)
            for i,w in indices:group.add([i],float(w),'REPLACE')
    for f in mesh.polygons:f.use_smooth=(ob.name=='body')
    return ob
M=[body(),cabinet()]
obs=[create(m) for m in M]
def check(positions,verbose=False):
    from collections import Counter
    tags=[];pts=[];faces=[]
    for m,ob,p in zip(M,obs,positions):
        for f in ob.data.polygons:
            vs=np.array(f.vertices[:])
            tags.append(max((n for i in vs for n in m.W[i]),key=lambda n:sum(m.W[i].get(n,0) for i in vs)))
            faces.append(set(vs+len(pts)))
        pts.extend(p)
    tree=BVHTree.FromPolygons(pts,[list(f) for f in faces],all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not faces[i]&faces[j]]
    print(len(hits),'crossings',Counter(tuple(sorted([tags[i],tags[j]])) for i,j in hits))
    if verbose:
        for i,j in hits[:80]:print(tags[i],sorted(map(int,faces[i])),tags[j],sorted(map(int,faces[j])),np.round(np.mean([pts[k] for k in faces[i]],0),3))
check([m.V for m in M],'detail' in args)
from ink import material
mat=material()
for ob in obs:ob.data.materials.append(mat)
from view import preview
def shot(n,angle,el,x,y,scale,z=1.32,t=0,dist=None):
    f=pose(n,t)
    print(n,end=' ');check([deformed(m,f) for m in M],n in args)
    return f,angle,el,x,y,scale,v(0,0,z),dist
if 'look' in args:
    preview(obs,M,[shot('open',0,0,370,454,326),shot('gap',-21,5,965,454,326),shot('rest',180,0,1370,454,326)],1600,920,'look')
    preview(obs,M,[shot('open',-40,8,450,465,316),shot('strike',56,7,1400,460,306)],1680,950,'angle')
if 'test' in args:
    for n in ['wait','idle','walk','strike','prone','back','kneel']:
        for i in (range(0,lengths[n],dict(wait=35,idle=17,walk=2)[n]) if n in lengths else (0,)):
            f=pose(n,i);q=[deformed(m,f) for m in M]
            print(n,i,'min',round(float(min(p[:,2].min() for p in q)),4),end=' ')
            check(q,n in args and i==0)
    preview(obs,M,[shot('wait',-12,0,180,353,293,1.048),shot('idle',0,0,538,355,244),shot('walk',66,5,889,355,229,t=2),shot('walk',-25,4,1299,355,230,t=11)],1580,704,'motions')
    preview(obs,M,[shot('prone',66,21,464,266,174,.38),shot('back',61,20,719,316,172,.4),shot('kneel',15,3,1390,337,225,1.28)],1670,677,'tests')
if 'export' in args or not args:
    from bake import publish
    publish(obs)
if 'close' in args:
    preview(obs,M,[shot('open',-9,5,491,440,1050,1.99)],980,940,'close')
    preview(obs,M,[shot('wait',-6,0,394,485,1710,1.562)],790,1010,'detail')
if 'qa' in args:
    for ob in obs:
        bm=bmesh.new();bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
        tree=BVHTree.FromBMesh(bm)
        near=[];shells=[];visited=set()
        for a in bm.verts:
            if a not in visited:
                shell=[a];visited.add(a)
                for j in shell:
                    for e in j.link_edges:
                        k=e.other_vert(j)
                        if k not in visited:shell.append(k);visited.add(k)
                shells.append(len(shell))
            for co,n,i,d in tree.find_nearest_range(a.co,.006):
                f=bm.faces[i]
                if a in f.verts or n.dot(a.normal)<.65:continue
                if any(e.other_vert(a) in f.verts for e in a.link_edges):continue
                near.append((a.index,i,round(d,5),tuple(round(q,3) for q in a.co)))
        print(ob.name,'rest near',len(near),near[:10],'shells',shells,'non-manifold',sum(not e.is_manifold for e in bm.edges),'tiny edges',sum(e.calc_length()<.01199 for e in bm.edges))
        uv=bm.loops.layers.uv.active
        ps=[(*l[uv].uv,0) for f in bm.faces for l in f.loops]
        tr=BVHTree.FromPolygons(ps,[(3*i,3*i+1,3*i+2) for i in range(len(bm.faces))],all_triangles=True)
        hits=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
        print('uv overlap',len(hits),hits[:6])
        bm.free()
if 'sheet' in args or not args:
    from contact import photos
    photos(obs,M)
    import subprocess,shutil
    # Pillow is available in the workstation's stock Python.
    py='/opt/homebrew/bin/python3' if os.path.isfile('/opt/homebrew/bin/python3') else shutil.which('python3')
    subprocess.run([py,'sheet.py'],check=True)
if 'feet' in args:
    preview(obs,M,[shot('rest',90,0,328,301,828,.317),shot('walk',-53,6,1066,340,684,.3,t=8)],1550,642,'feet')
if 'full' in args:
    offset=0;faces=[]
    for m,o in zip(M,obs):
        faces.extend([tuple(offset+i for i in f.vertices) for f in o.data.polygons])
        offset+=len(m.V)
    for name,L in lengths.items():
        bad=[];minZ=[]
        for t in np.arange(0,L, .5 if name=='walk' else 1):
            f=pose(name,t)
            points=np.concatenate([deformed(m,f) for m in M])
            minZ.append(points[:,2].min())
            tree=BVHTree.FromPolygons(points,faces,all_triangles=True)
            hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(faces[i])&set(faces[j])]
            if hits:bad.append((float(t),len(hits),faces[hits[0][0]],faces[hits[0][1]]))
        print(name,'minZ',min(minZ),'bad frames',len(bad),bad[:8])
if 'sides' in args:
    preview(obs,M,[shot('wait',a,0,225+i*410,346,272,1.05) for i,a in enumerate([-90,-31,32,90])],1676,700,'sides')
if not args or 'export' in args:
    import shutil
    shutil.copyfile('notes.template.md','out/notes.md')
if 'import' in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-shutin.glb'))
    a=bpy.data.objects['sw-shutin']
    assert set(a.data.bones.keys())==set(bones)
    print('GLB reimport',len(a.data.bones),[(ac.name,ac.frame_range[:]) for ac in bpy.data.actions])
    print('meshes',[(o.name,len(o.data.polygons)) for o in bpy.context.scene.objects if o.type=='MESH' and o.name in ('body','case')])
