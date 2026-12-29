"""Build with node blender.mjs make.py -- verify.
Use -- master after a build for the editable unrigged source file.
Use -- paint to reuse surface bakes, -- render to reuse all maps, -- check to audit GLBs.
"""
import os,sys,time
for folder in ('tmp','out'):os.makedirs(folder,exist_ok=True)
sys.path.insert(0,os.getcwd())
import bpy, numpy as np
import shapes,inspect_model
bpy.ops.wm.read_factory_settings(use_empty=True)
def build(level):
 m=shapes.model(level)
 for p in m:p.build()
 print('tris',sum(len(p.tri) for p in m),flush=True)
 return m
sculpt=build(2)
high=build(1)
low=build(0)
import atlas,rig
layout=atlas.pack(high)
for m in [high,low,sculpt]:
 for p in m:p.unwrap(layout)
 inspect_model.check(m)
 inspect_model.folds(m)
actions=rig.motion()
inspect_model.travel(high,actions)
import studio
for p in sculpt:p.ob.hide_render=True
if 'test' in sys.argv:
 studio.lights()
 clay=bpy.data.materials.new('Steel');clay.use_nodes=True
 bs=clay.node_tree.nodes.get('Principled BSDF')
 bs.inputs[0].default_value=(.12,.13,.15,1);bs.inputs['Metallic'].default_value=.72;bs.inputs['Roughness'].default_value=.4
 for p in high+low:p.ob.data.materials.append(clay)
 studio.views(high,low)
 studio.game(high,low,actions,[('idle',38),('aim-idle',30),('look',24)],1280)
 inspect_model.glove_contact(high,actions)
 sys.exit(0)
if 'contact' in sys.argv:inspect_model.glove_contact(high,actions)
import bake
cached=all(os.path.isfile('tmp/'+p.name+'.baked') for p in high)
ready=all(os.path.isfile('tmp/'+n+'.jpg') for n in ('Indigo','Response','Relief'))
reuse=ready and ('render' in sys.argv or 'master' in sys.argv)
if 'check' not in sys.argv and not reuse:
 if not ('paint' in sys.argv and cached):bake.calculate(sculpt,high)
 if 'bake' in sys.argv:sys.exit(0)
 bake.paintmaps(high)
if 'master' in sys.argv:
 studio.archive(sculpt,high,low)
 bpy.ops.wm.open_mainfile(filepath=os.path.abspath('art/smg-police.blend'))
 assert sum(o.type=='MESH' for o in bpy.context.scene.objects)==30
 assert sum(i.packed_file is not None for i in bpy.data.images)>=3
 print('Archived 3 mesh sets and packed texture maps.')
 sys.exit(0)
studio.lights()
import export,audit
shots=[('idle',38),('run',9),('fire',2),('aim-idle',30),('reload',18),('reload',46),('reload-empty',66),('look',24)]
if 'check' not in sys.argv:
 export.export(high,actions)
 export.export(low)
 models=audit.readmodels()
 studio.plate_views(high,low,actions,shots,'preview' in sys.argv)
 if 'preview' in sys.argv:sys.exit(0)
 import sheet,notes
 sheet.assemble(high,low,shots)
 notes.write([high,low],actions)
if 'verify' in sys.argv or 'check' in sys.argv:
 models=audit.readmodels()
 audit.animation(models[0])
 inspect_model.reimport(*[sum(len(p.tri) for p in m) for m in (high,low)])
