# Re-import the actual GLBs. Workbench uses flat mapped texture with no lighting.
from mathutils.bvhtree import BVHTree
from collections import Counter
def inspect():
 objs={}
 for name in ['house-a','house-b','station','mast','bullwheel','cabin','sock','house-a-far','house-b-far','station-far','mast-far','cabin-far']:
  bpy.ops.object.select_all(action='DESELECT')
  bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/m4-'+name+'.glb'),merge_vertices=False)
  o=bpy.context.selected_objects[0]
  p=[v.co for v in o.data.vertices]
  f=[list(a.vertices) for a in o.data.polygons]
  lab=json.load(open('tmp/'+name+'.json'))['m']
  tree=BVHTree.FromPolygons(p,f,all_triangles=True)
  pos=[tuple(round(e,4) for e in v) for v in p]
  overlaps=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(pos[i] for i in f[a])&set(pos[i] for i in f[b])]
  print(name,len(overlaps),'crossings',Counter([tuple(sorted([lab[a],lab[b]])) for a,b in overlaps]).most_common(12))
  json.dump([(lab[a],lab[b],[pos[k] for k in f[a]],[pos[k] for k in f[b]]) for a,b in overlaps],open('tmp/'+name+'.pairs','w'))
  mat=o.data.materials[0]
  for node in mat.node_tree.nodes:
   if node.type=='TEX_IMAGE':mat.node_tree.nodes.active=node
  o.hide_render=True
  objs[name]=o
 sc.render.engine='BLENDER_WORKBENCH'
 sc.display.shading.light='FLAT'
 sc.display.shading.color_type='TEXTURE'
 sc.display.shading.show_shadows=False
 sc.display.shading.show_cavity=False
 sc.display.shading.show_specular_highlight=False
 sc.display.shading.show_object_outline=False
 sc.display.shading.show_backface_culling=True
 sc.display.render_aa='8'
 sc.render.film_transparent=False
 sc.world=bpy.data.worlds.new('Paper');sc.world.color=(.69,.732,.758)
 sc.view_settings.view_transform='Standard'
 sc.render.resolution_x=1800;sc.render.resolution_y=1420;sc.render.resolution_percentage=100
 cam=bpy.data.cameras.new('Review')
 camera=bpy.data.objects.new('Review',cam);sc.collection.objects.link(camera)
 camera.location=(0,-40,0);camera.rotation_euler=(pi/2,0,0);cam.type='ORTHO';cam.ortho_scale=18;sc.camera=camera
 from mathutils import Matrix
 def put(n,x,z,w,h,a,elev):
  ob=objs[n].copy();sc.collection.objects.link(ob);ob.hide_render=False
  rot=Matrix.Rotation(radians(elev),4,'X')@Matrix.Rotation(-radians(a),4,'Z')
  v=[rot@p.co for p in ob.data.vertices]
  mn=Vector([min(q[i] for q in v) for i in range(3)])
  mx=Vector([max(q[i] for q in v) for i in range(3)])
  s=min(w/(mx.x-mn.x),h/(mx.z-mn.z))
  ob.matrix_world=Matrix.Translation(Vector((x,0,z))-s*(mn+mx)*.5)@rot@Matrix.Scale(s,4)
 for j,(name,x,z,w,h) in enumerate([('house-a',-6,4.2,5.93,5.72),('house-b',0,4.2,5.98,5.72),('station',6,4.2,5.95,5.72),('mast',-7,-1.87,3.75,5.68),('cabin',-2.95,-1.87,4.21,5.68),('bullwheel',1.79,-1.78,5.06,5.68),('sock',6.78,-1.65,4.29,5.68)]):
  put(name,x,z,w,h,[9,38,-18,36,-28,54,-16][j],[-5,12,-3,19,2,38,19][j])
 for j,(name,s) in enumerate([('house-a',1.18),('house-b',1.36),('station',2.1),('cabin',.55),('mast',1.40)]):
  for k in [0,1]:
   put(name+('-far' if k else ''),(-8+j*3.63)+1.56*k,-5.895,1.55,s,30,7)
 sc.render.filepath=os.path.abspath('tmp/workbench.png')
 bpy.ops.render.render(write_still=True)
inspect()
