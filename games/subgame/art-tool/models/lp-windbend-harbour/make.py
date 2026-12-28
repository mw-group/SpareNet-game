from pathlib import Path
import sys,math,os
import bpy
from mathutils import Vector,Quaternion,Matrix
import numpy as np
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('args',args,sys.argv)
out=ROOT/'out'
out.mkdir(exist_ok=True)
tmp=ROOT/'tmp'
tmp.mkdir(exist_ok=True)
files=['box-'+col+n for col in ('blue','red','green','sand') for n in ('','2')]+['ship','crane','boat']
def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.world=bpy.data.worlds.new('Paper')
    s.world.color=(.8,.86,.93)
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=3
    s.cycles.use_denoising=False
    s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='PNG'
    s.render.film_transparent=False
    return s
def material(name,vertex=False,img=None,col=None):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    t=m.node_tree
    t.nodes.clear()
    em=t.nodes.new('ShaderNodeEmission')
    if vertex:
        tx=t.nodes.new('ShaderNodeVertexColor')
        t.links.new(tx.outputs[0],em.inputs[0])
    elif img:
        tx=t.nodes.new('ShaderNodeTexImage')
        tx.image=img
        t.links.new(tx.outputs[0],em.inputs[0])
    else:
        em.inputs[0].default_value=(*col,1)
    t.links.new(em.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return m
def cam(s,w,h):
    c=bpy.data.cameras.new('Sight')
    c.type='ORTHO'
    c.ortho_scale=max(w,h)
    c.clip_end=20000
    ob=bpy.data.objects.new('Sight',c)
    s.collection.objects.link(ob)
    ob.location=(0,0,4000)
    s.camera=ob
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.resolution_percentage=100
def display(src,x,y,w,h,dir,up='Z',scale=0,roll=0):
    rot=Vector(dir).to_track_quat('Z', 'Y').inverted().to_matrix()
    if up=='Y':rot=Matrix.Rotation(roll,3,'Z')@rot
    pts=np.array([tuple(rot@v.co) for ob in src for v in ob.data.vertices])
    dims=np.ptp(pts,axis=0)
    ratio=scale or min(w/dims[0],h/dims[1])
    shift=Vector((x,y,0))-Vector((np.max(pts,axis=0)+np.min(pts,axis=0))/2)*ratio
    for ob in src:
        dup=ob.copy()
        bpy.context.scene.collection.objects.link(dup)
        dup.matrix_world=Matrix.Translation(shift)@rot.to_4x4()@Matrix.Scale(ratio,4)
    return ratio
def render(s,path):
    s.render.filepath=str(ROOT/path)
    bpy.ops.render.render(write_still=True)
def sources(folder):
    groups={}
    for f in files:
        bpy.ops.import_scene.gltf(filepath=str(ROOT/folder/(f+'.glb')))
        g=groups[f]=list(bpy.context.selected_objects)
        for ob in g:
            if folder=='refs':
                ob.data.materials.clear()
                ob.data.materials.append(material('original',vertex=True))
                if ob.data.color_attributes:
                    ob.data.materials[0].node_tree.nodes.get('Color Attribute').layer_name=ob.data.color_attributes[0].name
            ob.hide_render=True
    return groups
def ref():
    s=clean()
    cam(s,1600,1470)
    g=sources('refs')
    for ob in sum(g.values(),[]):ob.hide_render=False
    for i,f in enumerate(files[:8]):
        display(g[f],-600+400*(i%4),625-190*(i//4),370,170,(1,.65,.47))
    display(g['ship'],-230,160,1090,350,(0,-1,.28))
    display(g['ship'],-230,-195,1080,335,(1,.77,.55))
    display(g['crane'],565,58,440,580,(-.94,.32,.32))
    display(g['crane'],325,-480,630,465,(1,-.55,.38))
    display(g['boat'],-605,-540,330,355,(.23,-1,.18))
    display(g['boat'],-225,-540,300,355,(-.8,.6,.25))
    for ob in sum(g.values(),[]):ob.hide_render=True
    render(s,tmp/'old.png')
from paint import paint
import models, checks
def build(f):
    if f=='ship':return models.freighter()
    if f=='boat':return models.cutter()
    if f=='crane':return models.crane()
    return models.boxes(f)
def preview(s,g):
    cam(s,1800,1700)
    display(g['ship'],-254,612,1240,441,(.14,-1,.185))
    display(g['ship'],-254,140,1240,455,(-.94,1,.38))
    display(g['boat'],620,517,493,615,(.12,-1,.23))
    display(g['boat'],617,-96,487,547,(.9,.86,.32))
    display(g['box-blue'],-320,-305,1100,340,(1,-.49,.33))
    display(g['box-red2'],-349,-658,1060,346,(-1,.39,.36))
    display(g['box-green2'],451,-614,405,430,(.05,-1,.22))
    display(g['box-sand'],740,-617,244,340,(0,1,.3))
    for ob in sum(g.values(),[]):ob.hide_render=True
    render(s,tmp/'stage.png')
def main():
    s=clean()
    path=tmp/'Tern.jpg'
    if 'fast' not in args or not path.exists():paint(bpy,path)
    tex=bpy.data.images.load(str(path))
    mats=[material(t,img=tex) for t in ('solid','lit_shine')]
    g={}
    for f in files:
        print(f)
        g[f]=build(f).finish(mats)
        for ob in g[f]:
            ob.name=ob.data.name="hard-light" if ob.data.materials[0]==mats[1] else "hard"
        checks.export(out/(f+".glb"),g[f],path.read_bytes())
        for ob in g[f]:ob.name=ob.data.name=f+" "+ob.name
    result=checks.check(ROOT,files,False)
    checks.notes(ROOT,*result)
    if 'gantry' in args:gantry(s,g)
    elif 'preview' in args:preview(s,g)
    else:
        if 'near' in args:proof(tmp,'ride')
        if 'proof' in args:
            proof(tmp,['ship','crane','boat'],'study.png')
            proof(tmp,files[:4],'study1.png')
            proof(tmp,files[4:8],'study2.png')
        proof(out)
def proof(path,keys=None,name=None):
    import layout
    s=clean()
    g=sources('out')
    # Bind the actual imported Base Color texture to emission for the game view.
    for ob in sum(g.values(),[]):
        tx=next(node for node in ob.data.materials[0].node_tree.nodes if node.type=='TEX_IMAGE')
        ob.data.materials[0]=material('Game',img=tx.image)
    api=(s,g,cam,material,display,render,path)
    if keys=='ride':
        for vals in [('box-blue2',(6.3,-7.4,1.2),(0,-1.8,2.43),76),('boat',(-6.4,-3.15,1.45),(0,0,1.74),77),('ship',(39,-17,2.05),(23,0,5.25),86),('crane',(7.6,-11.7,1.6),(0,0,9),101)]:
            layout.ride(api,*vals)
    elif keys:layout.study(api,keys,name)
    else:layout.page(api)
def gantry(s,g):
    cam(s,1620,1460)
    for d,x,y in [((1,.3,.285),-409,361),((-.58,-1,.19),373,361),((1,0,.07),-409,-330),((.49,1,.42),383,-340)]:
        display(g['crane'],x,y,775,678,d)
    for ob in sum(g.values(),[]):ob.hide_render=True
    render(s,tmp/'gantry.png')
if __name__=='__main__':
    if 'refs' in args:ref()
    else:main()
