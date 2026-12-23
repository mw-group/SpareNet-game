import bpy,numpy as np,os,math
from mathutils import Vector
def weights(obj):
    for v in obj.data.vertices:
        pairs=[(g.group,g.weight) for g in v.groups]
        for i,_ in pairs:obj.vertex_groups[i].remove([v.index])
        chosen=sorted([(i,w) for i,w in pairs if w>.003],key=lambda p:-p[1])[:4]
        total=sum(w for i,w in chosen)
        assert total
        for i,w in chosen:obj.vertex_groups[i].add([v.index],w/total,'REPLACE')
def bind(obj,arm):
    weights(obj)
    obj.parent=arm
    obj.modifiers.new('hero','ARMATURE').object=arm

def action(arm,name,frame):
    sc=bpy.context.scene
    if name:
        arm.data.pose_position='POSE'
        a=bpy.data.actions[name]
        arm.animation_data.action=a
        arm.animation_data.action_slot=a.slots[0]
        sc.frame_set(frame)
    else:
        arm.data.pose_position='REST'
        sc.frame_set(1)
    bpy.context.view_layer.update()

def export(obj,arm,prop,path):
    action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in [obj,arm,prop]:o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    prop.hide_render=False
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(path),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=2,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='MATERIAL',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    action(arm,None,1)

def pose_test(body,arm,prop,savepic):
    sc=bpy.context.scene
    prop.hide_render=False
    cam=bpy.data.objects.new('pose checks',bpy.data.cameras.new('pose checks'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.render_aa='8'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=False;sh.show_specular_highlight=False
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    w=368;h=384
    sc.render.resolution_x=w;sc.render.resolution_y=h
    pixels=[]
    for name,frames,angles in [('idle',[1,37,57,70],[0,-45,110,180]),('run',[1,5,9,13],[-48,-93,130,30]),('cut2',[1,5,8,11],[20,-20,-57,70]),('glide',[1,16,25,38],[0,75,155,-145]),('climb',[1,8,15,20],[156,90,18,-139])]:
        row=[]
        for frame,a in zip(frames,angles):
            action(arm,name,frame)
            ang=math.radians(a)
            ray=Vector((math.sin(ang),-math.cos(ang),.24)).normalized()
            rot=(-ray).to_track_quat('-Z','Y')
            deps=bpy.context.evaluated_depsgraph_get()
            p=np.array([(rot.inverted()@v.co)[:] for v in body.evaluated_get(deps).data.vertices])
            mid=rot@Vector((p.min(0)+p.max(0))/2)
            cam.location=mid+ray*5
            cam.rotation_euler=rot.to_euler()
            cam.data.ortho_scale=max(np.ptp(p[:,0])*h/w,np.ptp(p[:,1]))*1.12
            sc.render.filepath=os.path.abspath('tmp/view.png')
            bpy.ops.render.render(write_still=True)
            im=bpy.data.images.load(sc.render.filepath,check_existing=False)
            p=np.array(im.pixels[:],dtype='f').reshape(h,w,4)
            p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.82,.85,.86])*(1-p[:,:,3:])
            p[:,:,3]=1
            row.append(p);bpy.data.images.remove(im)
        pixels.append(np.concatenate(row,axis=1))
    savepic(np.concatenate(pixels[::-1],axis=0),'tmp/poses.png')
    bpy.data.objects.remove(cam,do_unlink=True)
    action(arm,None,1)

def feather(obj,arm):
    # Diffuse skinning on the actual sculpted surface. Small edges and nodes
    # far from a joint's pivot need a lower permissible change in weight.
    m=obj.data
    groups=obj.vertex_groups
    n=len(groups)
    pos=np.array([v.co[:] for v in m.vertices])
    mat=np.zeros((len(pos),n))
    for v in m.vertices:
        for g in v.groups:mat[v.index,g.group]=g.weight
    edges=np.array([e.vertices[:] for e in m.edges])
    a,b=edges.T
    length=np.linalg.norm(pos[b]-pos[a],axis=1)
    d=1/(length+.004)**1.4
    sum_w=np.bincount(a,d,minlength=len(pos))+np.bincount(b,d,minlength=len(pos))
    def fade(r,lo,hi):
        f=np.clip((r-lo)/(hi-lo),0,1)
        return f*f*(3-2*f)
    x,y,z=pos.T
    h=np.abs(x)
    shoulder=fade(z,.831,.912)*fade(z,1.19,1.084)*fade(h,.063,.155)*fade(h,.35,.24)
    groin=fade(z,.377,.52)*fade(z,.73,.592)*fade(h,.31,.16)
    knees=fade(abs(z-.367),.124,.046)*fade(h,.25,.182)
    elbow=fade(abs(z-.845),.145,.044)*fade(h,.163,.242)*fade(h,.423,.344)
    factor=np.maximum.reduce([shoulder,elbow*.64,knees*.64,groin*.86,.21*np.ones_like(z)])
    # Keep the cape, jaws and wrist ends out of the shoulder smoothing region.
    static=np.zeros(len(pos),bool)
    for group in ['cape','hem','tip','head','handR','handL']:
        static|=mat[:,groups[group].index]>.45
    factor[static]=0
    delta=np.zeros_like(mat)
    for j in range(7):
        delta.fill(0)
        off=(mat[b]-mat[a])*d[:,None]
        np.add.at(delta,a,off)
        np.add.at(delta,b,-off)
        mat+=delta*(factor*.72/sum_w)[:,None]
    # Restrict abrupt transitions across very short edges around the armholes.
    for _ in range(9):
        delta.fill(0)
        diff=mat[b]-mat[a]
        jump=np.max(abs(diff),axis=1)
        r=np.maximum(shoulder,groin*.83)
        strength=np.maximum(r[a],r[b])
        amt=.39*strength*np.maximum(0,1-length*(5.9+.85*(1-strength))/(jump+.00001))
        np.add.at(delta,a,diff*amt[:,None])
        np.add.at(delta,b,-diff*amt[:,None])
        mat+=delta
    for v in m.vertices:
        w=mat[v.index]
        for i in [g.group for g in v.groups]:groups[i].remove([v.index])
        for i in np.argsort(-w)[:4]:
            if w[i]>.0025:groups[int(i)].add([v.index],w[i],'REPLACE')

