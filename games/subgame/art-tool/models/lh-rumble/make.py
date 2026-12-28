"""Rebuild the skinned badger and its unlit presentation with node blender.mjs make.py.
Optional modes after -- are ref, test, review, motion, close, stress, audit and sheet.
All geometry, pigment, skinning and rendering run inside Blender.
"""
import bpy, os, sys
from mathutils import Vector, Matrix
import numpy as np
from math import pi
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
sys.path.insert(0,root)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
import package
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print(root,args)
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path),bone_heuristic='BLENDER',guess_original_bind_pose=False)
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    rig.data.pose_position='REST'
    return sc,rig,next(o for o in sc.objects if o.type=='MESH')
def setup(sc,w,h,scale):
    if 'test' not in args:sc.render.engine='CYCLES'
    sc.cycles.samples=2
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.render.resolution_x=w; sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('studio')
    sc.world.color=(.64,.71,.77)
    cam=bpy.data.objects.new('camera',bpy.data.cameras.new('camera'))
    sc.collection.objects.link(cam)
    sc.camera=cam
    cam.data.type='ORTHO'
    cam.data.ortho_scale=scale
    cam.location=(0,-6,.7)
    cam.rotation_euler=(pi/2,0,0)
    return cam
def render(sc,path):
    if path not in ('ref','near','far') and '/' not in path:path='tmp/'+path
    sc.render.filepath=os.path.abspath(path+'.png')
    bpy.ops.render.render(write_still=True)
def flat(o):
    mat=o.active_material
    nt=mat.node_tree
    src=next(n for n in nt.nodes if n.type in ('TEX_IMAGE','VERTEX_COLOR','ATTRIBUTE'))
    em=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(src.outputs[0],em.inputs[0])
    nt.links.new(em.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
def reference():
    sc,rig,o=load('refs/club0.glb')
    for b in rig.data.bones:print(b.name,tuple(round(x,5) for x in b.head_local),tuple(round(x,5) for x in b.tail_local))
    for a in bpy.data.actions:print(a.name,a.frame_range[:])
    print([n.type for n in o.active_material.node_tree.nodes])
    flat(o)
    setup(sc,1920,560,5.3)
    for i,angle in enumerate([0,90,180,270,38]):
        c=o.copy()
        sc.collection.objects.link(c)
        c.modifiers.clear();c.parent=None
        c.matrix_world=Matrix.Translation(((i-2)*1.04,0,0))@Matrix.Rotation(angle*pi/180,4,'Z')@o.matrix_world
    o.hide_render=True
    render(sc,'ref')
if 'ref' in args: reference()
from mathutils.bvhtree import BVHTree
import bmesh
def model():
    import sculpt as m
    sc,rig,o=load('refs/club0.glb')
    m.build()
    used=sorted(set(i for f in m.F for i in f))
    vmap={i:k for k,i in enumerate(used)}
    P=np.array(m.V)[used]
    P[:,2]*=1402.736783/np.max(P[:,2])
    m.attr=np.array(m.attr)[used]
    mesh=bpy.data.meshes.new('guest')
    mesh.from_pydata(P/1000,[],[[vmap[i] for i in f] for f in m.F])
    mesh.update()
    o.data=mesh
    uv=mesh.uv_layers.new(name='Paint')
    for p,row in zip(mesh.polygons,m.UV):
        for i,(x,y) in zip(p.loop_indices,row):
            uv.data[i].uv=(x/1024,1-y/1024)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    print('edges',len(bm.edges),'nonmanifold',sum(not e.is_manifold for e in bm.edges), 'nonorientable',sum(not e.is_contiguous for e in bm.edges))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    bm.to_mesh(mesh);bm.free()
    mesh.update()
    mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
    o.vertex_groups.clear()
    for b in rig.data.bones:
        o.vertex_groups.new(name=b.name)
    for i,k in enumerate(used):
        for bone,weight in m.W[k].items():o.vertex_groups[bone].add([i],weight,'REPLACE')
    print('size',P.min(0),P.max(0))
    check(mesh,m)
    if "test" not in args:
        import tailoring
        tailoring.relax(mesh,rig,o,sc,activate)
    return sc,rig,o,m
def check(mesh,m,verbose=False):
    from collections import Counter
    mesh.calc_loop_triangles()
    tris=[list(t.vertices) for t in mesh.loop_triangles]
    tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],tris,all_triangles=True)
    pairs=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(tris[a])&set(tris[b])]
    def name(i):return m.group[mesh.loop_triangles[i].polygon_index]
    def center(i):return tuple(round(x*1000) for x in mesh.loop_triangles[i].center)
    print('rest intersections',len(pairs),Counter((name(a),name(b)) for a,b in pairs))
    if 'test' not in args:assert not pairs
    if verbose:
        for a,b in pairs[:160]:
            print(name(a),a,center(a),name(b),b,center(b))
