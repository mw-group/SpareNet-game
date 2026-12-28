"""Rebuild from here with node blender.mjs make.py"""
import sys,os,bpy
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
import numpy as np
from mathutils.bvhtree import BVHTree
import forms,audit
from presentation import proof
args=[s for s in sys.argv[sys.argv.index('--')+1:] if s!='--']
out=Path('out')
out.mkdir(exist_ok=True)
Path('tmp').mkdir(exist_ok=True)
def bake():
    import paint
    rgb=paint.atlas()
    s=bpy.context.scene
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=99
    s.render.image_settings.color_mode='RGB'
    im=bpy.data.images.new('Postal',width=1024,height=1024,alpha=False,float_buffer=True)
    im.colorspace_settings.name='Linear Rec.709'
    c=np.ones((1024,1024,4),dtype='f')
    z=rgb[::-1]/255
    c[:,:,:3]=np.where(z<.04045,z/12.92,((z+.055)/1.055)**2.4)
    im.pixels.foreach_set(c.ravel()); im.update()
    im.save_render(str(root/'tmp/postal.jpg'),scene=s)
    bpy.data.images.remove(im)
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not ('fast' in args and Path('tmp/postal.jpg').is_file()):bake()
    img=bpy.data.images.load(str(root/'tmp/postal.jpg'))
    materials=[]
    for name in ['solid','lit_shine']:
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        tree=mat.node_tree
        node=tree.nodes.new('ShaderNodeTexImage')
        node.image=img
        bsdf=tree.nodes.get('Principled BSDF')
        tree.links.new(node.outputs['Color'],bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value=.75
        materials.append(mat)
    return materials
def build(name,skin,materials):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for me in list(bpy.data.meshes):bpy.data.meshes.remove(me)
    skin.orient()
    print(name,skin.tris(),'triangles')
    ff=[]
    for i,oname in enumerate(('hard','hard-light')):
        me=bpy.data.meshes.new(['hard','hard.001'][i])
        ob=bpy.data.objects.new(oname,me)
        bpy.context.collection.objects.link(ob)
        data=[(vs,st) for vs,st,ix in skin.f if i==ix]
        used=sorted({q for vs,st in data for q in vs}); local={q:j for j,q in enumerate(used)}
        me.from_pydata([skin.v[q] for q in used],[],[[local[q] for q in vs] for vs,st in data])
        layer=me.uv_layers.new(name='Post')
        layer.uv.foreach_set('vector',np.array([st for vs,st in data for st in st],dtype='f').ravel())
        me.materials.append(materials[i])
        for poly in me.polygons:poly.use_smooth=True
        assert not me.validate()
        me.update()
        me.calc_loop_triangles()
        for tri in me.loop_triangles:ff.append([used[a] for a in tri.vertices])
        if any(t.area<1e-8 for t in me.loop_triangles):raise ValueError('degenerate triangle')
    b=BVHTree.FromPolygons(skin.v,ff,all_triangles=True)
    hits=[(ff[i],ff[j]) for i,j in b.overlap(b) if i<j and not set(ff[i]).intersection(ff[j])]
    if hits:raise ValueError(('self collision',name,len(hits),hits[:12]))
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(root/out/(name+'.glb')),export_format='GLB', export_yup=True,export_apply=True,
        export_texcoords=True,export_normals=True,export_materials='EXPORT',export_image_format='AUTO',export_jpeg_quality=99,
        export_cameras=False,export_lights=False,export_animations=False,export_extras=False,export_draco_mesh_compression_enable=False)
    audit.coalesce(out/(name+'.glb'))

def main():
    if 'distance' in args:
        from presentation import distance_check
        distance_check(root)
        return
    if 'sheet' in args:
        proof(root,1 if 'preview' in args else 2)
        return
    mats=setup()
    for kind in ('home','parcel','door'):
        for k,c in enumerate('abc'):
            m=forms.door(k) if kind=='door' else forms.gift(k,kind=='home')
            build(kind+'-'+c,m,mats)
    if 'models' not in args:
        proof(root)
    audit.write()

if __name__=='__main__':main()
