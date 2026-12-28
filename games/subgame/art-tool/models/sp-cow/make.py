"""Rebuild in this directory using node blender.mjs make.py
Optional flags after --: all (pose grid sources), check (all frame intersections),
depth (estimate contact depths), verify (reimport and camera check), sheet.
"""
import bpy,sys,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,os.getcwd())
Path("tmp").mkdir(exist_ok=True)
Path("out").mkdir(exist_ok=True)
from rig import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if "reopen" in args:
    from verify import verify
    verify()
    sys.exit(0)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/sp-moves.glb"),bone_heuristic='BLENDER')
for ob in list(scene.objects):
    if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
    elif ob.type=='ARMATURE':arm=ob
print('RIG',arm.name,len(arm.data.bones),[(a.name,list(a.frame_range)) for a in bpy.data.actions],args)

from sculpt import sculpt,teamtags,edge
from mathutils.bvhtree import BVHTree
P,F,tags,groups,seams,A,weights=sculpt()
from collections import Counter, defaultdict
from fit import optimize
def crosscheck(points,verbose=False):
    b=BVHTree.FromPolygons(points.tolist(),F.tolist(),all_triangles=True)
    pairs=[(a,b) for a,b in b.overlap(b) if a<b and not set(F[a])&set(F[b])]
    if verbose:
        print('CROSSINGS',len(pairs),Counter(tuple(sorted([tags[a].item(),tags[b].item()])) for a,b in pairs))
        for a,b in pairs[:18]: print(tags[a],tags[b],F[a],F[b],P[F[[a,b]]].mean(1).round(1))
    return pairs
if "diagnose" in args or "fitcheck" in args:
    import contacts
    file,bb=read("out/sp-cow.glb")
    for j,sel in enumerate([~np.isin(tags,teamtags),np.isin(tags,teamtags)]):
        ref=acc(j*7+5,file,bb).reshape(-1)
        pi=F[sel].reshape(-1)
        P[pi]=(acc(j*7,file,bb)[ref]@C[:3,:3].T)*1000
        for i,ji,wi in zip(pi,acc(j*7+3,file,bb)[ref],acc(j*7+4,file,bb)[ref]):
            weights[i]={names[k]:float(v) for k,v in zip(ji,wi) if v}
    if "fitcheck" in args:
        from finalfit import polish
        polish(P,F,tags,weights,crosscheck)
    contacts.contacts(P,F,tags,weights,crosscheck,True)
    sys.exit(0)
if "raw" not in args:optimize(P,F,tags,weights)
if "raw" not in args and "nofit" not in args:
    from clearance import refine
    refine(P,F,tags,weights,crosscheck)
if "raw" not in args and "nofit" not in args:
    from finalfit import polish
    polish(P,F,tags,weights,crosscheck)
crosscheck(P,True)
def mkmesh(n,sel,p=P):
    mesh=bpy.data.meshes.new(n);ob=bpy.data.objects.new(n,mesh);bpy.context.collection.objects.link(ob)
    used,faces=np.unique(F[sel],return_inverse=True)
    mesh.from_pydata((p[used]/1000).tolist(),[],faces.reshape(-1,3).tolist())
    mesh.update()
    for poly in mesh.polygons:poly.use_smooth=True
    return ob,mesh,used
def unwrap():
    ob,me,used=mkmesh('wrap',np.arange(len(F)))
    for v,p in zip(F,groups):
        for a,b in zip(v,np.roll(v,1)):
            k=edge(a,b)
            if k in gr and gr[k]!=p:seams.add(k)
            gr[k]=p
    for e in me.edges:e.use_seam=edge(*e.vertices) in seams
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    me.uv_layers.new()
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.001)
    bpy.ops.object.mode_set(mode='OBJECT')
    uv=np.array([x.uv[:] for x in me.uv_layers.active.data]).reshape(-1,3,2)
    bpy.data.objects.remove(ob,do_unlink=True)
    return uv
