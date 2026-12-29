def export():
 # Pack indexed, split UVs and linear RGB16, with direct JPEG embedding.
 gl={'asset':{'version':'2.0','generator':'Blender 5.1 / Hydraulic works'},'scene':0,'scenes':[{'nodes':[0,1,2,3]}],'nodes':[],'meshes':[],'buffers':[],'bufferViews':[],'accessors':[],'images':[],'textures':[],'materials':[],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}]}
 blob=bytearray()
 def view(a,target=None):
  d=dict(buffer=0,byteOffset=len(blob),byteLength=len(a))
  if target:d['target']=target
  gl['bufferViews'].append(d)
  blob.extend(a);blob.extend(b'\0'*(-len(blob)%4))
  return len(gl['bufferViews'])-1
 def acc(arr,typ='VEC3',code=5126,pos=False,nrm=False):
  id=view(arr.tobytes(),34963 if typ=='SCALAR' else 34962)
  info=dict(bufferView=id,componentType=code,type=typ,count=len(arr))
  if nrm:info['normalized']=True
  if pos:info.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
  gl['accessors'].append(info)
  return len(gl['accessors'])-1
 for idx,n in enumerate(mats):
  j=idx*3
  for suffix in ('','_normal','_orm'):
   k=n+suffix
   gl['images'].append(dict(name=k,bufferView=view(open('tmp/hd/'+k+'.jpg','rb').read()),mimeType='image/jpeg'))
   gl['textures'].append(dict(sampler=0,source=len(gl['textures'])))
  gl['materials'].append(dict(name=n,normalTexture={'index':j+1},occlusionTexture={'index':j+2},
     pbrMetallicRoughness={'baseColorTexture':{'index':j},'metallicRoughnessTexture':{'index':j+2},'metallicFactor':1.,'roughnessFactor':1.}))
 for name,(v,i,uv,codes,tags,ob) in data.items():
  color=np.empty((len(i)*3,4),'f')
  ob.data.color_attributes['Irradiance'].data.foreach_get('color',color.ravel())
  prim=[]
  me=ob.data
  me.calc_tangents(uvmap='UVMap')
  nr=np.empty((len(i)*3,3),'f')
  tan=np.empty((len(i)*3,3),'f')
  sign=np.empty(len(i)*3,'f')
  me.corner_normals.foreach_get('vector',nr.ravel())
  me.loops.foreach_get('tangent',tan.ravel())
  me.loops.foreach_get('bitangent_sign',sign)
  nr=nr[:,[0,2,1]];nr[:,2]*=-1
  tan=tan[:,[0,2,1]];tan[:,2]*=-1
  # Derivative fallback at mirrored miter corners where the Mikk average
  # cancels. Keep a unit orthogonal frame in the vertex data.
  bad=np.nonzero(np.linalg.norm(tan,axis=1)<.99)[0]
  for row in bad:
   j=row//3
   corners=v[i[j]][:,[0,2,1]]
   u,vv=np.linalg.solve(uv[j,1:]-uv[j,:1],corners[1:]-corners[:1])
   t=u-nr[row]*np.dot(nr[row],u)
   tan[row]=t/np.linalg.norm(t)
   sign[row]=np.sign(np.dot(np.cross(nr[row],tan[row]),vv))
  tan=np.column_stack((tan,sign))
  for mat in range(len(mats)):
   chosen=(matid(codes)==mat)
   if not np.any(chosen):continue
   p=v[i[chosen]][:,:,[0,2,1]]
   no=np.cross(p[:,1,:]-p[:,0,:],p[:,2,:]-p[:,0,:])
   lens=np.linalg.norm(no,axis=1)
   assert lens.min()>1.e-9,(name,mat,lens.min())
   no=nr[chosen.repeat(3)]
   tangents=tan[chosen.repeat(3)]
   uv0=uv[chosen].reshape(-1,2);uv0[:,1]=1-uv0[:,1]
   co=color.reshape(-1,3,4)[chosen].reshape(-1,4)[:,:3]
   stack=np.hstack([p.reshape(-1,3),no,uv0,co,tangents])
   rows,indices=np.unique(stack,axis=0,return_inverse=True)
   attr=dict(POSITION=acc(rows[:,:3],pos=True),NORMAL=acc(rows[:,3:6]),TEXCOORD_0=acc(rows[:,6:8],'VEC2'),COLOR_0=acc(np.maximum(14418,np.rint(np.column_stack((rows[:,8:11],np.ones(len(rows))))*65535.)).astype('<u2'),'VEC4',5123,nrm=True))
   attr['TANGENT']=acc(rows[:,11:15],'VEC4')
   long=len(rows)>65535
   prim.append(dict(attributes=attr,indices=acc(indices.flatten().astype('<u4' if long else '<u2'),'SCALAR',5125 if long else 5123),material=mat))
  me.free_tangents()
  gl['nodes'].append(dict(name=ob.name,mesh=len(gl['meshes'])))
  gl['meshes'].append(dict(name=ob.name,primitives=prim))
 gl['buffers'].append({'byteLength':len(blob)})
 j=json.dumps(gl,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
 with open('out/cv-map-south.glb','wb') as out:
  out.write(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(blob),len(j),0x4e4f534a))
  out.write(j);out.write(struct.pack('<II',len(blob),0x004e4942));out.write(blob)
 log('Exported',len(blob))
