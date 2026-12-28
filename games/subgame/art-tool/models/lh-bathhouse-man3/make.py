"""Rebuild with node blender.mjs make.py
Optional modes after -- are ref, clay, draft, inspect, test, or qa.
All generated assets and intermediates live in this project directory.
"""
import bpy,sys,math,os
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
if not set(sys.argv)&{'ref','clay','draft','test','inspect','export','reuse','review'}:
    sys.argv.extend(['export','sheet','distance','qa','notes'])
from mathutils import Vector,Matrix
from math import *
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/man3.glb"))
obj=bpy.data.objects['soft']
rig=obj.find_armature()
rig.data.pose_position='REST'
bpy.context.view_layer.update()
def camera():
    c=bpy.data.cameras.new("Studio")
    cam=bpy.data.objects.new("Studio",c); s.collection.objects.link(cam)
    s.camera=cam;c.type='ORTHO'
    cam.location=(0,-6,0.78);cam.rotation_euler=(pi/2,0,0)
    s.render.engine='BLENDER_WORKBENCH'
    s.display.shading.light='STUDIO';s.display.shading.color_type='VERTEX'
    s.display.shading.show_specular_highlight=False
    s.view_settings.view_transform='Standard'
    s.world=bpy.data.worlds.new("Backdrop");s.world.color=(.39,.44,.52)
    s.render.resolution_percentage=100
    return cam
def ref():
    cam=camera();cam.data.ortho_scale=5.3;s.render.resolution_x=2000;s.render.resolution_y=700
    for i,ang in enumerate([0,90,180,270,40]):
        ob=obj.copy();s.collection.objects.link(ob);ob.parent=None
        ob.matrix_world=Matrix.Translation(((i-2)*1.06,0,0))@Matrix.Rotation(radians(ang),4,'Z')
        ob.modifiers.clear()
    obj.hide_render=True
    s.render.filepath=os.path.abspath('ref.png')
    bpy.ops.render.render(write_still=True)
sys.path.insert(0,os.getcwd())
if 'ref' in sys.argv:
    ref()
    sys.exit(0)
from sculpt import *
build()
# Keep the source height. Set the bottom of the soles on the ground while
# keeping every bone pivot and the hands fixed. Paint in original pattern space.
pattern=np.array(V)
clearance=pattern[:,2].min()
def ground(z):
    return z-clearance*max(np.clip((175-z)/80,0,1),np.clip((z-1150)/258,0,1))
