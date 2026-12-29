# Orthographic unlit texture proofing, no lamps.
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='FLAT'
sc.display.shading.color_type='TEXTURE'
sc.display.shading.show_shadows=False
sc.display.shading.show_cavity=False
sc.display.shading.show_specular_highlight=False
sc.display.shading.show_object_outline=False
sc.display.shading.show_backface_culling=True
sc.display.render_aa='8'
sc.render.image_settings.file_format='PNG'
sc.render.film_transparent=True
sc.render.image_settings.color_mode='RGBA'
cd=bpy.data.cameras.new('Proof')
cam=bpy.data.objects.new('Proof',cd)
sc.collection.objects.link(cam);sc.camera=cam
cd.type='ORTHO';cd.clip_end=500
for objs in assets.values():
    for obj in objs:obj.hide_render=True

def view(name,angle=28,elev=21):
    # Positive angle shows the left end of the machine
    a,e=map(radians,[angle,elev])
    rot=Matrix.Rotation(e-pi/2,3,'X')@Matrix.Rotation(a,3,'Z')
    objs=assets[name]
    pts=[rot@v.co for o in objs for v in o.data.vertices]
    lo=V(np.min(pts,axis=0));hi=V(np.max(pts,axis=0))
    return objs,rot,(hi+lo)*.5,hi-lo
def proof(name,w,h,items):
    dup=[]
    for model,a,e,x,y,width,height in items:
        objs,rot,center,dims=view(model,a,e)
        s=min(width/dims.x,height/dims.y)
        for o in objs:
            q=bpy.data.objects.new('Proof '+model,o.data);sc.collection.objects.link(q)
            q.matrix_world=Matrix.Translation((V((x-w/2,h/2-y,0))-center*s))@rot.to_4x4()@Matrix.Scale(s,4)
            dup.append(q)
    cd.ortho_scale=max(w,h);cam.location=(0,0,3000);cd.clip_end=8000
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    sc.render.filepath=str(root/('tmp/'+name+'.png'))
    bpy.ops.render.render(write_still=True)
    for o in dup:bpy.data.objects.remove(o,do_unlink=True)

def grid(models,filename,w=620,h=350,angles=[(30,19),(-148,17)]):
    proof(filename,w*len(angles),h*len(models),
     [(m,a,e,w*(j+.5),h*(i+.5),w*.94,h*.915) for i,m in enumerate(models) for j,(a,e) in enumerate(angles)])
grid(list(assets)[:4],'test')
grid(['turbine','pump'],'mach',860,480)
grid(['tank','cable-drum'],'tnk',550,540)
grid(['switchgear','desk-control'],'elec',740,520,[(26,26),(-142,13)])
grid(['crane'],'hoist',840,810,[(21,9),(-136,18)])
if 'inspect' in args:
    for i,group in enumerate([list(limits)[:5],list(limits)[5:]]):
        grid(group,'study'+str(i),360,245,[(0,0),(90,0),(180,0),(-90,0),(58,44)])
