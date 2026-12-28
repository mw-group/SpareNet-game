"""Build from refs/fish2.glb and concept.png with node blender.mjs make.py.
Optional passes after -- are ref, clay, uv, test and poses.
"""
import bpy,sys,os
from mathutils import Vector,Matrix
import numpy as np
from math import *
BASE=os.path.abspath(os.path.dirname(__file__))
os.chdir(BASE)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,BASE)
path=lambda p:os.path.join(BASE,p)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
bpy.ops.import_scene.gltf(filepath=path("refs/fish2.glb"),bone_heuristic='BLENDER')
arm=next(o for o in s.objects if o.type=='ARMATURE')
old=bpy.data.objects['body']
arm.data.pose_position="REST"
bpy.context.view_layer.update()
def camera(angle,high,center,size,w,h):
    if s.camera is None:
        cam=bpy.data.objects.new('camera',bpy.data.cameras.new('lens'));s.collection.objects.link(cam);s.camera=cam
    cam=s.camera
    cam.data.type='ORTHO'
    cam.data.ortho_scale=size
    cam.rotation_euler=(radians(90-high),0,radians(angle))
    cam.location=Vector(center)+cam.rotation_euler.to_matrix()@Vector((0,0,6))
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
def wb(color):
    s.render.engine="BLENDER_WORKBENCH"
    sh=s.display.shading;sh.light="FLAT";sh.color_type=color
    s.view_settings.view_transform='Standard'
    s.render.film_transparent=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    s.display.render_aa='16'
def draw(name):
    s.render.filepath=path('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    print([(v.name,v.data_type,v.domain) for v in old.data.attributes])
    print(arm.name,arm.matrix_world,old.matrix_world)
    for bone in arm.data.bones:print(bone.name,tuple(round(x,4) for x in arm.matrix_world@bone.head_local),tuple(round(x,4) for x in arm.matrix_world@bone.tail_local))
    print([(a.name,list(a.frame_range)) for a in bpy.data.actions])
    wb('VERTEX')
    for i,a in enumerate([0,90,180,-90,36]):
        camera(a,0 if i<4 else 24,(0,0,.735),1.6,480,640);draw('ref'+str(i))
    sys.exit(0)
from sculpt import V,F,W,Tag,Cut,Aux,H,unit
import bmesh
from mathutils.bvhtree import BVHTree
bpy.data.objects.remove(old,do_unlink=True)
mesh=bpy.data.meshes.new('baker')
mesh.from_pydata([(x*unit,y*unit,(862-t)*unit) for x,y,t in V],[],F)
ob=bpy.data.objects.new('body',mesh)
s.collection.objects.link(ob)
bpy.context.view_layer.objects.active=ob;ob.select_set(True);arm.select_set(False)
bm=bmesh.new();bm.from_mesh(mesh)
for e in bm.edges:
    if not e.is_manifold: raise ValueError('Cage has an open or branching edge')
    elif len(set(Tag[f.index] for f in e.link_faces))>1 or tuple(sorted(v.index for v in e.verts)) in Cut:e.seam=True
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
for v in bm.verts:
    if not v.link_edges:bm.verts.remove(v)
bm.to_mesh(mesh);bm.free()
mesh.update()
def reindex():
    global src,xyz,attr
    src=sorted({p for f in F for p in f})
    assert len(src)==len(mesh.vertices)
    xyz=np.array(V)[src]
    attr=np.array(Aux)[src]
    assert np.max(abs(xyz-np.array([(v.co[0]/unit,v.co[1]/unit,862-v.co[2]/unit) for v in mesh.vertices])))<.001
reindex()
for n in arm.data.bones.keys():ob.vertex_groups.new(name=n)
for i,p in enumerate(src):
    for bone,k in W[p].items():
        if k>1.e-6:ob.vertex_groups[bone].add([i],k,'REPLACE')
ob.parent=arm;ob.modifiers.new('Skin','ARMATURE').object=arm
for face in mesh.polygons:face.use_smooth=True
def audit():
    from collections import Counter
    vt=[v.co for v in mesh.vertices]
    fs=[tuple(t.vertices) for t in mesh.loop_triangles]
    tags=[Tag[t.polygon_index] for t in mesh.loop_triangles]
    bvh=BVHTree.FromPolygons(vt,fs,all_triangles=True)
    pairs=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(fs[i])&set(fs[j])]
    assert not pairs, Counter((tags[i],tags[j]) for i,j in pairs)
    print('triangles',len(fs),'vertices',len(vt),'min edge',min((vt[e.vertices[0]]-vt[e.vertices[1]]).length for e in mesh.edges))
