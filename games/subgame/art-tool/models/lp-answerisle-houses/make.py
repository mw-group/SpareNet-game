import os,sys,json
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
sys.dont_write_bytecode=True
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
import bpy,mathutils,math
from mathutils import Vector
from math import radians, sin,cos,pi
import numpy as np
names='hut oto shed stall glass bath shrine frame site'.split()
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def tableau(directory,views,file,w=1600,cols=3,rh=320,sub=names):
    reset()
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='FLAT'
    sc.display.shading.color_type='VERTEX' if directory=='refs' else 'TEXTURE'
    sc.display.shading.show_specular_highlight=False
    sc.display.shading.show_object_outline=False
    sc.display.render_aa='16'
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.resolution_x=w;sc.render.resolution_y=rh*len(views)*math.ceil(len(sub)/cols)
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    cw=w/cols
    presentation=file.endswith('contact.png')
    game=file.endswith('game.png')
    settings={}
    for index,name in enumerate(sub):
        bpy.ops.import_scene.gltf(filepath=str(root/directory/(name+'.glb')))
        objects=list(bpy.context.selected_objects)
        for o in objects:
            o.select_set(False)
            if directory!='refs':
                for mat in o.data.materials:
                    for n in mat.node_tree.nodes:
                        if n.type=='TEX_IMAGE':mat.node_tree.nodes.active=n
        vertices=[o.matrix_world@v.co for o in objects for v in o.data.vertices]
        placements=[]
        scale=10000
        angles={
           'hut':[(31,24),(-143,32)], 'oto':[(31,23),(-147,32)],
           'shed':[(27,23),(-145,34)], 'stall':[(25,16),(-148,30)],
           'glass':[(26,23),(-130,34)], 'bath':[(29,20),(-152,30)],
           'shrine':[(32,17),(-138,33)], 'frame':[(30,17),(-138,31)],
           'site':[(27,21),(-136,34)]
        }
        for j,(ang,elev) in enumerate(angles[name] if presentation else views):
            R=mathutils.Matrix.Rotation(radians(90-elev),4,'X').inverted() @ mathutils.Matrix.Rotation(radians(-ang),4,'Z')
            pts=np.array([R@v for v in vertices])
            a=pts.min(axis=0);b=pts.max(axis=0)
            scale=min(scale,cw*.91/(b[0]-a[0]),rh*.91/(b[1]-a[1]))
            px=cw*(.5+index%cols)-w*.5;py=.5*sc.render.resolution_y-rh*(.5+j+len(views)*(index//cols))
            placements.append((R,Vector((a+b)*.5),Vector((px,py,0))))
        if game:scale=w/(3*2*6*math.tan(math.radians(28)))
        if presentation:
            scale*=dict(shrine=.92,site=.91).get(name,1)
            settings[name]=[dict(R=np.array(R).tolist(),center=list(c),scale=scale) for R,c,p in placements]
        for o in objects:
            M=o.matrix_world.copy()
            for j,(R,c,p) in enumerate(placements):
                obj=o if j==0 else o.copy()
                if j:sc.collection.objects.link(obj)
                local=scale*.5 if game and j else scale
                obj.matrix_world=mathutils.Matrix.Translation((p-c*local)*.01) @ mathutils.Matrix.Scale(local*.01,4) @ R @ M
    if presentation:
        Path('tmp/layout.json').write_text(json.dumps(settings,default=float))
    cam=bpy.data.cameras.new('ortho')
    cam.type='ORTHO';cam.ortho_scale=max(w,sc.render.resolution_y)*.01
    obj=bpy.data.objects.new('ortho',cam);sc.collection.objects.link(obj);obj.location=(0,0,35)
    sc.camera=obj;sc.render.filepath=str(root/file)
    bpy.ops.render.render(write_still=True)
if 'refs' in args:
    tableau('refs',[(32,25),(210,23)],'tmp/refs.png',1500,3,330)
if 'refs' not in args:
    import subprocess
    Path('tmp').mkdir(exist_ok=True)
    Path('out').mkdir(exist_ok=True)
    if 'quick' not in args:
        subprocess.run(['python3','-B','paint.py'],check=True)
    import cottages
    cottages.home()
    cottages.home(False)
    if 'review' in args:tableau('out',[(31,25),(0,0),(-153,26)],'tmp/house.png',1440,2,540,['hut','oto'])
    import garden
    garden.shrine()
    garden.frame()
    garden.site()
    garden.glass()
    if 'review' in args:tableau('out',[(34,25),(-157,20)],'tmp/garden.png',1350,2,410,['frame','shrine','site','glass'])
    import market
    market.shed()
    market.stall()
    if 'review' in args:tableau('out',[(31,24),(-148,24)],'tmp/market.png',1400,2,550,['shed','stall'])
    market.bath()
    if 'review' in args:tableau('out',[(27,28),(-140,21)],'tmp/bath.png',820,1,510,['bath'])
    if 'review' in args:tableau('out',[(34,34),(-155,24)],'tmp/group.png',1360,3,280)
    if 'review' in args:tableau('out',[(0,1),(90,2),(180,2),(-90,2)],'tmp/four.png',1500,3,296)

    if 'review' in args:tableau('out',[(29,36),(29,36)],'tmp/game.png',1152,3,360)
    tableau('out',[(30,20),(-152,29)],'tmp/contact.png',2400,3,474)
    subprocess.run(['python3','-B','finish.py'],check=True)
