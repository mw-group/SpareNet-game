"""Snowball meadow • run from this folder with node blender.mjs make.py"""
from pathlib import Path
import sys, json
import bpy
from mathutils import Vector
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from terrain import sculpt, raster, CX,CY
from check import inspect
from paint import snow
from ice import pond, SPAN

OUT=ROOT/'out'
TMP=ROOT/'tmp'
OUT.mkdir(exist_ok=True)
TMP.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1.
scene.view_settings.view_transform='Standard'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.quality=97
scene.render.image_settings.file_format='JPEG'

def jpeg(name,rgb):
    path=TMP/(name+'.jpg')
    im=bpy.data.images.new(name,1024,1024,alpha=False)
    buf=np.empty((1024,1024,4),'f')
    buf[:,:,:3]=rgb/np.float32(255)
    buf[:,:,3]=1.
    im.pixels.foreach_set(buf.ravel())
    im.update()
    im.save_render(filepath=str(path),scene=scene)
    bpy.data.images.remove(im)
    im=bpy.data.images.load(str(path))
    im.name=name
    return im

def build(v,f,cat):
    a,b,c=v[f.T]
    fn=np.cross(b-a,c-a)
    n=np.zeros_like(v)
    for i in range(3):np.add.at(n,f[:,i],fn)
    n/=np.linalg.norm(n,axis=1)[:,None]
    snowmap=snow(v,f)
    names=['ground-a','ground-b','ground-c','ground-d','ice']
    objects=[]
    for i,name in enumerate(names):
        live,faces=np.unique(f[cat==i].ravel(),return_inverse=True)
        verts=v[live]
        if i==4:
            uv=(verts[:,:2]-np.array([CX,CY]))/SPAN+.5
            rgb=pond()
        else:
            y,x=divmod(i,2)
            uv=(verts[:,:2]/[20,14]+[1-x,1-y])*(1008./1024)+8./1024
            rgb=snowmap[1008*y:1008*y+1024,1008*x:1008*x+1024]
        im=jpeg(name,rgb)
        mat=bpy.data.materials.new(name)
        mat.use_backface_culling=True
        nodes=mat.node_tree.nodes
        bs=nodes.get('Principled BSDF')
        bs.inputs['Roughness'].default_value=1.
        albedo=nodes.new('ShaderNodeTexImage')
        albedo.image=im
        albedo.location=(-420,300)
        mat.node_tree.links.new(albedo.outputs[0],bs.inputs['Base Color'])
        nodes.active=albedo
        me=bpy.data.meshes.new(name)
        me.from_pydata(verts.tolist(),[],faces.reshape(-1,3).tolist())
        me.update()
        me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
        layer=me.uv_layers.new(name='Meadow')
        layer.data.foreach_set('uv',uv[faces].astype('f').ravel())
        me.normals_split_custom_set_from_vertices((n[live] if i<4 else np.tile([0.,0.,1.],(len(live),1))).tolist())
        me.materials.append(mat)
        obj=bpy.data.objects.new(name,me)
        scene.collection.objects.link(obj)
        obj.select_set(True)
        objects.append(obj)
    # The eight pixels of bleed on either side are aligned to JPEG blocks.
    # Check both texels sampled by the GPU's bilinear filter along each cut.
    tiles=[]
    for name in names[:4]:
        p=np.empty((1024,1024,4),'f')
        bpy.data.images[name].pixels.foreach_get(p.ravel())
        tiles.append(p)
    a,b,c,d=tiles
    for r,l in [(a[:,-9:-7],b[:,7:9]),(c[:,-9:-7],d[:,7:9]),(a[-9:-7],c[7:9]),(b[-9:-7],d[7:9])]:
        assert np.allclose(r,l,atol=1.01/255)
    print('Verified JPEG seams on all four shared edges')
    return objects

def export(v,f):
    heights=raster(v,f,np.linspace(-20,20,81),np.linspace(-14,14,57),extend_to_rim=True)[::-1]
    data=dict(step=.5,x0=-20,z0=-14,rows=np.round(heights.astype('d'),6).tolist())
    (OUT/'heights.json').write_text(json.dumps(data,allow_nan=False))
    path=OUT/'sp-field.glb'
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_image_format='AUTO',export_yup=True,
        export_texcoords=True,export_normals=True,export_tangents=False,export_materials='EXPORT',
        export_animations=False,export_skins=False,export_morph=False,export_cameras=False,export_lights=False,
        export_draco_mesh_compression_enable=False)
    return inspect(OUT)

