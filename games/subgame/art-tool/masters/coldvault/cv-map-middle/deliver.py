"""Encode evaluated room meshes as static glTF and place matching gameplay props."""
from pathlib import Path
import json,struct,math
import numpy as np
import geo
out=Path('out');out.mkdir(exist_ok=True)
path=out/'cv-map-middle.glb'
def serialize(obs,grade):
 g={'asset':{'version':'2.0','generator':'Blender 5.1 / West intake'},'scene':0,'scenes':[{'nodes':[]}],
 'nodes':[],'meshes':[],'materials':[],'textures':[],'images':[],'bufferViews':[],'accessors':[],
 'samplers':[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)]}
 buf=bytearray()
 def block(b,target=None):
  view={'buffer':0,'byteLength':len(b),'byteOffset':len(buf)}
  if target:view['target']=target
  g['bufferViews'].append(view);buf.extend(b);buf.extend(b'\0'*(-len(b)%4))
  return len(g['bufferViews'])-1
 def access(a,kind,pos=False):
  flags={}
  if kind=='SCALAR':
   typ=5123 if a.max()<65535 else 5125;data=a.astype('<u2' if typ==5123 else '<u4')
  elif a.dtype==np.uint8:
   flags['normalized']=True;typ=5121;data=a
  else:
   data=a.astype('<f4');typ=5126
   if pos:flags.update(min=data.min(axis=0).tolist(),max=data.max(axis=0).tolist())
  vi=block(data.tobytes(),34963 if kind=='SCALAR' else 34962)
  g['accessors'].append(dict(type=kind,count=len(data),componentType=typ,bufferView=vi,**flags))
  return len(g['accessors'])-1
 for mi,title in enumerate(geo.art):
  i=len(g['textures'])
  for suffix in ('','_normal','_orm'):
   vi=block(Path('tmp/finish/'+title+suffix+'.jpg').read_bytes())
   g['images'].append(dict(name=title+suffix,bufferView=vi,mimeType='image/jpeg'))
   g['textures'].append(dict(source=len(g['images'])-1,sampler=0))
  g['materials'].append(dict(name=title,pbrMetallicRoughness=dict(baseColorTexture=dict(index=i),metallicRoughnessTexture=dict(index=i+2)),normalTexture=dict(index=i+1),occlusionTexture=dict(index=i+2)))
 for room,obj in obs.items():
  mesh=obj.data
  g['scenes'][0]['nodes'].append(len(g['nodes']))
  g['nodes'].append(dict(name=obj.name,mesh=len(g['meshes'])))
  ps=[];g['meshes'].append(dict(name=obj.name,primitives=ps))
  def read(ar,k,n,dtype='f'):
   x=np.empty(len(ar)*n,dtype=dtype)
   ar.foreach_get(k,x)
   return x.reshape(len(ar),n)
  def convert(a):return a[:,[0,2,1]]*np.array([1,1,-1],dtype='f')
  v=convert(read(mesh.vertices,'co',3))
  tri=read(mesh.loops,'vertex_index',1,'i').reshape(-1,3)
  uv=read(mesh.uv_layers.active.data,'uv',2);uv[:,1]=1-uv[:,1]
  mesh.calc_tangents(uvmap='UVMap')
  nrm=convert(read(mesh.corner_normals,'vector',3)).round(6)
  tangents=convert(read(mesh.loops,'tangent',3))
  # V changes sign between Blender and glTF
  tw=-read(mesh.loops,'bitangent_sign',1)
  tangents-=np.sum(tangents*nrm,axis=1)[:,None]*nrm
  length=np.linalg.norm(tangents,axis=1)
  for j in np.where(length<.01)[0]:
   tangents[j]=np.cross(nrm[j],np.eye(3)[abs(nrm[j]).argmin()])
  tangents/=np.linalg.norm(tangents,axis=1)[:,None]
  tg=np.column_stack([tangents,np.where(tw<0,-1.,1.)]).round(6)
  mi=read(mesh.polygons,'material_index',1,'i').ravel()
  co=np.column_stack((grade[room],np.full(len(mesh.loops),255,dtype=np.uint8)))
  for i in sorted(set(mi.tolist())):
   mask=(mi==i)
   sel=mask.repeat(3)
   p=v[tri[mask].ravel()]
   n=nrm[sel];tan=tg[sel]
   u,c=uv[sel],co[sel]
   _,ix,indices=np.unique(np.column_stack([p,n,u,c,tan]),axis=0,return_index=True,return_inverse=True)
   at=dict(POSITION=access(p[ix],'VEC3',True),NORMAL=access(n[ix],'VEC3'),TANGENT=access(tan[ix],'VEC4'),TEXCOORD_0=access(u[ix],'VEC2'),COLOR_0=access(c[ix],'VEC4'))
   ps.append(dict(attributes=at,material=i,indices=access(indices.reshape(-1),'SCALAR')))
 g['buffers']=[dict(byteLength=len(buf))]
 js=json.dumps(g,separators=(',',':')).encode()
 js+=b' '*(-len(js)%4)
 path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(buf),len(js),0x4e4f534a)+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def places(bulbs,tubes):
 rows=[]
 def place(model,x,y,z,yaw,note):
  rows.append(dict(model=model,x=round(x,4),y=round(y,4),z=round(z,4),yaw=yaw,note=note))
 covers={11:'barrier',12:'booth',27:'pallets',28:'cable-drum',50:'sandbags',51:'crate-steel',
 164:'pallets',165:'pump',166:'crate-low',167:'tank',168:'barrier'}
 for i,model in covers.items():
  s=geo.plan['solids'][i];(a,b,c),(d,e,f)=s['min'],s['max']
  place(model,(a+d)/2,b,(c+f)/2,90 if f-c>d-a else 0,
   '%s. Match world footprint %.2f x %.2f m, height %.2f m.'%(s['object'],d-a,f-c,e-b))
 for k,(x,y,z) in enumerate(bulbs):
  yaw=0
  if k in (6,):yaw=90
  elif k==7:yaw=270
  elif k in (8,9):
   yaw=0 if z>0 else 180
  elif k in (10,11):yaw=270 if x<0 else 90
  elif k>=12:yaw=180 if z<0 else 0
  place('lamp-cage' if k not in range(6,16) else 'lamp',x,y,z,yaw,('Overhead cage' if k<6 or k>15 else 'Wall arm')+'. Warm bulb centre matches bake.')
 for x,y,z in tubes:place('tube-lamp',x,y,z,0,'Transverse green-white tube below '+('bridge canopy.' if y>3 else 'bridge deck.'))
 for x,angle in [(3.15,270),(6.05,90)]:
  for u,v in [(-5.9,-2.25),(-1.95,1.95),(2.25,5.9)]:
   place('window',x,3.92,(u+v)/2,angle,'Wired glass. Sill centre, %.2f m span by 1.2845 m under fixed transom. Fit behind existing stiles. Preserve sightlines and shots.'%(v-u))
 for side in (-1,1):
  place('rail',-1.5,1.5,6.27*side,0,'Inside edge. Follow ramp from x -4.50 to 1.50, rise 3 m. Anchor at mid-run.')
  place('rail',2.21,3,6.27*side,0,'Short level return on landing. Stop at bridge post, 1.42 m run.')
  place('door-double',4.6,3,9.87*side,180 if side<0 else 0,'Bridge to gallery. Open against return, keep 3.20 m clear.')
 place('shutter',-25,2.6,-9.51,180,'Rolled above the office opening. Clear span 4 m.')
 place('gate',-25,2.6,9.51,0,'Fully raised over the descent to the pipe tunnel. Clear span 4 m.')
 place('camera',-22.21,4.32,5.29,310,'Look down the parking stalls.')
 place('siren',-22.19,4.28,8.02,270,'Above switch entrance.')
 place('extinguisher',-14.15,.37,-5.27,270,'Wall bracket on the switch side of the opening.')
 place('extinguisher',14.15,.37,5.27,90,'Wall bracket on the sluice side of the opening.')
 place('camera',6.72,5.82,-8.23,219,'Survey the hoist and both ramp approaches.')
 for x,z in [(-29.77,-7.7),(-29.78,3.72),(-29.76,4.4),(-20.74,8.76),(20.69,-8.68)]:
  place('scrub',x,0,z,round(abs(x*z)*17)%360,'Sparse dry tufts at retaining wall. Keep inside 0.2 m radius.')
 (out/'places.json').write_text(json.dumps(rows,indent=2)+'\n')
 return rows
