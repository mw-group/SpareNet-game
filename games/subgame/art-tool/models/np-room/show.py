import bpy
from mathutils import Vector,Matrix
from math import radians,sin,cos,pi,ceil
from pathlib import Path
scene=bpy.context.scene
def view(models,order,path,views=((27,18),(-151,15)),cols=2,cell=400,height=380,names=True,scale=1):
    scene.render.engine='BLENDER_WORKBENCH'
    scene.render.film_transparent=False
    scene.display.shading.light='FLAT'
    scene.display.shading.color_type='TEXTURE'
    scene.display.shading.show_shadows=False
    scene.display.shading.show_cavity=False
    scene.display.shading.show_object_outline=False
    scene.display.shading.show_specular_highlight=False
    scene.display.shading.background_type='WORLD'
    scene.world=bpy.data.worlds.new("Studio")
    scene.world.color=(.75,.70,.61)
    scene.display.render_aa='16'
    w=cell*cols*len(views)
    h=height*ceil(len(order)/cols)
    scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.filepath=str(Path(path).resolve())
    objects=[]
    def obj(name,data):
        o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);objects.append(o);return o
    cam=obj('Ortho',bpy.data.cameras.new('Ortho'))
    scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=max(w,h);cam.location=(w*.5,-h*.5,4000);cam.data.clip_end=8000
    ink=bpy.data.materials.new('Ink');ink.diffuse_color=(.14,.065,.035,1)
    for j,key in enumerate(order):
        x0=j%cols*cell*len(views);y0=-height*(j//cols)
        if names:
            txt=bpy.data.curves.new('Letter','FONT')
            txt.body='np-'+key;txt.size=24;txt.align_x='CENTER';txt.align_y='CENTER';txt.materials.append(ink)
            label=obj('Letter',txt)
            label.location=(x0+cell*len(views)*.5,y0-height+24,1)
        for i,(az,el) in enumerate(views):
            if key.startswith('bed') and names:el+=13
            az,el=radians(az),radians(el)
            rot=Matrix.Rotation(el-pi/2,4,'X')@Matrix.Rotation(-az,4,'Z')
            points=[rot@(v.co+o.location) for o in models[key] for v in o.data.vertices]
            lo,hi=[Vector(fun(v[k] for v in points) for k in range(3)) for fun in (min,max)]
            sz=hi-lo
            mag=min((cell-33)/sz.x,(height-(66 if names else 28))/sz.y)*scale
            center=Vector((x0+cell*(i+.5),y0-height/2+(17 if names else 0),0))
            xf=Matrix.Translation(center-(lo+hi)*mag*.5)@Matrix.Scale(mag,4)@rot
            for o in models[key]:
                dup=obj('Render',o.data)
                dup.matrix_world=xf@Matrix.Translation(o.location)
    bpy.ops.render.render(write_still=True)
    for ob in objects:bpy.data.objects.remove(ob,do_unlink=True)
