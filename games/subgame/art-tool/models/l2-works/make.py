"""Slatemoor works. Rebuild by running node blender.mjs make.py
Optional -- audit proof verifies the shells and opens the exported GLBs again.
"""
import os,sys,bpy
sys.path.insert(0,os.getcwd())
args=sys.argv[sys.argv.index('--')+1:]
import paint,canal,gallery,yard,high,moor,distance,check
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
paint.build()
distance.proxy_trims()
builds=[moor.mouth,high.gate,high.crane,yard.lamp,yard.flame,yard.tub,
        lambda:yard.tub(True),yard.saw,canal.trough,canal.sluice,
        canal.board,canal.handwheel,canal.rail]
models={}
for fn in builds:
 m=fn()
 m.build('debug' in args)
 models[m.name]=m
for n,fn in [('mouth',distance.minefar),('crane',distance.cranefar),('gatepost',distance.gatefar)]:
 m=fn(models[n])
 distance.reduce_uv(m)
 m.build()
 models[m.name]=m
paint.save(paint.atlas,'atlas.jpg')
image=open('atlas.jpg','rb').read()
for m in models.values():
 assert len(m.tris)<=m.limit,m.name
 if m.name.endswith('-far'):assert not m.open and m.shells==1
 if 'audit' in args:
  check.audit(m)
  check.parallel(m)
 m.export(image)
def notes():
 order=['mouth','mouth-far','gatepost','gatepost-far','crane','crane-far','tub','tub-full','rail','saw','lamp','flame','trough','sluice','board','sluice-wheel']
 rows=[f'| m2-{n} | {len(models[n].tris)} / {models[n].limit} | {models[n].shells} |' for n in order]
 with open('out/notes.md','w') as fp:
  fp.write("""# Slatemoor quarry works

All 16 files embed the same 1024 × 1024 JPEG. The unlit sheet uses a 512 × 512 copy. Shell counts join matching positions across UV seams.

| Model | Triangles / limit | Loose shells |
| --- | ---: | ---: |
"""+'\n'.join(rows)+"""

The two board rods straddle the centreline of the single reference rod. The lamp cage is open for the separate flame. Ground skirts are cropped only for the sheet.

The heather still looks faceted up close. At 60 m the mine softens and the crane loses some of its winch and foot silhouette. I checked stills at a simulated 60 m. The transition still needs an in-game motion test.

Run `node blender.mjs make.py` in the parent directory to rebuild from the three source paintings. Add `-- audit proof` to inspect the geometry and reimport each export. `python3 verify.py` checks the GLBs against the original files in `refs/`.
""")
notes()
gallery.prepare(models)
gallery.sheet(models)
gallery.at60(models)
if 'proof' in args:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 for n,m in models.items():
  bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/m2-'+n+'.glb'))
  m.ob=bpy.context.active_object
  assert m.ob.type=='MESH' and len(m.ob.data.polygons)==len(m.tris)
  assert len(m.ob.data.uv_layers)==1
  m.xyz=gallery.A([tuple(v.co) for v in m.ob.data.vertices])
  mat=m.ob.data.materials[0];tree=mat.node_tree
  tex=next(v for v in tree.nodes if v.type=='TEX_IMAGE')
  assert list(tex.image.size)==[1024,1024]
  tex.image.scale(512,512);tree.nodes.active=tex
  m.ob.hide_render=True
 gallery.prepare({})
 for i in range(4):
  gallery.review(models,list(models)[4*i:4*i+4],'tmp/proof'+str(i),273,273)
 gallery.close(models)
