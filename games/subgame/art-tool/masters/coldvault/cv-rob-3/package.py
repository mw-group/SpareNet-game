import struct,os,json,pickle,copy,io
import numpy as np
from PIL import Image
def read(path):
 with open(path,'rb') as f:
  f.seek(12); n=struct.unpack('<I',f.read(4))[0];f.read(4);g=json.loads(f.read(n));f.read(8);b=f.read()
 return g,b
def write(path,g,data):
 def chunk(tag,data):return struct.pack('<I4s',len(data),tag)+data
 g['buffers']=[dict(byteLength=len(data))]
 hdr=json.dumps(g,separators=(',',':')).encode()
 hdr+=b' '*(-len(hdr)%4)
 body=chunk(b'JSON',hdr)+chunk(b'BIN\0',data)
 open(path,'wb').write(struct.pack('<4sII',b'glTF',2,12+len(body))+body)
def cap_seam(points,faces):
 # Close triangular pinholes where reduction meets the knit crown meridian
 from collections import defaultdict
 edges=defaultdict(list);indices=defaultdict(list)
 for i,(p,*_) in enumerate(points):indices[p].append(i)
 for f in faces:
  for a,b in zip(f,f[1:]+f[:1]):
   x=points[a][0];y=points[b][0]
   if min(x[2],y[2])>1.7:edges[tuple(sorted((x,y)))].append((y,x))
 border=dict(seq[0] for seq in edges.values() if len(seq)==1)
 seen=set()
 for x,y in border.items():
  z=border.get(y)
  if z and border.get(z)==x and x not in seen:
   face=[min(indices[v],key=lambda a:points[a][2][0]) for v in [x,y,z]]
   faces.append(face);seen.update([x,y,z])
def save(far):
 ref,raw=read('refs/cv-moves.glb')
 g={k:copy.deepcopy(ref[k]) for k in ['nodes','skins','scenes','scene']}
 g['asset']=dict(version='2.0',generator='Canyon Vault / Blender 5.1 / Quarry')
 g['nodes'][0]['scale']=[1.9/1.78]*3
 g.update(accessors=[],bufferViews=[],materials=[],images=[],textures=[])
 data=bytearray()
 def view(s):
  g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(s)))
  data.extend(s);data.extend(b'\0'*(-len(data)%4))
  return len(g['bufferViews'])-1
 def accessor(arr,ctype=5126,bounds=False):
  a=np.array(arr,dtype={5126:'<f',5123:'<H',5121:'u1'}[ctype])
  rec=dict(bufferView=view(a.tobytes()),componentType=ctype,count=len(a),type='SCALAR' if a.ndim==1 else 'VEC'+str(a.shape[1]))
  if bounds:rec.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  g['accessors'].append(rec)
  return len(g['accessors'])-1
 used={}
 def preserve(idx):
  if idx not in used:
   a=ref['accessors'][idx].copy();v=ref['bufferViews'][a['bufferView']];start=v.get('byteOffset',0)
   a['bufferView']=view(raw[start:start+v['byteLength']])
   used[idx]=len(g['accessors']);g['accessors'].append(a)
  return used[idx]
 skin=g['skins'][0];skin['inverseBindMatrices']=preserve(skin['inverseBindMatrices'])
 names=[g['nodes'][j]['name'] for j in skin['joints']]
 if not far:
  g['animations']=copy.deepcopy(ref['animations'])
  for anim in g['animations']:
   for s in anim['samplers']:
    for k in ('input','output'):s[k]=preserve(s[k])
 parts=pickle.load(open('tmp/'+('far' if far else 'main')+'.mesh','rb'))
 primitives=[]
 def send(points,tri,mat):
  xyz,norm,uv,tan,ws=zip(*points)
  def axis(arr):
   a=np.asarray(arr)
   return np.stack([a[:,0],a[:,2],-a[:,1]],-1)
  joints=[];weights=[]
  for w in ws:
   j,k=zip(*w)
   joints.append([names.index(n) for n in j]+[0]*(4-len(j)))
   weights.append([v/sum(k) for v in k]+[0]*(4-len(k)))
  # right-handed basis conversion from Blender Z up to glTF Y up
  attr=dict(POSITION=accessor(axis(xyz),bounds=True),NORMAL=accessor(axis(norm)),TEXCOORD_0=accessor(uv),TANGENT=accessor(np.column_stack([axis(tan),np.asarray(tan)[:,3]])),JOINTS_0=accessor(joints,5121),WEIGHTS_0=accessor(weights))
  primitives.append(dict(attributes=attr,indices=accessor(np.array(tri).flatten(),5123),material=mat))
 if far:
  points=[];indices=[]
  for mat,(pts,tris) in enumerate(parts):
   if mat:cap_seam(pts,tris)
   indices.extend((np.asarray(tris)+len(points)).tolist())
   for p,n,(u,v),a,w in pts:
    u,v=[min(.997,max(.003,t)) for t in (u,v)]
    if p[2]<.003:p=(p[0],p[1],max(0.,p[2]-.001))
    points.append((p,n,(u,v*.25+.75 if mat else v*.75),a,w))
  send(points,indices,0)
 else:
  for mat,(pts,tri) in enumerate(parts):send(pts,tri,mat)
 g['meshes']=[dict(name='body',primitives=primitives)]
 for name in ['body'] if far else ['body','head']:
  def image(kind):
   path=lambda s:'tmp/'+s+'_'+kind+'.jpg'
   if far:
    im=Image.new('RGB',(1024,1024))
    for s,y,h in [('body',0,768),('head',768,256)]:
     im.paste(Image.open(path(s)).resize((1024,h),Image.Resampling.LANCZOS),(0,y))
    out=io.BytesIO();im.save(out,format='JPEG',quality=95,subsampling=0);blob=out.getvalue()
   else:blob=open(path(name),'rb').read()
   i=len(g['images']);g['images'].append(dict(name=name+'_'+kind,bufferView=view(blob),mimeType='image/jpeg'));g['textures'].append(dict(source=i))
   return dict(index=i)
  C,N,O=[image(k) for k in ['color','normal','orm']]
  g['materials'].append(dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=C,metallicRoughnessTexture=O),normalTexture=N,occlusionTexture=O))
 path='out/cv-rob-3'+('-far' if far else '')+'.glb'
 write(path,g,data)
 print(path,os.path.getsize(path))
if __name__=='__main__':save(False);save(True)