audit()
def views(prefix):
    for i,(a,h) in enumerate([(0,0),(90,0),(180,0),(-90,0),(37,8),(-38,33),(136,17)]):
        camera(a,h,(0,0,H/2),1.64,600,800);draw(prefix+str(i))
    camera(40,8,(0,-.035,1.21),.71,840,800);draw(prefix+'head')
    camera(34,9,(.468,-.023,.567),.38,680,680);draw(prefix+'hand')
if 'clay' in args:
    wb('SINGLE')
    sh=s.display.shading
    sh.light='STUDIO';sh.studio_light='paint.sl';sh.single_color=(.74,.56,.38)
    sh.show_cavity=True;sh.cavity_type='BOTH'
    views('c')
    sys.exit(0)
def uv_solve():
    mesh.uv_layers.new(name='Bake')
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.001)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    uv=mesh.uv_layers.active.data
    for face in mesh.polygons:
        scale={'face':1.65,'nose':1.45,'hair':1.18,'cap':.98,'shirt0':1.23,'shirt1':1.22,'ear':1.25,'band0':1.18,'pants0':1.04,'tread':.8,'sole':.72,'knot':1.05}.get(Tag[face.index],1)
        for k in face.loop_indices:uv[k].uv*=scale
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.00455,shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
def checkuv():
    from collections import Counter
    uv=mesh.uv_layers.active.data
    arr=np.array([[tuple(uv[k].uv) for k in t.loops] for t in mesh.loop_triangles])*1024
    a,b,c=arr.transpose(1,0,2)
    det=((b-a)*((c-a)[:,::-1])).dot(np.array([1,-1]))
    print('area',sum(abs(det))/2097152,'flipped',Counter(Tag[t.polygon_index] for t,x in zip(mesh.loop_triangles,det) if x<=0))
    for i in np.where(det<=0)[0][:10]:print('bad UV',arr[i], [src[k] for k in mesh.loop_triangles[int(i)].vertices])
    print('UV bounds',arr.min(),arr.max())
    assert np.all(det>0)
    return arr
if "reuse" in args:
    olduv=np.load("tmp/bakeuv.npy");mesh.uv_layers.new(name="Bake");mesh.uv_layers.active.data.foreach_set("uv",olduv)
else:
    uv_solve()
    np.save("tmp/bakeuv.npy",np.array([tuple(q.uv) for q in mesh.uv_layers.active.data],np.float32).ravel())
tu=checkuv()
if 'uv' in args:
    for e in mesh.edges:
        i,j=e.vertices
        if np.linalg.norm(xyz[i]-xyz[j])<4.55:print(src[i],src[j],xyz[i],xyz[j])
    np.savez('tmp/uv.npz',tu=tu,tag=[Tag[t.polygon_index] for t in mesh.loop_triangles])
    sys.exit(0)
def visibility():
    # Proximity-weighted ambient occlusion. Uniform Fibonacci sampling of the sphere.
    bv=BVHTree.FromPolygons([v.co for v in mesh.vertices],[t.vertices[:] for t in mesh.loop_triangles],all_triangles=True)
    dirs=[]
    for j in range(240):
        z=(j+.5)/120-1;f=sqrt(1-z*z);a=j*2.399963
        dirs.append(Vector((cos(a)*f,sin(a)*f,z)))
    occ=[]
    for k,v in enumerate(mesh.vertices):
        n=v.normal;p=v.co+n*.001
        sh=0
        for d in dirs:
            f=n.dot(d)
            if f<.01:continue
            l=bv.ray_cast(p,d,.145)[3]
            if l!=None:sh+=f*(1-l/.145)**2
        occ.append(sh/60)
    return np.array(occ)
def raster():
    inds=[];barys=[];ij=[];labels=[]
    for uv,t in zip(tu,mesh.loop_triangles):
        x0,y0=np.floor(uv.min(axis=0)).astype(int);x1,y1=np.ceil(uv.max(axis=0)).astype(int)
        y,x=np.mgrid[y0:y1,x0:x1].reshape(2,-1)
        e,f=uv[1]-uv[0],uv[2]-uv[0]
        area=e[0]*f[1]-e[1]*f[0]
        xx,yy=x+.5-uv[0,0],y+.5-uv[0,1]
        u=(xx*f[1]-yy*f[0])/area
        v=(yy*e[0]-xx*e[1])/area
        m=(u>=0)&(v>=0)&(u+v<=1)
        if not m.any():continue
        ij.append(y[m]*1024+x[m])
        barys.append(np.stack([1-u[m]-v[m],u[m],v[m]],1))
        inds.append(np.tile(np.array(t.vertices),(m.sum(),1)))
        labels.extend([Tag[t.polygon_index]]*m.sum())
    ids=np.concatenate(ij)
    pts=np.concatenate(inds)
    w=np.concatenate(barys)
    print('coverage',len(ids),'overlap',len(ids)-len(np.unique(ids)))
    assert len(ids)==len(np.unique(ids))
    data=np.column_stack([xyz,attr,[tuple(q.normal) for q in mesh.vertices],visibility()])
    samples=np.einsum('ijk,ij->ik',data[pts],w)
    return ids,samples,np.array(labels)