V[:]=[(x,y,ground(z))for x,y,z in V]
import mathutils
from collections import Counter
def collisions(pts,more=False):
    tree=mathutils.bvhtree.BVHTree.FromPolygons(pts,F)
    bad=[(i,j)for i,j in tree.overlap(tree) if i<j and not set(F[i])&set(F[j])]
    print('collisions',len(bad),Counter((tags[i],tags[j]) for i,j in bad))
    if more:
        for i,j in bad[::max(1,len(bad)//20)]:
            print(tags[i],tags[j],np.mean(np.array(pts)[F[i]],0).round(),np.mean(np.array(pts)[F[j]],0).round())
    return tree
tree=collisions(V,True)
m=bpy.data.meshes.new('Guest')
m.from_pydata(np.array(V)*.001,[],F)
m.update()
obj.data=m;obj.vertex_groups.clear()
for b in rig.data.bones:obj.vertex_groups.new(name=b.name)
for i,w in enumerate(W):
    for b,vv in w.items():
        if vv>0:obj.vertex_groups[b].add([i],vv,'REPLACE')
for p in m.polygons:p.use_smooth=True
for e in m.edges:e.use_edge_sharp=e.key in hard
uv=m.uv_layers.new()
for p,coords in zip(m.polygons,UV):
    for k,(u,v) in zip(p.loop_indices,coords):
        uv.data[k].uv=(u/1024,v/1024)
m.update()
m.calc_loop_triangles()
if "qa" in sys.argv:
    import geom
    geom.check(m,tags,V,True)
    geom.grip(m,V)
def review(texture=False):
    cam=camera()
    if texture:s.display.shading.light='FLAT';s.display.shading.color_type='TEXTURE'
    else:
        s.display.shading.color_type='SINGLE';s.display.shading.single_color=(.79,.62,.49)
        s.display.shading.show_cavity=True;s.display.shading.cavity_type='BOTH'
    cam.data.ortho_scale=4.15;cam.location.z=.71;s.render.resolution_x=1980;s.render.resolution_y=760
    for i,ang in enumerate([0,-74,180,90,36]):
        ob=obj.copy();s.collection.objects.link(ob);ob.parent=None
        ob.matrix_world=Matrix.Translation(((i-2)*.83+([0,-.1,0,.1,0][i]),0,0))@Matrix.Rotation(radians(ang),4,'Z')
        ob.modifiers.clear()
    obj.hide_render=True
    s.render.filepath=os.path.abspath('review.png')
    bpy.ops.render.render(write_still=True)
def surface():
    # Accumulate visibility at vertices, averaging split corners only within each smooth fan.
    samples=180
    dirs=[]
    for i in range(samples):
        z=(i+.5)*2/samples-1;t=i*2.399963
        dirs.append(Vector((sqrt(1-z*z)*cos(t),sqrt(1-z*z)*sin(t),z)))
    def ao(i,n):
        hit=0.;o=Vector(V[i])+n*1.7
        for d in dirs:
            t=d.dot(n)
            if t<=.025:continue
            p=tree.ray_cast(o,d,205)[3]
            if p!=None:hit+=t*(1-p/205)**1.65
        return min(1,4*hit/samples)
    cache={}; arr=[]
    for l,n in zip(m.loops,m.corner_normals):
        i=l.vertex_index;no=n.vector
        key=(i,*tuple(round(t,3)for t in no))
        if key not in cache:cache[key]=ao(i,no)
        arr.append((*pattern[i],*no,0.,0.,cache[key]))
    for j,p in enumerate(m.polygons):
        for i,k in enumerate(p.loop_indices):
            arr[k]=(*arr[k][:6],*K[j][i],arr[k][-1])
    return np.asarray(arr)
def raster(scale=1):
    import paint
    loops=surface()
    a=np.asarray([v for face in UV for v in face])*scale
    size=1024*scale
    atlas=np.zeros((size,size,3),dtype=np.float32)
    used=np.zeros((size,size),bool)
    print('AO',np.mean(loops[:,-1]))
    stamps=defaultdict(list)
    for tri in m.loop_triangles:
        k=list(tri.loops);t=a[k]
        xmin,ymin=np.floor(t.min(0)).astype(int);xmax,ymax=np.ceil(t.max(0)).astype(int)
        y,x=np.mgrid[ymin:ymax,xmin:xmax]
        co=np.stack((x.ravel()+.5,y.ravel()+.5),axis=1)
        m1=np.linalg.inv((t[1:]-t[0]))
        b=(co-t[0])@m1
        ba=np.column_stack((1-b.sum(1),b))
        mask=ba.min(1)>-1e-6
        idx=co[mask].astype(int)
        par=ba[mask]@loops[k]
        stamps[tags[tri.polygon_index]].append((idx,par))
    for tag,q in stamps.items():
        idx=np.concatenate([x for x,a in q]);data=np.concatenate([a for x,a in q])
        nor=data[:,3:6];nor/=np.maximum(.01,np.linalg.norm(nor,axis=1,keepdims=True))
        rgb=paint.color(tag,data[:,:3],nor,data[:,6:8],data[:,8])
        atlas[idx[:,1],idx[:,0]]=rgb
        used[idx[:,1],idx[:,0]]=True
    print('Coverage',np.mean(used))
    # edge extrusion to fill mip gutters
    for it in range(6*scale):
        for axis,d in [(0,1),(1,1),(0,-1),(1,-1)]:
            cond=np.roll(used,d,axis)&~used
            atlas[cond]=np.roll(atlas,d,axis)[cond]
            used|=cond
    atlas[~used]=[74,46,41]
    return atlas.reshape(1024,scale,1024,scale,3).mean((1,3))/255
def paint_atlas():
    pixels=raster(1 if 'draft' in sys.argv else 2)
    im=bpy.data.images.new('Colors',1024,1024,alpha=False,float_buffer=True)
    rgba=np.ones((1024,1024,4),dtype=np.float32)
    rgba[:,:,:3]=np.where(pixels<.04045,pixels/12.92,((pixels+.055)/1.055)**2.4)
    im.pixels.foreach_set(rgba.ravel())
    s.view_settings.view_transform='Standard';s.render.image_settings.file_format='JPEG'
    s.render.image_settings.quality=98
    s.render.image_settings.color_mode='RGB'
    im.save_render(os.path.abspath('atlas.jpg'),scene=s)
    s.render.image_settings.file_format='PNG'
def dress():
    im=bpy.data.images.load(os.path.abspath('atlas.jpg'))
    mat=bpy.data.materials['wax']
    m.materials.append(mat)
    nt=mat.node_tree;nt.nodes.clear()
    t=nt.nodes.new('ShaderNodeTexImage');t.image=im
    nt.nodes.active=t
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    em=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(t.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
if 'clay' in sys.argv:review()
else:
    if not 'reuse' in sys.argv:paint_atlas()
    dress()
    if "inspect" in sys.argv:
        import shots
        shots.inspect_pose(rig,obj,F,tags,K,V)
    elif "test" in sys.argv:
        import shots
        shots.motioncheck(rig,obj,camera(),[list(t.vertices) for t in m.loop_triangles],[tags[t.polygon_index] for t in m.loop_triangles])
    elif "export" in sys.argv:
        if 'notes' in sys.argv:
            # Keep the final triangle order for the motion contact check.
            triangle_tags=[tags[t.polygon_index] for t in m.loop_triangles]
        
        import glb
        glb.write(m,obj,rig)
        glb.audit()
    else:review(True)
if 'sheet' in sys.argv or 'distance' in sys.argv:
    import shots,glb
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb.output))
    obj=bpy.data.objects['soft'];rig=obj.find_armature()
    im=shots.active_image(obj.data.materials[0]);print('reimport',im.size[:])
    cam=camera()
    if 'notes' in sys.argv:
        import geom
        contacts=geom.check_export_motions(rig,obj,triangle_tags)
        glb.notes(contacts,im.size[:])
    if 'distance' in sys.argv:shots.game_distance(obj,rig,cam)
    if 'sheet' in sys.argv:shots.sheet(obj,rig,cam)
