import os,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
for folder in ('tmp','out'):Path(folder).mkdir(exist_ok=True)
sys.path.insert(0,os.getcwd())
import bpy, numpy as np
from mathutils import Vector
from readmesh import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
def obj(n,v,t,mat):
    m=bpy.data.meshes.new(n)
    m.from_pydata(v,[],t)
    m.update()
    ob=bpy.data.objects.new(n,m)
    S.collection.objects.link(ob)
    m.materials.append(mat)
    return ob
def matnodes(n):
    m=bpy.data.materials.new(n);m.use_nodes=True
    nodes=m.node_tree.nodes;nodes.clear()
    add=nodes.new;link=m.node_tree.links.new
    out=add('ShaderNodeOutputMaterial');e=add('ShaderNodeEmission')
    link(e.outputs[0],out.inputs[0])
    return m,add,link,e
def camera(w,h,bg=(.79,.83,.86)):
    S.world=bpy.data.worlds.new('Studio')
    S.world.color=bg
    bpy.ops.object.camera_add(location=(0,0,150))
    S.camera=bpy.context.object
    S.camera.data.type='ORTHO';S.camera.data.ortho_scale=max(w,h)
    S.camera.data.clip_end=1000
    S.render.engine='CYCLES';S.cycles.samples=3;S.cycles.use_denoising=False;S.cycles.max_bounces=0
    S.view_settings.view_transform='Standard';S.render.resolution_percentage=100
    S.render.resolution_x=w;S.render.resolution_y=h
    S.render.image_settings.file_format='PNG'
def arrange(v,view,center,w,h):
    z=Vector(view).normalized();x=Vector((z.z,0,-z.x)).normalized();y=z.cross(x)
    a=v@np.array([x,y,z]).T
    a-=.5*(a.min(0)+a.max(0))
    a*=min(w/np.ptp(a[:,0]),h/np.ptp(a[:,1]))
    return a+[*center,0]
def render(path):
    S.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
def original():
    m,add,l,e=matnodes('ref');a=add('ShaderNodeVertexColor');a.layer_name='vc'
    l(a.outputs[0],e.inputs[0])
    camera(1600,1380);S.camera.location.z=500
    for i,n in enumerate(names):
        v,t,c=ref(n)
        for j,view in enumerate([(.85,.71,1),(-1.5,1.9,-.7)]):
            p=arrange(v,view,(-600+400*(i%2*2+j),575-230*(i//2)),375,212)
            o=obj(n,p,t,m)
            cl=o.data.color_attributes.new(name='vc',type='FLOAT_COLOR',domain='POINT')
            cl.data.foreach_set('color',np.column_stack((c[:,:3],np.ones(len(c)))).astype('f').ravel())
    render('tmp/ref.png')
if 'refs' in args: original()
from studio import atlas,export
def gallery(group,views,filename='tmp/check.png',w=410,h=310):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global S
    S=bpy.context.scene
    m,add,l,e=matnodes('Enamel')
    tex=add('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(os.path.abspath('tmp/Enamel.jpg'))
    l(tex.outputs[0],e.inputs[0])
    camera(w*len(views),h*len(group));S.camera.location.z=3600;S.camera.data.clip_end=8000
    S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.77,.79,.75,1)
    for i,n in enumerate(group):
        _,at,t,_=glb('out/'+n+'.glb')
        for j,view in enumerate(views):
            p=arrange(at['POSITION'],view,((j-(len(views)-1)*.5)*w,((len(group)-1)*.5-i)*h),w*.93,h*.91)
            o=obj(n,p,t,m);lay=o.data.uv_layers.new(name='Atlas')
            lay.data.foreach_set('uv',(at['TEXCOORD_0'][t.ravel()]*[1,-1]+[0,1]).astype('f').ravel())
    render(filename)
def build(group):
    jpg=atlas(3)
    mat=bpy.data.materials.new('solid')
    for form in group:
        ob=form.blender(mat)
        export(ob,jpg,form.n)
        from studio import examine
        examine(form.n)
        mesh=ob.data;bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(mesh)
def main():
    import vessels as v
    group=[v.inkwell(),v.spool(False),v.spool(True)]
    import drawing as d
    group+=[d.pencil(0),d.pencil(2),d.jar(),d.brushes()]
    import supplies as s
    group+=[s.eraser(),s.tube(),s.stapler()]
    import cutting as c
    group+=[c.sharpener(),c.scissors()]
    build(group)
    import board
    from verify import manifest
    manifest()
    if 'polish' in args:
        gallery(['brushes','jar','stapler','tapeup'],[(.27,.315,1),(-1,.4,-.19),(-.246,1.15,-1)],'tmp/polish.png',560,483)
        return
    if "layout" in args:
        board.distant();board.sheet(True)
    else:board.sheet()
    if 'detail' in args:
        gallery(['pencil','pencil2'],[(0,0,1),(0,0,-1),(-.55,.76,1)],'tmp/ends.png',440,318)
        gallery(['inkwell','sharpener','scissors','tube'],[(.23,.31,1),(-.88,1.91,-.57)],'tmp/hero.png',612,426)
    if 'proof' in args:
        ortho=[(0,0,1),(0,0,-1),(-1,0,0),(1,0,0),(.12,1,.01),(.42,-1,-.36)]
        for i in [0,1]:
            gallery(names[i*6:i*6+6],ortho,'tmp/proof%d.png'%i,285,226)
def roundtrip():
    # Import each file alone so Blender name uniquification cannot mask a mismatch.
    for n in names:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        result=bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/'+n+'.glb'))
        assert 'FINISHED' in result
        ob,=bpy.context.scene.objects
        assert ob.name==ob.data.name=='hard'
        assert ob.active_material.name=='solid'
        assert len(ob.data.uv_layers)==1 and len(ob.data.color_attributes)==0
        image,=[a.image for a in ob.active_material.node_tree.nodes if a.type=='TEX_IMAGE']
        assert tuple(image.size)==(1024,1024) and image.packed_file
        v=ref(n)[0]
        assert np.allclose(ob.dimensions,np.ptp(v,axis=0)[[0,2,1]],atol=.00001)
        assert np.allclose(ob.matrix_world,np.eye(4))
        assert not ob.data.validate()
        print('Imported',n,len(ob.data.polygons),'triangles')
if 'roundtrip' in args: roundtrip()
elif 'refs' not in args: main()
