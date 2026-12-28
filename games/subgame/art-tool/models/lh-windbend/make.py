"""Rebuild with node blender.mjs make.py from this folder.
Optional passes after -- are ref, poses, quick, anim or check.
The original rig and source painting remain external build inputs.
"""
import os,sys,math,bpy,numpy as np
from mathutils import Vector,Matrix
from math import sin,cos,radians
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
sys.path.insert(0,base)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
ref='refs/rider-haru.glb'
dest='out/lh-windbend.glb'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global sc
    sc=bpy.context.scene
    sc.render.fps=30
def load(path):
    reset()
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path),bone_heuristic='BLENDER',guess_original_bind_pose=False)
    global rig
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
def camera():
    global cam
    c=bpy.data.cameras.new('Proof')
    cam=bpy.data.objects.new('Proof',c)
    sc.collection.objects.link(cam)
    sc.camera=cam
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT'
    sh.color_type='VERTEX' if 'ref' in args else 'TEXTURE'
    sh.show_specular_highlight=False
    sh.show_object_outline=False
    sh.show_cavity=False
    sh.show_shadows=False
    sc.display.render_aa='8'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.image_settings.color_depth='8'
def view(angle=0,elev=0,w=500,h=500,scale=2.5,center=(0,0,1.05),dist=0):
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    a,e=radians(angle),radians(elev)
    dr=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    cam.location=Vector(center)+dr*(dist or 10)
    cam.rotation_euler=(-dr).to_track_quat('-Z','Y').to_euler()
    if elev==90:cam.rotation_euler=(0,0,0)
    if dist:
        cam.data.type='PERSP'
        cam.data.lens=36*dist/scale
    else:
        cam.data.type='ORTHO'
        cam.data.ortho_scale=scale
    sc.render.filepath=base+'/tmp/render.png'
    bpy.ops.render.render(write_still=True)
    return readimg('tmp/render.png')