def trial(body,arm,prop,savepic):
    sc=bpy.context.scene
    prop.hide_render=False
    cam=bpy.data.objects.new('choices',bpy.data.cameras.new('choices'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.render_aa='5'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=False;sh.show_specular_highlight=False
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    w=275;h=290
    sc.render.resolution_x=w;sc.render.resolution_y=h
    pixels=[]
    for name,frames,angles,e in [('run',[2,3,4,5,6,7],[-64,-45,-53,-67,-45,-39],.125),
                    ('run',[7,9,11,12,13,15],[129,99,126,105,120,138],.2),
                    ('glide',[15]*6,[-72,-48,-113,44,64,107],.28),
                    ('glide',[35]*6,[-126,-150,-134,135,158,-20],.82),
                    ('climb',[2,6,10,13,15,18],[192,117,135,15,44,-139],.14)]:
        row=[]
        for frame,a in zip(frames,angles):
            action(arm,name,frame)
            ang=math.radians(a)
            ray=Vector((math.sin(ang),-math.cos(ang),e)).normalized()
            rot=(-ray).to_track_quat('-Z','Y')
            deps=bpy.context.evaluated_depsgraph_get()
            p=np.array([(rot.inverted()@v.co)[:] for ob in (body,prop) for v in ob.evaluated_get(deps).data.vertices])
            mid=rot@Vector((p.min(0)+p.max(0))/2)
            cam.location=mid+ray*5
            cam.rotation_euler=rot.to_euler()
            cam.data.ortho_scale=max(np.ptp(p[:,0])*h/w,np.ptp(p[:,1]))*1.07
            sc.render.filepath=os.path.abspath('tmp/view.png')
            bpy.ops.render.render(write_still=True)
            im=bpy.data.images.load(sc.render.filepath,check_existing=False)
            p=np.array(im.pixels[:],dtype='f').reshape(h,w,4)
            p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.74,.78,.78])*(1-p[:,:,3:])
            p[:,:,3]=1
            row.append(p);bpy.data.images.remove(im)
        pixels.append(np.concatenate(row,axis=1))
    savepic(np.concatenate(pixels[::-1],axis=0),'tmp/choice.png')
    bpy.data.objects.remove(cam,do_unlink=True)
    action(arm,None,1)

def distances(near,far,arm,prop,savepic):
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.render_aa='16'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_cavity=False;sh.show_specular_highlight=False
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    cam=bpy.data.objects.new('walkabout',bpy.data.cameras.new('walkabout'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='PERSP';cam.data.angle=math.radians(55)
    w=354;h=576
    sc.render.resolution_x=w;sc.render.resolution_y=h
    row=[]
    prop.hide_render=True
    for actor,dist,angle,tilt,name,frame in [(near,2,7,.018,'idle',47),(near,4,176,.23,'walk',1),(near,6,145,.38,'run',15),(far,6,145,.38,'run',15),(far,6,190,.27,'idle',60)]:
        action(arm,name,frame)
        near.hide_render=actor!=near;far.hide_render=actor!=far
        a=math.radians(angle)
        mid=Vector((0,0,1.01))
        cam.location=mid+Vector((math.sin(a),-math.cos(a),tilt)).normalized()*dist
        cam.rotation_euler=(mid-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.abspath('tmp/view.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        p=np.array(im.pixels[:],dtype='f').reshape(h,w,4)
        p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.73,.795,.65])*(1-p[:,:,3:])
        p[:,:,3]=1
        row.append(p);bpy.data.images.remove(im)
    savepic(np.concatenate(row,axis=1),'tmp/distances.png')
    bpy.data.objects.remove(cam,do_unlink=True)
    action(arm,None,1)