def notes(count,slope):
    (OUT/'notes.md').write_text(f"""# Snowball Meadow

- {count:,} triangles in 5 shells. The four snow quarters meet along matching edges. The ice fills an opening in the snow. No underside.
- 5 embedded 1024 × 1024 JPEG base colour textures at quality 97, one UV island each.
- The highest point is 2.20 m. The ice sits at −0.86 m. The steepest triangle measures {slope:.2f}°.
- The 81 × 57 grid starts at (−20, −14) in exported X and Z. Columns advance along +X and rows along +Z. The 36 samples beyond the rounded corners use the nearest rim height.

I still lose some separation between the smallest toe marks when looking across the snow at a shallow angle.
""",encoding='utf-8')

def camera_rig():
    scene.render.engine='BLENDER_WORKBENCH'
    shade=scene.display.shading
    shade.light='FLAT'
    shade.color_type='TEXTURE'
    shade.show_object_outline=False
    shade.show_shadows=False
    shade.show_cavity=False
    shade.show_specular_highlight=False
    scene.display.render_aa='8'
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.film_transparent=True
    data=bpy.data.cameras.new('Review')
    cam=bpy.data.objects.new('Review',data)
    scene.collection.objects.link(cam)
    scene.camera=cam
    return cam

def render(cam,name,w,h,eye,aim=(0,0,.87),ortho=0,lens=31):
    cam.location=eye
    cam.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO' if ortho else 'PERSP'
    cam.data.ortho_scale=ortho if ortho else 40.
    cam.data.lens=lens
    cam.data.shift_x=cam.data.shift_y=0.
    if name.startswith('hero'):
        # Fit the whole mesh, with room for the rounded corners
        v=np.array([obj.matrix_world @ pt.co for obj in scene.objects if obj.type=='MESH' for pt in obj.data.vertices])
        inv=(v-np.array(eye))@np.asarray(cam.rotation_euler.to_matrix())
        xy=-inv[:,:2]/inv[:,2,None]
        width,height=np.ptp(xy,axis=0)
        scale=min((1-96/w)/width,(h-68)/w/height)
        cam.data.lens=36*scale
        cam.data.shift_x,cam.data.shift_y=(xy.min(0)+xy.max(0))*.5*scale
    cam.data.clip_end=260
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.filepath=str(TMP/(name+'.png'))
    bpy.ops.render.render(write_still=True)

def review():
    from proof import sheet
    cam=camera_rig()
    sheet(cam,render,OUT/'sheet.png',TMP)
    if 'alternates' in sys.argv:
        for i,eye in enumerate([(19,-65,40),(23,-62,35),(-28,-70,42),(16,-102,54)]):
            render(cam,'hero'+str(i),1080,506,eye)

    if 'review' not in sys.argv: return
    render(cam,'three' ,1340,810,(17,-56,36),ortho=48.4)
    render(cam,'front',960,400,(0,-60,27),ortho=43.)
    render(cam,'back',960,400,(0,60,27),ortho=43.)
    render(cam,'right',830,450,(68,0,24),ortho=31.)
    render(cam,'left',830,450,(-68,0,24),ortho=31.)
    render(cam,'map',1140,820,(0,0,55),ortho=41.4)
    render(cam,'crest',1140,640,(-6.35,-5.9,3.8),(-.5,.1,1.04))
    render(cam,'pool',1140,640,(7.12,-.64,3.72),(9.55,6.5,-.77),lens=27)
    render(cam,'trails',1140,640,(-9.6,-3.65,1.56),(-12.,.4,-.45),lens=26)
    render(cam,'descent',900,600,(1.6,-1.5,5.76),(-6.14,1.32,-1.36),lens=27)
    render(cam,'away',900,600,(12.3,-4.0,4.7),(6.6,.47,-.9),lens=27)
    render(cam,'up',900,600,(-7.4,-5.48,2.6),(-4.3,-1.55,.69),lens=24)
    render(cam,'sun',900,600,(-16.65,-1.75,5.0),(-10.37,1.86,-.91),lens=26)
if __name__=='__main__':
    v,f,c=sculpt()
    objects=build(v,f,c)
    slope=export(v,f)
    review()
    notes(len(f),slope)
