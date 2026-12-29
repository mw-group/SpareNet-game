from asset import *
from studio import camlight,render
mats={}
def surface(glb,role,lit=True,ember=False):
 key=(role,lit,ember)
 if key in mats:return mats[key]
 mat=bpy.data.materials.new('Patina');mat.use_nodes=True
 tree=mat.node_tree;nn=tree.nodes;ll=tree.links.new
 bs=nn.get('Principled BSDF')
 def tex(index):
  nm=role+str(index)
  if not bpy.data.images.get(nm):
   j,b=glb;vi=j['images'][j['textures'][index]['source']]['bufferView'];v=j['bufferViews'][vi]
   st=v.get('byteOffset',0)
   file='tmp/'+nm+'.jpg'
   open(file,'wb').write(b[st:st+v['byteLength']])
   img=bpy.data.images.load(os.path.abspath(file));img.name=nm
   if index!=0:img.colorspace_settings.name='Non-Color'
  q=nn.new('ShaderNodeTexImage');q.image=bpy.data.images[nm];return q.outputs[0]
 base=tex(0)
 if not lit or ember:
  q=nn.new('ShaderNodeEmission');ll(base,q.inputs[0]);q.inputs[1].default_value=3 if ember else 1;ll(q.outputs[0],nn.get('Material Output').inputs[0])
 else:

  s=nn.new('ShaderNodeSeparateColor');ll(tex(2),s.inputs[0])
  blend=nn.new('ShaderNodeMixRGB');blend.blend_type='MULTIPLY';blend.inputs[0].default_value=.24
  ll(base,blend.inputs[1]);ll(s.outputs[0],blend.inputs[2]);ll(blend.outputs[0],bs.inputs['Base Color'])
  ll(s.outputs[1],bs.inputs['Roughness']);ll(s.outputs[2],bs.inputs['Metallic'])
  n=nn.new('ShaderNodeNormalMap');ll(tex(1),n.inputs['Color']);ll(n.outputs['Normal'],bs.inputs['Normal'])
 mats[key]=mat;return mat
def geometry(n,p,f,uv,norm,mat):
 me=bpy.data.meshes.new(n)
 me.from_pydata(p.tolist(),[],f.tolist());me.update()
 me.shade_smooth()
 u=me.uv_layers.new(name='UVMap')
 u.data.foreach_set('uv',np.ascontiguousarray(uv[f].reshape(-1),dtype='f'))
 me.normals_split_custom_set_from_vertices(norm.tolist());me.materials.append(mat)
 ob=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(ob)
 return ob
def parts(glb):
 for mesh in glb[0]['meshes']:
  for prim in mesh['primitives']:
   data={k:unpack(glb,a) for k,a in prim['attributes'].items()}
   yield mesh['name'],data,unpack(glb,prim['indices']).reshape(-1,3),prim.get('material',0)
def catalogue(lit=True,large=False):
 for k,n in enumerate(names):
  file=readglb('out/w-nade-'+n+'.glb')
  nm,d,f,m=next(parts(file))
  p=d['POSITION']@np.array(A)*1000
  norm=d['NORMAL']@np.array(A)
  uv=d['TEXCOORD_0']*[1,-1]+[0,1]
  for j,ang in enumerate([-.61,2.45,0,.46,-2.16,-1.17]):
   if j==3:
    file=readglb('out/vm-nade-'+n+'.glb')
    nm,d,f,m=next(parts(file))
    p=(d['POSITION']@np.array(G)-np.array(rest[38].translation))*1000+[0,0,grip[k]]
    norm=d['NORMAL']@np.array(G)
    uv=d['TEXCOORD_0']*[1,-1]+[0,1]
   obj=geometry(nm,p,f,uv,norm,surface(file,'family',lit))
   sc=[1.32,1.15,1.22,.694][k]
   obj.scale=(sc,)*3;obj.location=((j-2.5)*121,0,(1.5-k)*166-68)
   obj.rotation_euler[2]=ang
   if j==3 or j==4:
    off=V((0,0,68))
    obj.rotation_euler.rotate_axis('X',.35 if j==3 else -.17)
    obj.location+=off-obj.rotation_euler.to_matrix()@off
 size=2736 if large else 1700
 sc=camlight(size,round(size*664/726),726,0,(0,0,0),920,.135)
 for ob in sc.objects:
  if ob.type=='LIGHT':ob.data.energy*=.66
 sc.cycles.samples=8 if large else 5
 if not lit:sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.cycles.samples=4;sc.cycles.use_denoising=True
 render('lit' if lit else 'flat')
 for ob in list(sc.objects):bpy.data.objects.remove(ob,do_unlink=True)
