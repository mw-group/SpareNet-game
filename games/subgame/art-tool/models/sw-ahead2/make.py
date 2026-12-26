"""Rebuild out/ with node blender.mjs make.py from this directory.

Source inputs are refs/sw-ahead.glb and materials.png. The image prompts are
in concept-prompt.txt. Use -- original to recreate the three reference views.
"""
import os,sys
sys.path.insert(0,os.getcwd())
sys.dont_write_bytecode=True
import bpy
from mathutils import Vector
from math import sin,cos,radians
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for folder in ('out','tmp','jobs'):Path(folder).mkdir(exist_ok=True)

def preview(path,clip,frame,views,w=512,h=456):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.render.fps=30
 bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
 ob=next(o for o in s.objects if o.type=='ARMATURE')
 print(ob.name,len(ob.data.bones),[(a.name,list(a.frame_range)) for a in bpy.data.actions])
 for t in ob.animation_data.nla_tracks:t.mute=True
 ob.animation_data.action=next(a for a in bpy.data.actions if clip in a.name)
 s.frame_set(frame)
 c=bpy.data.objects.new('lens',bpy.data.cameras.new('lens'))
 s.collection.objects.link(c);s.camera=c
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
 s.render.engine='BLENDER_WORKBENCH'
 sh=s.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False;sh.show_specular_highlight=False
 s.world=bpy.data.worlds.new('paper');s.world.color=(.52,.49,.45)
 s.view_settings.view_transform='Standard'
 for m in bpy.data.materials:
  if m.node_tree:
   for n in m.node_tree.nodes:
    if n.type=='TEX_IMAGE':m.node_tree.nodes.active=n
 for name,az,el,aim,wide in views:
  if type(az)==tuple:
   f,az=az;s.frame_set(f)
  a,b=map(radians,(az,el));d=Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))
  c.location=Vector(aim)+d*3
  c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
  c.data.type='ORTHO';c.data.ortho_scale=wide
  s.render.filepath=os.path.abspath('tmp/'+name+'.png');bpy.ops.render.render(write_still=True)
if 'original' in args:
 preview('refs/sw-ahead.glb','talk',0,[('old'+str(i),a,10,(.04,-.26,.45),1.45) for i,a in enumerate((0,90,180))])
else:
 import asset, wash, count, check, proof
 bpy.ops.wm.read_factory_settings(use_empty=True)
 wash.bake()
 ms=[asset.body,asset.temper(),asset.luggage()]
 asset.export(ms,count.bake())
 tris,shells,gap,area,err,slip=check.validate()
 proof.compose()
 Path('out/notes.md').write_text(f"""# One Step Ahead II

- {sum(tris):,} triangles. The body uses {tris[0]:,}, the sword {tris[1]} and the case {tris[2]}.
- One unlit 1024 × 1024 JPEG at quality 98. UV coverage is {area:.0%}, with {gap:.0f} px minimum chart spacing.
- {sum(shells)} shells before UV splits. The continuous figure, mantle with hood, skirt, shoulder plate, cord, sword and case each form one shell.
- The body mesh, skin, UVs, facial painting, 32-joint rig and four source actions match `sw-ahead.glb`. I removed five blade loops, losing two small nicks, and repacked the sword UVs to fit the case.
- Six new cloth repairs. The case rests on its long edge, 0.55 m to his left. In `count` the index traces the first two diagonal cuts within {err:.2f} mm at quarter-frame samples. Foot and seat joint drift is {slip:.1f} mm.

The seated hem still folds through the hip in places. The sleeve pinches at the bent elbow, and the fingers share one control, limiting how far the index can open.
""")
 print('Delivered',asset.outpath)
