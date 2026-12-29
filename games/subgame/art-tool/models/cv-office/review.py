scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=8
scene.cycles.use_denoising=False
scene.cycles.max_bounces=0
scene.render.film_transparent=True
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='Standard'
scene.render.filter_size=1.1
camdata=bpy.data.cameras.new("Review")
cam=bpy.data.objects.new("Review",camdata)
scene.collection.objects.link(cam);scene.camera=cam
def shoot(obj,az,el,suffix,w=880,h=880,distance=0):
    a,e=math.radians(az),math.radians(el)
    eye=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    rot=eye.to_track_quat('Z','Y')
    cam.rotation_euler=rot.to_euler()
    camdata.type='ORTHO' if not distance else 'PERSP'
    camdata.lens=32
    rel=np.array([tuple(rot.inverted()@v.co) for v in obj.data.vertices])
    s=rel.max(0)-rel.min(0)
    cen=(rel.max(0)+rel.min(0))/2
    cam.location=rot@Vector(cen)+eye*(distance or 6)
    camdata.ortho_scale=max(s[0]/w,s[1]/h)*max(w,h)*1.08
    if suffix in ('a','b'):
        # Ground contact projection for the neutral presentation mat, separate from the unlit object.
        ground=[]
        for f in obj.data.polygons:
            points=[obj.data.vertices[k].co for k in f.vertices]
            if min(v.z for v in points)>.085:continue
            proj=[]
            for v in points:
                xx,yy,_=rot.inverted()@Vector((v.x,v.y,0))
                proj.append((w/2+(xx-cen[0])*w/camdata.ortho_scale,h/2-(yy-cen[1])*h/camdata.ortho_scale))
            ground.append((max(v.z for v in points),proj))
        json.dump(ground,open('tmp/'+obj.name+'_'+suffix+'.json','w'))
    scene.cycles.samples=8 if suffix in ('a','b') else 3
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=str(root/'tmp'/(obj.name+'_'+suffix+'.png'))
    bpy.ops.render.render(write_still=True)
for name,obj in models.items():
    obj.hide_render=False
    a,e={'desk':(29,20),'desk-down':(149,27),'bench-lab':(26,29),'cabinet':(37,23),'board':(18,9),'chair':(32,19),'plant-dead':(24,13),'extinguisher':(24,10),'screen':(24,14)}.get(name,(25,12))
    shoot(obj,a,e,'a')
    shoot(obj,a-175,e+5,'b')
    if 'check' in args:
        for i,ang in enumerate([0,90,180,270]):shoot(obj,ang,0,str(i),420,420)
        shoot(obj,18,6,'far',350,350,6)
    obj.hide_render=True
if len(todo)==12:host('layout.py')
