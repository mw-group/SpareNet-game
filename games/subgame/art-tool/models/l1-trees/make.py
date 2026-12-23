import time,os
start=last=time.monotonic()
def clock(label):
 global last
 now=time.monotonic()
 print(f'{now-start:7.3f}s (+{now-last:6.3f}) {label}',flush=True)
 last=now
os.environ.update(OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',OMP_NUM_THREADS='1')
clock('start')
import bpy,bmesh,sys,math,subprocess
from pathlib import Path
import numpy as np
from mathutils import Matrix,Vector

root=Path(__file__).resolve().parent
os.chdir(root);sys.path.insert(0,str(root))
import sculpt,pack
args=sys.argv[sys.argv.index('--')+1:]
args=[a for a in args if a!='--']
os.makedirs('out',exist_ok=True);os.makedirs('tmp',exist_ok=True)
def run(p,*args):
 subprocess.run(['python3',p,*args],check=True)
clock('modules')
atlas=Path('tmp/set.jpg')
# Keep the accepted JPEG verbatim even after a clean build.
source=Path('revision/set.jpg')
if not source.exists():
 run('atlas.py')
elif not atlas.exists() or atlas.read_bytes()!=source.read_bytes():
 atlas.write_bytes(source.read_bytes())
clock('texture')
scene=bpy.context.scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for x in list(bpy.data.meshes):bpy.data.meshes.remove(x)
mat=bpy.data.materials.new('set')
mat.use_nodes=True
nt=mat.node_tree;nt.nodes.clear()
tx=nt.nodes.new('ShaderNodeTexImage')
tx.image=bpy.data.images.load(str(root/'tmp/set.jpg'))
emit=nt.nodes.new('ShaderNodeEmission')
out=nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(tx.outputs[0],emit.inputs[0]);nt.links.new(emit.outputs[0],out.inputs[0])
def mesh(s):
 me=bpy.data.meshes.new('hard')
 me.from_pydata(s.p,[],s.f)
 me.materials.append(mat)
 me.update()
 uv=me.uv_layers.new(name='UVMap')
 uv.data.foreach_set('uv',np.float32(s.uv).reshape(-1))
 for poly in me.polygons:poly.use_smooth=True
 return me
def inspect(me,s):
 b=bmesh.new();b.from_mesh(me)
 bad=[e.index for e in b.edges if not e.is_contiguous and (not e.is_boundary or max(v.co.z for v in e.verts)>.001)]
 a,c=s.bounds()
 print(s.name,len(s.f),'triangles',len(s.p),'points',a.round(3),c.round(3),'bad edges',len(bad),flush=True)
 assert not bad
 b.free()
def render(grid,side,name,tilt=7):
 scene.render.engine='CYCLES'
 scene.cycles.samples=2
 scene.cycles.max_bounces=0;scene.cycles.use_denoising=False;scene.cycles.device='CPU'
 scene.render.film_transparent=True
 scene.view_settings.view_transform='Standard'
 scene.render.image_settings.file_format='PNG'
 scene.render.image_settings.color_mode='RGBA'
 scene.render.resolution_percentage=100
 h,w=len(grid),len(grid[0])
 scene.render.resolution_x=w*side;scene.render.resolution_y=h*side
 cam=bpy.data.objects.new('proof',bpy.data.cameras.new('proof'));scene.collection.objects.link(cam)
 cam.data.type='ORTHO';cam.data.ortho_scale=max(w,h);cam.location=(0,0,9)
 scene.camera=cam
 copies={}
 for row in grid:
  for n,a in row:
   if n in copies or n=='':continue
   me=shapes[n].copy()
   b=bmesh.new();b.from_mesh(me)
   bmesh.ops.bisect_plane(b,geom=list(b.verts)+list(b.edges)+list(b.faces),plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True,dist=.0001)
   b.to_mesh(me);b.free()
   copies[n]=me
 items=[]
 for i,row in enumerate(grid):
  for j,(n,a) in enumerate(row):
   if not n:continue
   ob=bpy.data.objects.new(n,copies[n]);scene.collection.objects.link(ob);items.append(ob)
   # world camera sees XY, map tree Z to +Y
   r=Matrix.Rotation(math.radians(tilt-90),4,'X') @ Matrix.Rotation(math.radians(a),4,'Z')
   arr=np.array([r@v.co for v in ob.data.vertices])
   size=.933/max(np.ptp(arr,axis=0)[:2])
   center=(arr.min(axis=0)+arr.max(axis=0))*.5
   ob.matrix_world=Matrix.Translation(Vector([j+.5-w/2,h/2-i-.5,0])-Vector(center)*size)@Matrix.Scale(size,4)@r
 scene.render.filepath=str(root/('tmp/'+name+'.png'));bpy.ops.render.render(write_still=True)
 for ob in items+[cam]:bpy.data.objects.remove(ob,do_unlink=True)
 for me in copies.values():bpy.data.meshes.remove(me)
# A clean build generates all 13 meshes. Preserve accepted files on
# incremental runs unless a model is explicitly requested.
names=[a for a in args if not a.startswith('+')]
if not names:
 names=[n for n in pack.limits if '+check' in args or n in ('bush','pine-far') or not Path('out',n+'.glb').exists()]
shapes={}
clock('scene')
for n in names:
 s=sculpt.build(n)
 clock('sculpt '+n)
 shapes[n]=m=mesh(s)
 clock('Blender mesh and UV')
 inspect(m,s)
 clock('BMesh validation')
 if m.validate(verbose=True):raise RuntimeError('Mesh required corrections at '+n)
 if '+check' not in args:
  points=np.array([v.co[:] for v in m.vertices])
  faces=np.array([t.vertices[:] for t in m.polygons])
  tex=np.array([l.uv[:] for l in m.uv_layers.active.data]).reshape(-1,3,2)
  pack.write(n,points,faces,tex,[v.normal[:] for v in m.vertices])
 clock('finished '+n)
if '+book' in args or not args:
 run('book.py')
 clock('audit and sheet')
if '+render' in args:
 for i in range(0,len(names),4):
  render([[(n,a) for a in (0,90,180,-90,36)] for n in names[i:i+4]],340,'turn-'+names[i])

clock('done')