gr={}
uv=unwrap()
# The inner mouth ring has its own straightened strip.
for i in np.where(groups=="throat")[0]:
    base=F[i].min()
    origin=F[groups=="throat"].min()
    index=F[i]-origin
    a=index%16
    if a.max()==15 and a.min()==0:a[a==0]=16
    uv[i]=np.stack([a*.005,(index//16)*.011],1)

np.save('tmp/uv',uv)
from atlas import pack
from paint import paint,unit
uv=pack(uv,groups)
def lighting():
    x,y,z=P[F].transpose(1,0,2)
    n=unit(np.cross(y-x,z-x))
    N=np.zeros_like(P)
    for i in range(3):
        d=unit(P[F[:,i-1]]-P[F[:,i]])
        e=unit(P[F[:,(i+1)%3]]-P[F[:,i]])
        np.add.at(N,F[:,i],n*np.arccos(np.clip((e*d).sum(1),-1,1))[:,None])
    N=unit(N)
    tree=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
    from mathutils import Vector
    obs=[]
    rng=np.random.default_rng(39)
    rays=[Vector(d) for d in unit(rng.normal(size=(162,3)))]
    for pt,n in zip(P,N):
        o=Vector(pt+n*1.7);vn=Vector(n)
        ao=0.;total=0.
        for r in rays:
            k=vn.dot(r)
            if k<.05:continue
            hit=tree.ray_cast(o,r,180)[3]
            if hit:ao+=k*(1.-hit/180)**1.6
            total+=k
        obs.append(1-ao/total)
    return N,np.array(obs)
N,ao=lighting()
np.savez('tmp/preview',N=N,ao=ao,uv=uv)
atlas=paint(uv,P,F,tags,A,N,ao)
im=bpy.data.images.new('Butterscotch',width=1024,height=1024,alpha=False)
im.pixels.foreach_set(np.dstack([atlas/255,np.ones((1024,1024))]).astype('f').ravel())
im.file_format='JPEG'
im.filepath_raw=os.path.abspath('tmp/base.jpg')
scene.render.image_settings.quality=97
im.save(quality=97)
im=bpy.data.images.load(os.path.abspath('tmp/base.jpg'))
for m in list(bpy.data.meshes):
    if m.users==0:bpy.data.meshes.remove(m)
obs=[]
team=np.isin(tags,teamtags)
for nm,sel in [('body',~team),('team',team)]:
    ob,me,used=mkmesh(nm,sel);obs.append(ob)
    me.uv_layers.new()
    me.uv_layers.active.data.foreach_set('uv',(uv[sel]/1024).astype('f').ravel())
    for b in names:ob.vertex_groups.new(name=b)
    for i,v in enumerate(used):
        for k,w in weights[v].items():ob.vertex_groups[k].add([i],w,'REPLACE')
    md=ob.modifiers.new('Snowball','ARMATURE');md.object=arm
    mat=bpy.data.materials.new(nm);mat.use_nodes=True;me.materials.append(mat)
    t=mat.node_tree;t.nodes.clear()
    out=t.nodes.new('ShaderNodeOutputMaterial');em=t.nodes.new('ShaderNodeEmission')
    tex=t.nodes.new('ShaderNodeTexImage');tex.image=im
    plug=tex.outputs[0]
    if nm=='team':
        mult=t.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1;mult.inputs[2].default_value=(.93,.012,.024,1)
        t.links.new(plug,mult.inputs[1]);plug=mult.outputs[0]
    t.links.new(plug,em.inputs[0]);t.links.new(em.outputs[0],out.inputs[0])
from export import write_glb,compare
write_glb(obs)
compare()
scene.render.engine='CYCLES'
scene.cycles.samples=2;scene.cycles.use_denoising=False
scene.view_settings.view_transform='Standard'
scene.render.film_transparent=True
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
cam=bpy.data.objects.new('Look',bpy.data.cameras.new('Look'));bpy.context.collection.objects.link(cam)
scene.camera=cam;cam.data.type='ORTHO'
from mathutils import Vector
def look(name,angle=0,pitch=0,w=640,h=810,scale=1.52,center=(0,0,.69)):
    a=np.radians(angle);b=np.radians(pitch)
    d=Vector([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)])
    cam.location=Vector(center)+d*5
    cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
arm.animation_data_clear()
for b in arm.pose.bones:b.matrix_basis.identity()
for ang in [0,45,90,180]:
    look('rest'+str(ang),ang,4)
from poses import *
def change(action,fr):
    ad=arm.animation_data_create()
    ad.action=None
    for b in arm.pose.bones:b.matrix_basis.identity()
    ad.action=bpy.data.actions[action]
    ad.action_slot=ad.action.slots[0]
    scene.frame_set(fr)
def framed(name,action,fr,ang,pitch,w,h,scale=None):
    change(action,fr)
    points=calc(action,fr)
    a=np.radians(ang);b=np.radians(pitch)
    mat=np.array([[np.cos(a),np.sin(a),0],[-np.sin(a)*np.sin(b),np.cos(a)*np.sin(b),np.cos(b)],[np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)]])
    coords=points@mat.T
    center=(coords.max(0)+coords.min(0))@mat/2000
    size=scale or max((np.ptp(coords,0)[:2]/[w,h])*max(w,h))*.00108
    look(name,ang,pitch,w,h,size,center)
calc=skin(P,weights)
if 'all' in args:
    for key,fs in sequence.items():
        for i,fr in enumerate(fs):
            framed(key+str(i),key,fr,[0,48,151][i],[4,8,32][i],340,370)
if "depth" in args:
    from contacts import contacts
    contacts(P,F,tags,weights,crosscheck,True)
if 'check' in args:check(P,F,tags,weights,crosscheck)
for kk,fr,ang in [('idle',4,0),('sad',11,0),('glad',18,0),('knead',29,-20),('aim',0,-5),('up',13,21),('dodge',11,60),('sad-2',63,0)]:
    framed('pic'+kk,kk,fr,ang,4,550,700)
if 'audition' in args:
    audition={'idle':[(0,0),(4,0),(8,-5),(15,0),(31,0),(43,0),(63,0)],
        'aim':[(0,52),(8,56),(15,32),(24,42),(4,-45),(12,-75),(17,-56)],
        'knead':[(12,30),(14,-34),(19,24),(21,5),(23,-18),(25,12),(29,33)],
        'throw':[(3,25),(4,58),(5,12),(7,32),(8,27),(9,0),(12,-16)],
        'fall-back':[(4,0),(7,30),(9,67),(11,54),(14,75),(18,55),(23,30)],
        'fall-front':[(5,50),(7,33),(9,50),(11,64),(13,95),(16,123),(26,140)],
        'dizzy':[(0,20),(5,-24),(11,33),(14,-35),(27,0),(39,60),(47,-16)],
        'run':[(0,50),(2,37),(3,54),(5,-56),(7,-46),(11,-47),(14,51)],
        'glad':[(6,-23),(12,28),(17,31),(33,-10),(46,0),(52,-15),(55,20)],
        'sad':[(8,18),(15,-10),(27,-40),(38,-5),(53,20),(60,19),(72,12)]}
    for key,pairs in audition.items():
        for i,(fr,ang) in enumerate(pairs):
            framed('choose'+key+str(i),key,fr,ang,18 if key in ['fall-front','knead'] else 6,322,327)
if 'sheet' in args or not [a for a in args if a!='--']:
    import folio
    folio.render(framed)

if "verify" in args:
    from verify import verify
    verify()