def frames(glb,name,t):
 data=glb[0];a=next(a for a in data['animations'] if a['name']==name)
 fi=round(60*t)
 mats=[[] for _ in range(49)]
 for c in a['channels']:
  i=c['target']['node'];v=unpack(glb,a['samplers'][c['sampler']]['output'])[fi]
  mats[i].append(v.tolist())
 ws=[]
 for i,(p,r,*extra) in enumerate(mats):
  m=M.Translation(V(p))@Q((r[3],*r[:3])).to_matrix().to_4x4()
  if extra:m=m@M.Diagonal((*extra[0],1.))
  ws.append(ws[parents[i]]@m if i else G.to_4x4()@m)
 return np.array(ws)@np.array(inv).reshape(-1,4,4).transpose(0,2,1)
def skin(ob,d,m,create,n,f,mat):
 js=d['JOINTS_0'];w=d['WEIGHTS_0'];a=(m[js,:,:]*w[:,:,None,None]).sum(1)
 p=np.einsum('ijk,ik->ij',a[:,:3,:3],d['POSITION'])+a[:,:3,3]
 normal=np.einsum('ijk,ik->ij',a[:,:3,:3],d['NORMAL']);normal/=np.linalg.norm(normal,axis=1)[:,None].clip(.001)
 if create:
  uv=d['TEXCOORD_0']*[1,-1]+[0,1]
  return geometry(n,p,f,uv,normal,mat)
 me=ob.data;me.vertices.foreach_set('co',p.astype('f').ravel());me.update()
 me.normals_split_custom_set_from_vertices(normal.tolist());return ob
from timing import samples
def actions(test=False,pickup=False):
 sc=camlight(720 if test else 512,405 if test else 288,1,1,(0,.32,0),1,0)
 for ob in sc.objects:
  if ob.type=='LIGHT':
   ob.data.energy*=.76
   ob.location.z+=.09
 sc.camera.location=(0,0,0);sc.camera.data.type='PERSP';sc.camera.data.angle=radians(74);sc.camera.data.clip_start=.015
 sc.cycles.samples=4;sc.render.use_persistent_data=True;sc.cycles.max_bounces=1
 for k,n in enumerate(names):
  glb=readglb('out/vm-nade-'+n+'.glb')
  objs=[]
  partslist=[(nm,d,f,surface(g,role,True,mat>0)) for g,role in [(ref,'arms'),(glb,'family')] for nm,d,f,mat in parts(g)]
  selection=[(a,fi) for a in times for fi in samples[a]]
  if pickup:selection=[(a,i) for a,i in selection if not os.path.exists('tmp/fp_%d_%s_%02d.png'%(k,a,i))]
  if test:selection=[('idle',0),('pull',13),('hold',0),('throw',9)] if k in [0,3] else [('idle',0)]
  for a,fi in selection:
   ms=frames(glb,a,fi/60)
   new=not objs
   for j,(nm,d,f,mat) in enumerate(partslist):
    ob=skin(None if new else objs[j],d,ms,new,nm,f,mat)
    if new:objs.append(ob)
   render(('test' if test else 'fp')+'_%d_%s_%02d'%(k,a,fi))
  for ob in objs:bpy.data.objects.remove(ob,do_unlink=True)
