import bmesh
# compact unused control points
keep=sorted(set(i for f,_,_ in F for i in f))
imap={v:i for i,v in enumerate(keep)}
me=bpy.data.meshes.new('body')
me.from_pydata([Vector(V[i])*.001 for i in keep],[],[[imap[v] for v in f] for f,_,_ in F])
me.update()
ob=bpy.data.objects.new('body',me);sc.collection.objects.link(ob)
bpy.context.view_layer.objects.active=ob;ob.select_set(True)
groups={b.name:ob.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i in keep:
 for k,w in W[i].items():groups[k].add([imap[i]],w,'REPLACE')
mod=ob.modifiers.new('Bind','ARMATURE');mod.object=rig
for p in me.polygons:p.use_smooth=True
palette=dict(skin='ba805f',thumb='bf8163',digit='bf8361',face='be7e5b',ear='ab7051',scarf='7b2226',hair='aba09a',lock='d5cec2',horn='453025',cuff='dec6af',leather='3b2b27',sole='251e1b',tread='231f1a',lace='79614c',canvas='866345',web='a98260',metal='c29269',gold='ecd592',belt='402c20',plate='78583e',buckle='956946',welt='7c3037')
for k in set(ch['name'] for ch in charts):
 m=bpy.data.materials.new(k);m.diffuse_color=[(c/255)**2.2 for c in bytes.fromhex(palette.get(k,'66252b'))]+[1]
 me.materials.append(m)
for p,(f,i,uv) in zip(me.polygons,F):p.material_index=me.materials.find(charts[i]['name'])
def correct():
 bm=bmesh.new();bm.from_mesh(me)
 print('winding',sum(1 for e in bm.edges if e.is_manifold and not e.is_contiguous),'boundaries',sum(e.is_boundary for e in bm.edges),'poles',sum(len(e.link_faces)>2 for e in bm.edges))
 for e in bm.edges:
  if len(e.link_faces)>2:print('junction',*(tuple(round(x*1000,2) for x in v.co) for v in e.verts))
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.to_mesh(me);bm.free();me.update()
correct()
if "quick" in args:run('stage');quick();closeup()
elif 'check' not in args:run('bake')
if 'check' in args:
 for i,c in enumerate(charts):
  if c['end']==c['start']:continue
  p=me.polygons[c['start']]
  if (p.vertices[1]-p.vertices[0])*(imap[F[p.index][0][1]]-imap[F[p.index][0][0]])<0:print('flipped',i,c['name'])
