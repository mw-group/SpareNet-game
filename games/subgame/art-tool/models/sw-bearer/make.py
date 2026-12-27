"""Run node blender.mjs make.py to sculpt, bind, fit, paint, export and test.
Run python3 -B sheet.py and python3 -B audit.py for the reference proofs.
Additional modes allow separate work sessions on a shared Blender host.
"""
import os,sys
sys.dont_write_bytecode=True
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root);sys.path.insert(0,root)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
from cut import *
from motions import *
import bpy,bmesh
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
parts=make()
def source(name):
    exec(compile(Path(name).read_text(),name,'exec'),globals())
if args!=['verify'] and ('clay' not in args or 'check' in args):
    if args and os.path.exists('tmp/poses.npz'):
        names,frames,D=np.load('tmp/poses.npz').values()
    else:
        names,frames,D=clips()
        np.savez('tmp/poses.npz',names=names,frames=frames,D=D)
    for i,part in enumerate(parts):
        name='tmp/weights%d.npy'%i
        if 'repaint' in args and i!=2 and Path(name).exists():
            part.W=np.load(name)
            part.w=[{rig[j]:t for j,t in enumerate(w) if t>0} for w in part.W]
        else:
            if i in (0,2):relax(part,D)
            np.save(name,part.W)
if 'clay' not in args and args!=['verify'] or 'check' in args:
    # The lower pattern has not changed. Restore the fitted hip controls,
    # so changes to the sleeve cannot perturb the running and sitting fit.
    from hem import hem_fit
    source('ease.py')
    offsets(parts[1],parts[3])
    source('press.py')
    if 'repaint' not in args:source('cushion.py')
    hem_fit(parts)
    for m in parts:
        m.len=np.linalg.norm(m.p[m.edges[:,0]]-m.p[m.edges[:,1]],axis=1)
        m.w=[{rig[j]:v for j,v in enumerate(w) if v>0} for w in m.W]
    for m in parts:
        m.W=m.W.astype('f').astype(float)
        m.w=[{rig[j]:v for j,v in enumerate(w) if v>0} for w in m.W]
    for i,m in enumerate(parts):np.save('tmp/tailored%d.npy'%i,m.W)
    source('settle.py')
    for m in parts:
        m.p=(m.p*.001).astype('f').astype(float)*1000
        m.len=np.linalg.norm(m.p[m.edges[:,0]]-m.p[m.edges[:,1]],axis=1)
        m.W=m.W.astype('f').astype(float)
        m.w=[{rig[j]:v for j,v in enumerate(w) if v>0} for w in m.W]

GL=np.array([[1,0,0],[0,0,1],[0,-1,0]])
def build(m):
    mesh=bpy.data.meshes.new(m.name)
    mesh.from_pydata((m.p@GL*.001).tolist(),[],m.F)
    mesh.update()
    assert not mesh.validate(verbose=True)
    ob=bpy.data.objects.new(m.name,mesh)
    sc.collection.objects.link(ob)
    m.ob=ob
    for p in mesh.polygons:p.use_smooth=True
    layer=mesh.uv_layers.new(name='Washi')
    layer.data.foreach_set('uv',(m.pix.reshape(-1,2)/[768,-768]+[0,1]).astype('f').ravel())
    for bone in rig:
        v=ob.vertex_groups.new(name=bone)
        for i,w in enumerate(m.w):
            if bone in w:v.add([i],w[bone],'REPLACE')
    mesh.update()
    m.N=np.array([v.normal[:] for v in mesh.vertices])@GL.T
    # Check all non-neighbouring triangle pairs for self-intersection
    tr=BVHTree.FromPolygons(m.p.tolist(),m.F,all_triangles=True)
    hits=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(m.F[i]).intersection(m.F[j])]
    print(m.name,len(hits),'self overlaps',Counter((m.labels[m.F[i][0]],m.labels[m.F[j][0]]) for i,j in hits))
    if hits:print('examples',[(m.F[i],m.F[j]) for i,j in hits[:6]])
for part in parts:build(part)
if 'check' in args or not args:source('check.py')
if ('clay' not in args or 'ease' in args) and args not in (['verify'],['tailor']):
    source('paint.py')
    source('write.py')
if 'render' in args or 'clay' in args:
    from mathutils import Vector
    for m in parts:
        co=m.pose(stand())@GL*.001
        m.ob.data.vertices.foreach_set('co',co.astype('f').ravel())
        m.ob.data.update()
    data=bpy.data.cameras.new('Proof')
    cam=bpy.data.objects.new('Proof',data)
    sc.collection.objects.link(cam);sc.camera=cam
    data.type='ORTHO';data.ortho_scale=1.93
    sc.render.resolution_percentage=100
    sc.render.resolution_x=530;sc.render.resolution_y=940
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.render_aa='8'
    sh=sc.display.shading
    if 'clay' in args:
        sh.light='STUDIO';sh.show_cavity=True;sh.cavity_type='WORLD'
    else:sh.light='FLAT';sh.color_type='TEXTURE'
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('field');sc.world.color=(.35,.33,.3)
    sh.background_type='WORLD'
    for i,a in enumerate([0,90,180,-135]):
        v=Vector((sin(math.radians(a))*4,-cos(math.radians(a))*4,.31))
        cam.location=v+Vector((0,0,.91))
        cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.abspath('tmp/look%d.png'%i)
        bpy.ops.render.render(write_still=True)
if 'verify' in args or 'ease' in args or not args:
    saved=File('out/sw-bearer.glb')
    source('verify.py')