export()
views=[
 ((5.75,1.65,13.48),(-5.56,2.14,19.72),17),
 ((-3.64,1.65,17.52),(-5.69,1.65,20.47),18),
 ((2.1,4.65,10.6),(-3.91,2.88,18.9),19),
 ((-12.62,1.65,14.43),(-5.12,2.39,19.72),18),
 ((-25.83,-.85,16.57),(-20.4,-.13,18.56),19),
 ((-25.83,1.29,10.72),(-24.74,-.57,16.7),18),
 ((14.16,1.65,19.67),(25.54,2.14,19.42),18),
 ((26.7,1.65,11.14),(18.31,2.52,20.72),17),
 ((27.84,1.65,.47),(25.17,2.0,8.92),18),
 ((23.68,1.65,-8.42),(28.34,2.89,2.72),18),
 ((-11.6,28,1),(-10.28,1.75,16.5),-39.5),
 ((6.95,27,7),(19.6,2,6.5),-50.5)]
def renders():
 bg.inputs[0].default_value=(.53,.73,.95,1);bg.inputs[1].default_value=1.
 cam=bpy.data.cameras.new('Observer');o=bpy.data.objects.new('Observer',cam)
 sc.collection.objects.link(o);sc.camera=o
 cam.clip_start=.045;cam.clip_end=250
 sc.cycles.samples=8 if quick else 48
 sc.cycles.max_bounces=0
 sc.render.resolution_x=480 if quick else 796
 sc.render.resolution_y=270 if quick else 448
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 sc.render.use_compositing=False;sc.render.use_persistent_data=True
 # Additional inspection of the dispatch sash, outside the contact sheet.
 o.location=bc(16.94,1.65,18.69)
 o.rotation_euler=(Vector(bc(13.6,2.94,19.78))-o.location).to_track_quat('-Z','Y').to_euler()
 cam.lens=29
 sc.render.filepath=path('tmp/dispatch.png')
 bpy.ops.render.render(write_still=True)
 for idx,(p,r,lens) in enumerate(views):
  if idx==10:
   import bmesh
   for name,(v,i,uv,codes,tags,obj) in data.items():
    bm=bmesh.new();bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    cut=[f for j,f in enumerate(bm.faces) if tags[j]=='roof' or (name=='tunnel' and tags[j].startswith('cable')) or (name=='tunnel' and (f.calc_center_median().z>=3.19 or f.normal.z<-.89 or (f.calc_center_median().z>.74 and f.calc_center_median().z<2.76 and min(abs(f.calc_center_median().y-k) for k in [13,15])<.001 and f.normal.y>.8) or (f.calc_center_median().z>.74 and min(abs(f.calc_center_median().x-k) for k in [-19,-21])<.001 and f.normal.x>.8)))]
    bmesh.ops.delete(bm,geom=cut,context='FACES')
    bm.to_mesh(obj.data);bm.free()
   bg.inputs[0].default_value=(.042,.055,.069,1)
  if 'few' in args and idx not in (0,4,7,9):continue
  if lens<0:
   for name,(*_,obj) in data.items():
    obj.hide_render=((name in ('canal','dock'))!=(idx==11))
   cam.type='ORTHO';cam.ortho_scale=-lens
  else:cam.type='PERSP';cam.lens=lens
  o.location=bc(*p);o.rotation_euler=(Vector(bc(*r))-o.location).to_track_quat('-Z','Y').to_euler()
  sc.render.filepath=path('tmp/view%02i.png'%idx)
  bpy.ops.render.render(write_still=True)
 log('Renders ready')
if 'norender' not in args:renders()
