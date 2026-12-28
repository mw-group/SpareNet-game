def mob(name,P,t,uvs=None,material=None):
 me=bpy.data.meshes.new(name);me.from_pydata(P.tolist(),[],t.tolist());me.update()
 ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
 me.polygons.foreach_set('use_smooth',np.ones(len(t),dtype=bool))
 if uvs is not None:
  me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.ascontiguousarray(uvs,dtype=np.float32).ravel())
 if material:me.materials.append(material)
 return ob
def camera(a,e):
 a*=pi/180;e*=pi/180
 return np.array([[cos(a),sin(a),0],[-sin(a)*sin(e),cos(a)*sin(e),cos(e)],[sin(a)*cos(e),-cos(a)*cos(e),sin(e)]])
def grid(items,cols,ww,hh,path,tex=None):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 sc.render.engine='BLENDER_WORKBENCH'
 ss=sc.display.shading;ss.light='STUDIO' if tex is None else 'FLAT'
 ss.color_type='SINGLE' if tex is None else 'TEXTURE';ss.single_color=(.76,.47,.27)
 ss.show_specular_highlight=False;ss.show_cavity=tex is None
 sc.view_settings.view_transform='Standard'
 sc.render.film_transparent=True
 sc.display.render_aa='8'
 rows=math.ceil(len(items)/cols);W,H=cols*ww,rows*hh
 sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.resolution_percentage=100
 ca=bpy.data.cameras.new('proof');ca.type='ORTHO';ca.ortho_scale=max(W,H)/1000
 cam=bpy.data.objects.new('proof',ca);sc.collection.objects.link(cam);sc.camera=cam
 cam.location=(W/2000,H/2000,10)
 if tex:
  mat=bpy.data.materials.new('test');mat.use_nodes=True
  tex=bpy.data.images.load(os.path.abspath("tmp/coat.jpg"))
  node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.image=tex
  mat.node_tree.nodes.active=node
 for n,(key,f,a,e) in enumerate(items):
  P=xyz if not key else posed(key,f)
  P=P@camera(a,e).T
  b=P.min(0);c=P.max(0)
  P=(P-(b+c)*.5)*min((ww-14)/(c[0]-b[0]),(hh-18)/(c[1]-b[1]))/1000
  P[:,:2]+=[(n%cols+.5)*ww/1000,(rows-n//cols-.5)*hh/1000]
  ob=mob('proof',P,tr,atlasuv if tex else None,mat if tex else None)
 sc.render.filepath=os.path.abspath(path)
 bpy.ops.render.render(write_still=True)
views=[('',0,0,0),('',0,90,0),('',0,180,10),('',0,-38,10),('idle',4,0,2),('glad',0,15,0),('run',6,140,29),('sad',0,0,0)]
if 'clay' in args:grid(views,4,400,492,'tmp/clay.png')
samples=[]
for k,M in poses.items():
 for l in range(6):
  f=round((len(M)-1)*(l+0.3)/6)
  samples.append((k,f,[0,-32,64,-18,145,27][l],[4,8,2,21,31,1][l]))