def array(sc,o,views,path,scale=1.52,w=520,h=700,origin=(0,0,.7)):
    cam=setup(sc,w*len(views),h,scale*w*len(views)/h)
    cam.location.z=0
    for i,angle in enumerate(views):
        c=o.copy()
        sc.collection.objects.link(c)
        c.modifiers.clear();c.parent=None
        c.matrix_world=Matrix.Translation(((i-(len(views)-1)/2)*scale*w/h,0,0))@Matrix.Rotation(angle*pi/180,4,'Z')@Matrix.Translation(-Vector(origin))
    o.hide_render=True
    render(sc,path)
    for ob in list(sc.objects):
        if ob.type=='MESH' and ob!=o:bpy.data.objects.remove(ob,do_unlink=True)
    o.hide_render=False
def test():
    sc,rig,o,m=model()
    check(o.data,m,True)
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='STUDIO'
    sc.display.shading.color_type='SINGLE'
    sc.display.shading.show_cavity=True
    sc.display.shading.cavity_type='BOTH'
    array(sc,o,[0,42,90,180],'clay')
    array(sc,o,[0,39,90],'head',.64,670,660,(0,-.07,1.13))
def save_image(data,path,jpeg=False):
    sc=bpy.context.scene
    h,w=data.shape[:2]
    img=bpy.data.images.new('bake buffer',width=w,height=h,alpha=False,float_buffer=True)
    img.colorspace_settings.name='Non-Color'
    img.pixels.foreach_set(np.concatenate([data/255.,np.ones((h,w,1))],axis=2).astype('f').ravel())
    sc.render.image_settings.file_format='JPEG' if jpeg else 'PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.quality=98
    sc.view_settings.view_transform='Raw'
    sc.render.dither_intensity=0
    img.save_render(os.path.abspath(path),scene=sc)
    bpy.data.images.remove(img)
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
def painting(sc,rig,o,m):
    import pigment
    if 'fast' not in args or not os.path.exists('paint.jpg'):
        img=pigment.bake(o.data,m,2)
        save_image(img,'paint.jpg',True)
    mat=bpy.data.materials['wax']
    o.data.materials.append(mat)
    nt=mat.node_tree
    nt.nodes.clear()
    src=nt.nodes.new('ShaderNodeTexImage')
    src.image=bpy.data.images.load(os.path.abspath('paint.jpg'))
    bs=nt.nodes.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Roughness'].default_value=.75
    nt.links.new(src.outputs[0],bs.inputs['Base Color'])
    nt.links.new(bs.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
def review():
    sc,rig,o,m=model()
    painting(sc,rig,o,m)
    flat(o)
    array(sc,o,[0,41,90,180],'review',w=489,h=755)
    array(sc,o,[0,44,90],'portrait',.63,651,648,(0,-.066,1.137))
def activate(sc,rig,name,frame):
    rig.data.pose_position='POSE'
    d=rig.animation_data
    d.use_nla=False
    d.action=bpy.data.actions[name]
    d.action_slot=d.action.slots[0]
    sc.frame_set(int(frame),subframe=frame-int(frame))
    bpy.context.view_layer.update()
def freeze(sc,o,rig,name,frame,angle=0,tilt=0):
    if name:activate(sc,rig,name,frame)
    else:
        rig.data.pose_position='REST'
        bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    copy=bpy.data.meshes.new_from_object(o.evaluated_get(deps))
    mat=Matrix.Rotation(tilt*pi/180,4,'X')@Matrix.Rotation(angle*pi/180,4,'Z')
    copy.transform(mat)
    ob=bpy.data.objects.new('clip',copy)
    sc.collection.objects.link(ob)
    return ob
def motion():
    sc,rig,o,m=model()
    painting(sc,rig,o,m)
    flat(o)
    setup(sc,2220,2020,10.7)
    sc.camera.location.z=0
    for j,a in enumerate(['throw','cheer','clap','glad','idle','ready','sad']):
        for i in range(8):
            f=1+(bpy.data.actions[a].frame_range[1]-1)*i/7
            angle=0 if i%2==0 else 60
            ob=freeze(sc,o,rig,a,f,angle)
            ob.location=((i-3.5)*1.34,0,(3-j)*1.37-.6)
            ob.scale=[.825]*3
    o.hide_render=True
    render(sc,'motion')
def stress():
    from collections import Counter
    sc,rig,o,m=model()
    mesh=o.data
    mesh.calc_loop_triangles()
    T=np.array([t.vertices[:] for t in mesh.loop_triangles])
    G=[m.group[t.polygon_index] for t in mesh.loop_triangles]
    P=np.array([v.co[:] for v in mesh.vertices])
    def area(X):
        a,b,c=X[T].transpose(1,0,2)
        return np.linalg.norm(np.cross(a-b,c-b),axis=1)
    rest=area(P)
    print('area range',min(rest),max(rest))
    near=[]
    for e in mesh.edges:
        a,b=e.vertices[:]
        dist=np.linalg.norm(P[a]-P[b])
        if dist<.005:near.append((round(dist*1000,3),list(np.rint(P[a]*1000).astype(int).tolist())))
    print('shortest edge',min(near))
    for action in bpy.data.actions:
        info=Counter();bad=Counter()
        for frame in range(1,int(action.frame_range[1])+1,2):
            activate(sc,rig,action.name,frame)
            o2=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            Q=np.array([v.co[:] for v in o2.data.vertices])
            tree=BVHTree.FromPolygons(Q,T,all_triangles=True)
            pairs=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(T[a])&set(T[b])]
            details=Counter((G[a],G[b]) for a,b in pairs)
            ratio=area(Q)/rest
            if frame in [5,11,39] and ratio.min()<.19:print("pinch",action.name,frame,round(ratio.min(),2),[(G[i],np.rint(1000*P[T[i]].mean(0)).astype(int).tolist()) for i in np.where(ratio<.18)[0][:9]])
            bad.update(G[i] for i in np.where(ratio<.18)[0])
            info|=details
            if 'detail' in args and frame in [1,9,17,29,41,51]:
                print(frame,len(pairs),details)
                for k in details:
                    a,b=next((a,b) for a,b in pairs if k==(G[a],G[b]))
                    print(k,np.rint(1000*P[T[a]].mean(0)).astype(int).tolist(),np.rint(1000*P[T[b]].mean(0)).astype(int).tolist())
        print(action.name,'max',dict(info),'crushed',dict(bad))