def rgba(arr):
    h,w=arr.shape[:2]
    out=np.ones((h,w,4),np.float32)
    out[:,:,:3]=arr[:,:,:3]
    return out
def save_img(arr,file,fmt='PNG',q=98):
    h,w=arr.shape[:2]
    im=bpy.data.images.new('art',w,h,alpha=False,float_buffer=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(rgba(np.clip(arr/255,0,1)).ravel())
    im.file_format=fmt;im.filepath_raw=path(file)
    im.save(quality=q)
    bpy.data.images.remove(im)
def read_img(file,raw=False):
    im=bpy.data.images.load(path(file))
    if raw:im.colorspace_settings.name='Non-Color'
    w,h=im.size
    arr=np.empty(w*h*4,np.float32);im.pixels.foreach_get(arr)
    bpy.data.images.remove(im)
    return arr.reshape(h,w,4)
def bake():
    from pigment import paint
    if 'reuse' in args:
        ids,samples,labels=[q for q in np.load('tmp/cache.npz').values()]
    else:
        ids,samples,labels=raster()
        np.savez('tmp/cache.npz',i=ids,s=samples,l=labels)
    art=read_img('concept.png',True)[::-1,:,:3]*255
    print('check concept',art[176,324])
    pixels=np.zeros((1024*1024,3),np.float32)
    active=np.zeros(1024*1024,bool)
    for name in np.unique(labels):
        ii=labels==name
        pixels[ids[ii]]=paint(name,samples[ii].T,art)
    active[ids]=True
    pixels=pixels.reshape(1024,1024,3)
    active=active.reshape(1024,1024)
    # continue each island's edge into the mip guard
    for i in range(13):
        y,x=np.where(~active)
        grown=active.copy()
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(-1,1),(1,-1)]:
            y1=np.clip(y+dy,0,1023);x1=np.clip(x+dx,0,1023)
            m=active[y1,x1]&~grown[y,x]
            pixels[y[m],x[m]]=pixels[y1[m],x1[m]]
            grown[y[m],x[m]]=True
        active=grown
    pixels[~active]=(64,75,102)
    save_img(pixels,'tmp/wax.jpg','JPEG',99)
if 'skip' not in args:bake()
tex=bpy.data.images.load(path('tmp/wax.jpg'))
mat=bpy.data.materials.get('wax')
if not mat.node_tree:mat.use_nodes=True
nodes=mat.node_tree.nodes;nodes.clear()
out=nodes.new("ShaderNodeOutputMaterial")
shader=nodes.new('ShaderNodeBsdfPrincipled')
tx=nodes.new("ShaderNodeTexImage");tx.image=tex;nodes.active=tx
mat.node_tree.links.new(tx.outputs['Color'],shader.inputs['Base Color'])
mat.node_tree.links.new(shader.outputs[0],out.inputs['Surface'])
mesh.materials.append(mat)
wb('TEXTURE')
views('p')
if 'test' in args:sys.exit(0)
def pose(n,f):
    arm.data.pose_position='POSE'
    ad=arm.animation_data;ad.use_nla=False
    a=bpy.data.actions[n]
    ad.action=a
    ad.action_slot=a.slots[0]
    s.frame_set(int(f),subframe=float(f)%1)
    bpy.context.view_layer.update()
def shot(n,f,a,h,w=380,Ht=440,scale=.93,name=None):
    pose(n,f)
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    co=np.array([v.co[:] for v in ev.data.vertices])
    camera(a,h,(0,0,0),1,w,Ht)
    R=np.array(s.camera.rotation_euler.to_matrix())
    p=co@R;lo=p.min(0);hi=p.max(0)
    size=max((hi-lo)[:2]/np.array([w,Ht]))*max(w,Ht)/scale
    target=(hi+lo)*.5
    camera(a,h,R@target,size,w,Ht)
    draw(name or n+str(f))
    return co
