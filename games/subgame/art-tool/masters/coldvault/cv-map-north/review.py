"""Independent PBR round trip. This scene never goes back into the map."""
import bpy,os
from mathutils import Vector
def run(B,sc,lamp):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/cv-map-north.glb'))
    objects=[ob for ob in sc.objects if ob.type=='MESH']
    assert len(objects)==3
    print('round trip',[(ob.name,len(ob.data.polygons),len(ob.data.uv_layers),len(ob.data.color_attributes)) for ob in objects],flush=True)
    for m in {m for ob in objects for m in ob.data.materials}:
        tex=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
        assert len(tex)>=3
        assert all(tuple(n.image.size)==(2048,2048) for n in tex)
    cam=bpy.data.objects.new('review',bpy.data.cameras.new('review'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.clip_start=.023
    sc.cycles.samples=12;sc.cycles.max_bounces=2
    sc.cycles.use_denoising=True;sc.cycles.transparent_max_bounces=8
    sc.render.resolution_x=896;sc.render.resolution_y=504
    sc.render.image_settings.file_format='PNG'
    sc.view_settings.view_transform='AgX'
    sc.view_settings.exposure=1
    for p,r,w in [((-6.35,5.92,-19.44),(.75,1,.86),680),((-4.73,3.12,-15.72),(.68,.83,1),290),((-1.8,3.14,-20.6),(1,.46,.15),430),((-9.15,3.14,-20.6),(1,.46,.15),430),((17.5,2.85,-17.4),(.71,1,.84),340),((16,2.25,-13.84),(1,.7,.34),210),((17.46,2.74,-20.23),(.7,.89,1),310)]:
        lamp(p,'POINT',w,r,.34)
    views=[((-2.39,1.65,-17.63),(-4.32,2.57,-21.37),24),((16.52,1.65,-16.24),(15.49,1.76,-17.5),20)]
    for i,(pos,at,focal) in enumerate(views):
        cam.location=B(pos);cam.rotation_euler=(Vector(B(at))-Vector(B(pos))).to_track_quat('-Z','Y').to_euler();cam.data.lens=focal
        sc.render.filepath=os.path.abspath('tmp/pbr%02d.png'%i)
        bpy.ops.render.render(write_still=True)