def detail():
    sc,rig,o,m=model();painting(sc,rig,o,m);flat(o)
    for act,f,part,w,path in [('ready',5,'handL',.38,'paw'),('cheer',12,'head',.87,'cheer'),('throw',39,'hips',.91,'throw')]:
        activate(sc,rig,act,f)
        p=rig.pose.bones[part].head
        print(act,part,p)
        if part=='handL':
            for b in ['foreL','handL']:
                B=rig.pose.bones[b]
                print(b,B.matrix@B.bone.matrix_local.inverted())
            B=rig.pose.bones['handL'];A=rig.pose.bones['foreL']
            print('relative',(A.matrix@A.bone.matrix_local.inverted()).inverted()@B.matrix@B.bone.matrix_local.inverted())
        ob=freeze(sc,o,rig,act,f)
        o.hide_render=True
        cam=setup(sc,1536,512,w*3)
        cam.location.z=0
        for i,ang in enumerate([-38,30,100]):
            ob2=ob.copy();sc.collection.objects.link(ob2)
            ob2.matrix_world=Matrix.Translation(((i-1)*w,0,0))@Matrix.Rotation(ang*pi/180,4,'Z')@Matrix.Translation(-p)
        ob.hide_render=True
        render(sc,path)
        for obj in list(sc.objects):
            if obj.type=='MESH' and obj!=o:bpy.data.objects.remove(obj,do_unlink=True)
def clearance(o):
    mesh=o.data
    mesh.calc_loop_triangles()
    tris=[list(t.vertices) for t in mesh.loop_triangles]
    P=np.array([v.co[:] for v in mesh.vertices])*1000
    tree=BVHTree.FromPolygons(P,tris,all_triangles=True)
    pairs=[]
    links=[set() for _ in P]
    for T in tris:
        for k in T:links[k].update(T)
    for i,v in enumerate(mesh.vertices):
        for p,n,f,d in tree.find_nearest_range(Vector(P[i]),4.):
            if not links[i].intersection(tris[f]):
                pairs.append((round(d,2),i,np.rint(P[i]).astype(int).tolist(),f,round(v.normal.dot(n),2)))
    print('close',len(pairs),sorted(pairs)[:20])
    from collections import Counter
    print('influences',Counter(len(v.groups) for v in mesh.vertices))