def readimg(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    px=np.empty(im.size[0]*im.size[1]*4,'f')
    im.pixels.foreach_get(px)
    out=px.reshape(im.size[1],im.size[0],4)[::-1].copy()
    bpy.data.images.remove(im)
    return out
def saveimg(path,data,fmt='PNG'):
    h,w=data.shape[:2]
    im=bpy.data.images.new('Sheet',width=w,height=h,alpha=False)
    im.file_format=fmt
    im.filepath_raw=os.path.abspath(path)
    if data.shape[2]==3: data=np.dstack((data,np.ones((h,w),'f')))
    im.pixels.foreach_set(np.ascontiguousarray(data[::-1],dtype='f').ravel())
    im.save(quality=98)
    bpy.data.images.remove(im)
def over(a,bg=(.82,.86,.89)):
    return a[:,:,:3]*a[:,:,3:]+np.array(bg)*(1-a[:,:,3:])
def refview():
    load(ref)
    for o in sc.objects:
        if o.type=='MESH':
            print(o.name, np.round(o.bound_box[:],3),o.data.color_attributes.keys())
    for b in rig.data.bones: print(b.name,np.round(b.head_local,4),np.round(b.tail_local,4))
    for a in bpy.data.actions: print(a.name,a.frame_range[:])
    camera()
    views=[over(view(a,e,480,480,2.45)) for a,e in [(0,0),(90,0),(180,0),(-90,0),(45,14),(-140,17)]]
    saveimg('tmp/reference.png',np.vstack([np.hstack(views[i:i+3]) for i in (0,3)]))
if 'ref' in args: refview()
def pose(name,t):
    rig.data.pose_position='POSE'
    ad=rig.animation_data
    ad.use_nla=False
    ad.action=None
    for b in rig.pose.bones: b.matrix_basis=Matrix.Identity(4)
    act=bpy.data.actions[name]
    ad.action=act
    if act.slots: ad.action_slot=act.slots[0]
    start,end=act.frame_range
    frame=start+(end-start)*t
    sc.frame_set(int(frame),subframe=frame-int(frame))
    bpy.context.view_layer.update()
moments=[('wait',0),('lean',0),('air',0),('stunt',.5),('cheer',.5),('fall',.6)]
def bounds():
    dg=bpy.context.evaluated_depsgraph_get()
    return np.vstack([[o.matrix_world@v.co for v in o.evaluated_get(dg).data.vertices] for o in sc.objects if o.type=='MESH' and o.name.startswith('frame')])
def actions():
    load(ref)
    camera()
    sc.display.shading.color_type='VERTEX'
    views=[]
    for name,t in moments:
        pose(name,t)
        verts=bounds()
        print(name,verts.min(axis=0),verts.max(axis=0))
        for b in rig.pose.bones: print(b.name,np.round(b.head,3))
        center=(verts.min(axis=0)+verts.max(axis=0))*.5
        views.append(over(view(86,6,420,420,3.1,center)))
    saveimg('tmp/motions.png',np.vstack([np.hstack(views[i:i+3]) for i in (0,3)]))
if 'poses' in args: actions()
def build():
    import surface as g,paint
    load(ref)
    for o in list(sc.objects):
        if o.name.startswith('frame'):bpy.data.objects.remove(o,do_unlink=True)
    for m in list(bpy.data.materials):bpy.data.materials.remove(m,do_unlink=True)
    g.rider()
    g.bike()
    shells=g.orient()
    if "quick" not in args or "fit" in args:
        import fit_skin
        fit_skin.fit(rig,pose)
    g.check()
    layout=g.atlas()
    if "quick" not in args or "check" in args:
        import diagnostics
        diagnostics.inspect(shells,layout)
        diagnostics.charts(layout)
    tex=paint.bake(layout,readimg('portrait.png'),1 if 'quick' in args else 2)
    saveimg('tmp/livery.jpg',tex,'JPEG')
    obs=g.build_objects(layout,[rig,bpy.data.images.load(base+'/tmp/livery.jpg')])
    if "debug" in args:
        import diagnostics
        diagnostics.detail(sc,rig,pose,bpy)
        return
    camera()
    if 'quick' in args:
        vs=[over(view(a,e,570,490,2.32)) for a,e in [(0,1),(90,0),(180,6),(-90,0),(-39,10),(143,17)]]
        saveimg('tmp/proof.png',np.vstack([np.hstack(vs[:3]),np.hstack(vs[3:])]))
        vs=[over(view(a,e,480,480,.65,(0,-.15,1.49))) for a,e in [(0,0),(55,4),(145,11)]]
        saveimg('tmp/detail.png',np.hstack(vs))
    else:finish(obs,shells)
def finish(obs,shells):
    import package_glb as pack
    pack.export(obs,ref,dest)
    result=pack.verify(ref,dest,shells)
    print('VERIFY',result)
    if "check" in args:
        import diagnostics
        diagnostics.animation_check(sc,rig,bounds,pose,bpy,shells)
        return
    load(dest)
    camera()
    for o in sc.objects:
        if o.type=='MESH' and o.name.startswith('frame'):
            m=o.data.materials[0]
            m.node_tree.nodes.active=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
    if 'anim' in args:
        tests=[('wait',0,112),('lean',0,153),('air',0,72),('stunt',.51,90),('cheer',.35,12),('fall',.33,137),('stunt',.43,167),('wait',.8,200),('lean',.5,179)]
        vs=[]
        for name,t,a in tests:
            pose(name,t)
            verts=bounds()
            center=(verts.min(axis=0)+verts.max(axis=0))*.5
            vs.append(over(view(a,10,512,408,2.85 if name=='fall' else 2.45,center)))
        saveimg('tmp/anim.png',np.vstack([np.hstack(vs[i:i+3]) for i in (0,3,6)]))
        pose('lean',.5)
        saveimg('tmp/chase.png',np.hstack([over(view(a,12,520,520,dist*.93,(0,.0,1.04),dist)) for a,dist in [(180,3),(194,4),(167,5)]]))
    else:sheet(result,shells)
def shot(a,e,w,h,f=1.,scale=0):
    verts=bounds()
    r=math.radians(a);t=math.radians(e)
    Q=np.array([[cos(r),sin(r),0],[-sin(t)*sin(r),sin(t)*cos(r),cos(t)],[cos(t)*sin(r),-cos(t)*cos(r),sin(t)]])
    box=verts@Q.T
    aim=(box.min(axis=0)+box.max(axis=0))*.5@Q
    if not scale:
        ext=np.ptp(box,axis=0)
        scale=max(ext[0]/w,ext[1]/h)*max(w,h)/f
    im=view(a,e,w*2,h*2,scale,aim)
    return im.reshape(h,2,w,2,4).mean((1,3))

def labels(page,items):
    h,w=page.shape[:2]
    reset()
    camera()
    sc.display.shading.color_type='OBJECT'
    for string,x,y,size,color,align,space,shear in items:
        data=bpy.data.curves.new('letter','FONT')
        data.body=string
        data.size=size
        data.align_x=align
        data.space_character=space
        data.shear=shear
        o=bpy.data.objects.new('type',data)
        sc.collection.objects.link(o)
        o.location=(x,h-y,0)
        o.color=tuple(((np.array(color)/255.)**2.22).tolist())+(1,)
    im=view(0,90,w*2,h*2,w,(w/2,h/2,0))
    return over(im,page.repeat(2,0).repeat(2,1)).reshape(h,2,w,2,3).mean((1,3))
def sheet(result,shells):
    cnt,bones,models,lines=result
    width=1600;height=1216
    ink=(21,37,74);muted=(63,88,127);cobalt=(15,83,218)
    items=[]
    def label(s,x,y,size=18,c=muted,align='CENTER',space=1.24,shear=0.):
        items.append((s,x,y,size,c,align,space,shear))
    y,x=np.ogrid[0:height,0:width]
    page=np.broadcast_to(np.array([245.,247.,250.]),(height,width,3)).copy()
    page[:544]=np.linspace((255,255,254),(231,237,245),544)[:,None,:]
    page[544:546]=[197,210,224]
    page[876:878,40:-40]=[213,222,233]
    for x0 in (535,1065):page[578:1180,x0:x0+1]=[214,224,234]
    page[77:79,40:1560]=[199,211,226]
    for dx,col in [(0,[255,190,11]),(17,[14,90,228]),(34,[14,90,228])]:
        page[(abs(x-47-dx+(y-44)*.32)<6)&(y>=27)&(y<59)]=col
    label('HARU',102,59,47,ink,'LEFT',1.05,.16)
    label('WINDBEND',260,59,47,cobalt,'LEFT',1.05,.16)
    label('RIDER   /   01',1558,54,21,muted,'RIGHT',1.23)
    page/=255.
    for name,x0,w,a,e in [('FRONT',12,280,0,0),('PROFILE',300,530,90,0),('REAR',837,280,180,0),('THREE QUARTER',1128,460,-42,10)]:
        h=395
        im=shot(a,e,w,h,.946)
        page[95:95+h,x0:x0+w]=over(im,page[95:95+h,x0:x0+w])
        label(name,x0+w//2,516,17)
    shots=[('wait',.09,-56,9),('lean',.06,139,21),('air',.0,71,10),('stunt',.51,72,9),('fall',.48,-22,5),('cheer',.58,-25,9)]
    for i,(name,t,a,e) in enumerate(shots):
        pose(name,t)
        x0=24+530*(i%3);y0=560+331*(i//3)
        w=492;h=266
        im=shot(a,e,w,h,.953)
        page[y0:y0+h,x0:x0+w]=over(im,page[y0:y0+h,x0:x0+w])
        label(name.upper(),x0+w//2,y0+298,18,cobalt)
    page=labels(page,items)
    saveimg('out/sheet.png',page)
    text=f"""# Haru / Windbend

{cnt:,} triangles, one 1024 × 1024 JPEG base color, 11 px between UV charts. {len(shells)} loose shells after welding UV and material boundaries, including one continuous rider and {len(shells)-1} mechanical parts. The wheels are separate game assets. The model bounds match the source on all axes, from 0.291016 to 1.752441 m above the origin in the bind pose.

## GLB comparison

Read `refs/rider-haru.glb` and `out/lh-windbend.glb` after export. Mesh names match ({', '.join(models)}), as do the materials used by them (solid, lit_shine). All {len(bones)} joints, their hierarchy, rest transforms and inverse bind matrices match.

{', '.join(bones)}

All six action names, channels, interpolation modes, sample times and values match. Times below are in seconds. The span excludes any leading offset.

| Motion | Reference keys | Export keys | Span in both |
| --- | ---: | ---: | ---: |
"""+"\n".join(lines)+"""

## Limitations

Painted finger separations share a curled glove silhouette. Hand and foot contact shifts in the source motions. There is some clipping at the tank in deep leans and pinching around the hips during the stunt and crash.

Run `node blender.mjs make.py` from the project folder to rebuild.
"""
    open('out/notes.md','w').write(text)
if not any(x in args for x in ['ref','poses']): build()
