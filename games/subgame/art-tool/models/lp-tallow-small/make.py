"""Run with node blender.mjs make.py for the full set.
Optional modes after -- include ref, test, large, range, check, sheet and audit.
The source paintings are local. The bake and final exports need only Blender.
"""
import bpy, os, sys, math, json, struct
import numpy as np
from mathutils import Vector,Matrix
ROOT=os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
for folder in ("out","tmp"):os.makedirs(folder,exist_ok=True)
sys.path.insert(0,ROOT)
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
names=['p-heal','p-key','p-lantern','p-note']
def empty():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def views(folder,output,layout,w,h,samples=3,plate=False):
    feet=[]
    empty()
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=samples
    sc.cycles.use_denoising=False
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.filepath=os.path.abspath(output)
    cam=bpy.data.cameras.new("studio")
    cam.type='ORTHO'
    cam.ortho_scale=max(w,h)/100
    co=bpy.data.objects.new("studio",cam)
    sc.collection.objects.link(co)
    co.location=(0,-24,0)
    co.rotation_euler=(math.pi/2,0,0)
    sc.camera=co
    for i,n in enumerate(names):
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=os.path.abspath(folder+'/'+n+'.glb'),merge_vertices=False)
        objs=list(bpy.context.selected_objects)
        pts=np.array([tuple(o.matrix_world@v.co) for o in objs for v in o.data.vertices])
        lo=pts.min(0);hi=pts.max(0)
        print(n,lo,hi,hi-lo)
        for o in objs:
            for m in o.data.materials:
                nt=m.node_tree
                out=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL')
                src=next((x for x in nt.nodes if x.type=='TEX_IMAGE'),None)
                if not src:
                    src=nt.nodes.new('ShaderNodeVertexColor')
                    src.layer_name=o.data.color_attributes[0].name
                em=nt.nodes.new('ShaderNodeEmission')
                nt.links.new(src.outputs[0],em.inputs[0])
                nt.links.new(em.outputs[0],out.inputs[0])
        for cx,cy,az,el,size in layout[i]:
            rot=Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(-az),4,'Z')
            pr=pts@np.array(rot.to_3x3()).T
            c=Vector((pr.min(0)+pr.max(0))*.5)
            s=size/max(hi-lo)/100
            feet.append((i,cx,cy+np.ptp(pr[:,2])*50*s,s))
            mat=Matrix.Translation(((cx-w/2)/100,0,(h/2-cy)/100))@Matrix.Scale(s,4)@Matrix.Translation(-c)@rot
            for o in objs:
                copy=o.copy();sc.collection.objects.link(copy)
                copy.matrix_world=mat@o.matrix_world
        for o in objs: bpy.data.objects.remove(o,do_unlink=True)
    if plate:
        import plate as panel
        sc.render.resolution_percentage=200
        panel.draw(feet)
        sc.view_settings.view_transform='Standard'
        sc.render.image_settings.file_format='PNG'
        sc.render.image_settings.color_mode='RGB'
    bpy.ops.render.render(write_still=True)
def sheet():
    import plate
    from studio import loadpaint,savepixels
    w,h=plate.width,plate.height
    views('out','tmp/print.png',plate.setup,w,h,8,True)
    a=loadpaint('tmp/print.png')
    savepixels('out/sheet.png',a.reshape(h,2,w,2,3).mean((1,3)))
def range_test():
    # Approximate pixel heights on a 1080-high display with 60-degree vertical FOV.
    layout=[[(215+405*j,239+offset,[15,-12,24,163][j],[12,0,-14,-7][j],935*size/dist)
            for offset,dist in [(0,2),(366,5),(533,10),(634,20)]] for j,size in enumerate([.36,.54157,.98,.84993])]
    views('out','tmp/range.png',layout,1640,940,5)
def review(ref):
    layout=[[(160+312*j,181+357*i,a,e,275 if i==0 else 301) for j,(a,e) in enumerate([(0,0),(42,16),(90,0),(180,0),(-119,27)])] for i in range(4)]
    views('refs' if ref else 'out','tmp/'+('refs' if ref else 'check')+'.png',layout,1568,1428)
if 'ref' in argv: review(True)
elif 'check' in argv: review(False)
elif 'audit' in argv:
    import audit
    audit.run(names)
elif 'sheet' in argv:sheet()
elif 'range' in argv:range_test()
elif 'large' in argv:
    layout=[[(312+624*j,354+708*i,a,e,597) for j,(a,e) in enumerate(angles)] for i,angles in enumerate([
        [(20,24),(-88,-14),(179,41)],
        [(25,0),(-91,10),(138,-16)],
        [(30,-32),(-86,10),(14,34)],
        [(171,-13),(104,8),(-24,3)]])]
    views('out','tmp/large.png',layout,1872,2832,5)

else:
    from studio import atlas
    import cordial, ward, watch, ledger
    models=[cordial.jar(), ward.key(),watch.lantern(),ledger.mount()]
    boxes=[[[-143.53208,-150,0],[150.92432,146.82738,359.95188]],
            [[-129.12171,-34,100],[129.12171,31.94955,641.57379]],
            [[-173.20508,-200,2420],[173.20508,200,3400]],
            [[-200,-220,0],[200,120,849.92802]]]
    empty()
    path=atlas(3) if 'fast' not in argv else os.path.abspath('tmp/chandlery.jpg')
    for s,box in zip(models,boxes):s.out(path,box)
    if 'test' in argv:
        names=names[:len(models)]
        layout=[[(225+450*j,216+435*i,a,e,365) for j,(a,e) in enumerate([(0,6),(57,22),(180,9),(-100,47)])] for i in range(len(names))]
        views('out','tmp/detail.png',layout,1800,435*len(names),5)

    elif 'fast' not in argv and 'build' not in argv:
        import audit
        audit.run(names)
        sheet()