def studio(sc):
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.72,.775,.78,1)
    sc.cycles.samples=8
    sc.cycles.use_denoising=False
    sc.render.image_settings.file_format='PNG'
def distances():
    sc,rig,o=load(package.delivery)
    flat(o)
    cam=setup(sc,872,914,1)
    studio(sc)
    cam.data.type='PERSP';cam.data.lens=43
    for name,a,f,loc,look in [('near','glad',1,(.24,-2,1.10),(0,0,.735)),('far','ready',4,(-.32,3.,1.37),(0,0,.70))]:
        activate(sc,rig,a,f)
        cam.location=loc
        cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler()
        render(sc,name)
    array(sc,o,[-90,-49,142,210],'sides',w=457,h=700)
def sheet():
    sc,rig,o=load(package.delivery)
    flat(o)
    W=1600; H=1090; unit=420
    cam=setup(sc,W*2,H*2,W/unit)
    studio(sc)
    sc.render.film_transparent=True
    sc.render.image_settings.color_mode='RGBA'
    cam.location.z=0
    shadows=[]
    def place(name,f,angle,tilt,u,bottom,scale,limit=385):
        ob=freeze(sc,o,rig,name,f,angle,tilt)
        xyz=np.array([v.co[:] for v in ob.data.vertices])
        low,high=xyz.min(0),xyz.max(0)
        scale=min(scale,limit/(high[0]-low[0]))
        center=(low[0]+high[0])/2
        ob.scale[:]=[scale/unit]*3
        ob.location=((u-W/2-scale*center)/unit,0,(H/2-bottom-scale*low[2])/unit)
        for side in (-1,1):
            # estimate the contact ellipse from each sole
            p0=np.array([v.co[:] for v in o.data.vertices])
            points=xyz[(p0[:,2]<.043)&(p0[:,0]*side>0)]
            if not len(points):continue
            zmin=points[:,2].min()
            xx=points[:,0]
            shadows.append((u+scale*((xx.max()+xx.min())/2-center),bottom-(zmin-low[2])*scale, (.058+(xx.max()-xx.min())*.44)*scale,scale/440))
    for i,angle in enumerate((0,90,180,-36)):
        place(None,1,angle,4 if i==3 else 1.5,200+i*400,651,426)
    clips=[('ready',8,157,10),('throw',27,107,8),('throw',47,12,6),('glad',17,18,4),('cheer',11,14,4),('sad',32,-38,5)]
    for j,(act,f,a,t) in enumerate(clips):
        place(act,f,a,t,135+j*266,1045,216,252)
    o.hide_render=True
    render(sc,'tmp/proof')
    raw=bpy.data.images.load(os.path.abspath('tmp/proof.png'),check_existing=False)
    pixels=np.empty(W*H*16,'f')
    raw.pixels.foreach_get(pixels)
    pixels=pixels.reshape(H,2,W,2,4)
    alpha=pixels[...,3:4]
    pix=pixels[...,:3]
    rgb=pix  # 8-bit sRGB image buffer
    Y,X=np.indices((H,W),dtype='f');Y=H-1-Y
    ground=np.zeros((H,W,3),dtype='f')
    ground[:]=[229,232,229]
    ground+=((np.exp(-((Y-430)/475)**2)*12-9*((X-800)/930)**2)[...,None])
    ground[Y>700]=np.array([233,224,208])+np.exp(-((Y[Y>700]-920)/154)**2)[:,None]*9
    for x,y,w,S in shadows:
        d=((X-x)/w)**2
        height=((Y-y)/(11*S))**2
        contact=15*np.exp(-.52*d-.19*height)+42*np.exp(-1.1*d-height)+39*np.exp(-1.99*d-5*height)
        ground-=contact[...,None]*np.array([.83,.96,1.])
    ground=np.clip(ground,0,255)
    data=(rgb*alpha).mean((1,3))*255+ground*(1-alpha.mean((1,3)))
    save_image(data,'out/sheet.png')
def finish():
    sc,rig,o,m=model()
    painting(sc,rig,o,m)
    clearance(o)
    package.write(o)
    package.audit()
    if 'export' not in args:
        sheet()
        distances()
if __name__=='__main__':
    mode=next((x for x in args if x not in ('--','fast','detail')), 'build')
    {'build':finish, 'export':finish, 'sheet':sheet, 'ref':reference,
     'test':test,'review':review,'motion':motion,'stress':stress,
     'close':detail, 'audit':package.audit,'distances':distances}[mode]()
