import bpy,bmesh,numpy as np,os,collections,math
import sculpt as s
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def build(rig,orig,args,cam,shot):
 s.penguin();s.kart()
 rig.data.pose_position='REST'
 me=bpy.data.meshes.new('Nib')
 ids=sorted(set(sum(s.F,[])))
 rev={k:i for i,k in enumerate(ids)}
 me.from_pydata([s.V[i] for i in ids],[],[[rev[j] for j in f] for f in s.F])
 me.update()
 bm=bmesh.new();bm.from_mesh(me)
 lay=bm.faces.layers.int.new('region')
 for i,f in enumerate(bm.faces):f[lay]=i
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 print('open',collections.Counter(s.tags[e.link_faces[0][lay]] for e in bm.edges if len(e.link_faces)!=2))
 bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
 bm.to_mesh(me);bm.free()
 me.update()
 labels=[p.value for p in me.attributes['region'].data]
 tags=np.array([s.tags[i] for i in labels]); charts=np.array([s.chart[i] for i in labels])
 old=orig.data;orig.data=me;bpy.data.meshes.remove(old);me.name='body'
 for gr in list(orig.vertex_groups):orig.vertex_groups.remove(gr)
 for b in rig.data.bones:orig.vertex_groups.new(name=b.name)
 for i,k in enumerate(ids):
  for name,wt in s.W[k].items():
   if wt>1e-6:orig.vertex_groups[name].add([i],wt,'REPLACE')
 for p in me.polygons:p.use_smooth=True
 bpy.context.view_layer.objects.active=orig
 bpy.ops.object.select_all(action='DESELECT');orig.select_set(True)
 P=np.array([v.co[:] for v in me.vertices]);F=np.array([p.vertices[:] for p in me.polygons]);N=np.array([v.normal[:] for v in me.vertices])
 param=np.array([s.params[i] for i in ids])
 print(len(P),len(F),collections.Counter(tags))
 test(P,F,tags)
 if "strain" in args:
  import export
  export.checkmotion(rig,orig,cam,shot,tags);return
 if "test" in args:return
 if "grey" in args:
  c=cam()
  sc=bpy.context.scene
  sc.display.shading.light='STUDIO'
  sc.display.shading.color_type='MATERIAL'
  sc.display.shading.show_cavity=True
  sc.display.shading.cavity_type='WORLD'
  sc.display.shading.show_backface_culling=True
  colors={'scarf':'eb382f','tail':'eb382f','wheel':'242533','base':'9298a9','glass':'2943c3','neck':'2943c3','seat':'2350c1','bill':'ffaf16','cork':'d17d43'}
  for t in sorted(set(tags)):
   mat=bpy.data.materials.new(t);me.materials.append(mat)
   mat.diffuse_color=[(i/255)**2.2 for i in bytes.fromhex(colors.get(t,'56639a'))]+[1]
  for i,p in enumerate(me.polygons):p.material_index=me.materials.find(tags[i])
  for i,(a,e) in enumerate([(0,4),(90,4),(180,6),(-49,20),(148,19),(3,70)]):
   shot(c,a,e,2.018,640,640,file='tmp/grey%d.png'%i)
  return
 import atlas
 atlas.armcharts={name:{rev[k]:q for k,q in m.items()} for name,m in s.wing_uv.items()}
 uv=atlas.unwrap(P,F,charts)
 if "uv" in args:atlas.check(uv,charts);return
 import paint
 img=paint.paint(P,F,N,tags,uv,param,args)
 if "ao" in args:atlas.check(uv,charts);return
 import export
 if "motion" in args:
  export.finish(rig,orig,img,uv,cam,shot,["setup"]);export.checkmotion(rig,orig,cam,shot,tags);return
 if "view" in args:
  export.finish(rig,orig,img,uv,cam,shot,args);return
 import glb,sheet
 export.finish(rig,orig,img,uv,cam,shot,["setup"])
 glb.write(orig)
 gap=atlas.check(uv,charts)
 assert not atlas.pixels(uv)[-1] and atlas.size(uv).min()>0
 sheet.draw(cam,shot,args)
 glb.verify(gap,atlas.size(uv).sum()*.5/1024**2)
def test(P,F,tags):
 bvh=BVHTree.FromPolygons(P,F,all_triangles=True)
 inter=[(a,b) for a,b in bvh.overlap(bvh) if a<b and not set(F[a])&set(F[b])]
 print('intersections',collections.Counter(tuple(sorted([tags[a].item(),tags[b].item()])) for a,b in inter))
 with open('tmp/inter.txt','w') as f:
  for a,b in inter:print(a,b,tags[a],tags[b],P[F[a]].mean(0).round(3),P[F[b]].mean(0).round(3),file=f)
 print('edges <8mm',[(tags[i].item(),np.round(P[F[i]].mean(0),3)) for i in np.where(np.min(np.linalg.norm(P[F]-P[np.roll(F,-1,axis=1)],axis=2),axis=1)<.008)[0]][:10])