def exercise():
    from collections import Counter
    fs=[tuple(t.vertices) for t in mesh.loop_triangles]
    tags=[Tag[t.polygon_index] for t in mesh.loop_triangles]
    checks=0
    def spans(co):
        a,b,c=co[np.array(fs)].transpose(1,0,2)
        return np.linalg.norm(np.cross(b-a,c-a),axis=1)
    source=spans(np.array([v.co for v in mesh.vertices]))
    for n in sorted(bpy.data.actions.keys()):
        issues=Counter()
        worst=0;frame=1;fold=1;foldp=None
        for f in np.arange(1,bpy.data.actions[n].frame_range[1]+.01,.25):
            pose(n,f)
            checks+=1
            ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            vt=[v.co for v in ev.data.vertices]
            bvh=BVHTree.FromPolygons(vt,fs,all_triangles=True)
            pairs=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(fs[i])&set(fs[j])]
            if len(pairs)>worst:worst=len(pairs);frame=f
            issues.update((tags[i],tags[j]) for i,j in pairs)
            ratio=spans(np.array(vt))/source
            if ratio.min()<fold:fold=ratio.min();foldp=[f,tags[ratio.argmin()],*(src[i] for i in fs[ratio.argmin()])]
        print(n,'contacts',worst,'min triangle area ratio',round(fold,3))
        assert worst==0 and fold>0.01,(n,frame,issues,foldp)
    print('Checked',checks,'poses')
    return checks

def skin_samples():
    bones=list(arm.data.bones.keys())
    mats=[]
    for n,fr in [('cheer',[1,11,22]),('draw',[1]),('fall',[8,16,19,22,24,25,26]),('idle',[3]),('kick',[1,4,6,8,11]),('pass',[1,5,9]),('run',[1,3,5,7,9,11,13,15]),('sad',[21]),('slide',[4,10,16,17,20]),('sprint',[1,3,4,5,7,8,9,11,12])]:
        for f in fr:
            pose(n,f)
            mats.append([np.array(arm.pose.bones[bn].matrix@arm.data.bones[bn].matrix_local.inverted()) for bn in bones])
    return bones,np.array(mats)
def tune():
    from fit import refine
    bones,ms=skin_samples()
    tri=np.array(src)[np.array([list(t.vertices) for t in mesh.loop_triangles])]
    refine(V,W,unit,bones,ms,tri,[Tag[t.polygon_index] for t in mesh.loop_triangles])
    # Two corners at the crotch share a little more of the support leg
    # at the hem so the inside of the kicking thigh stays clear.
    for v in src:
        x,y,t=V[v]
        if abs(t-636)<1 and 0<x<13:
            k=.095 if y<-55 else .075
            W[v]['legR']-=k
            W[v]['legL']+=k
    ob.vertex_groups.clear()
    for n in bones:ob.vertex_groups.new(name=n)
    for i,p in enumerate(src):
        for bone,k in W[p].items():
            if k>1.e-6:ob.vertex_groups[bone].add([i],k,'REPLACE')
    arm.data.pose_position='REST'
    bpy.context.view_layer.update()
tune()
if 'poses' in args:
    for n,a in zip(['run','kick','sprint','pass','slide','cheer','sad','fall','draw','idle'],[30,40,-50,25,-35,13,-20,32,-24,20]):
        end=bpy.data.actions[n].frame_range[1]
        for i in range(4):shot(n,1+round((end-1)*i/4),a,13,320,380,name='m'+n+str(i))
    sys.exit(0)
checks=exercise()
if 'exercise' in args:sys.exit(0)
import package_glb
refpath='refs/fish2.glb'
dest='out/lh-kickabout-fish2.glb'
package_glb.write(refpath,dest,mesh,ob,'tmp/wax.jpg')
package_glb.compare(refpath,dest,'out/notes.md',checks)
if 'export' in args:sys.exit(0)
# Inspect the serialized asset, including JPEG and the skin from the glTF importer.
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.fps=24
bpy.ops.import_scene.gltf(filepath=path(dest),bone_heuristic='BLENDER')
arm=next(o for o in s.objects if o.type=='ARMATURE')
ob=bpy.data.objects['body']
assert len(ob.data.loop_triangles)==len(tu)
arm.data.pose_position='REST'
for m in ob.data.materials:
    m.node_tree.nodes.active=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
wb('TEXTURE')
import sheet
sheet.make(H,camera,draw,read_img,save_img,shot,pose)
