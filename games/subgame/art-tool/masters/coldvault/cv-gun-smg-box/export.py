from rig import *
from copy import deepcopy
def build(vmodel,local):
 gl={'asset':{'version':'2.0','generator':'Blender 5.1 / Canyon Station'},'scene':0,'scenes':[{'nodes':[0] if vmodel else []}],'nodes':deepcopy(nodes) if vmodel else [],'meshes':[],'materials':[{'name':'Cold oxide','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2}},'normalTexture':{'index':1},'occlusionTexture':{'index':2}}],'textures':[{'source':i} for i in range(3)],'images':[],'accessors':[],'bufferViews':[]}
 buf=bytearray()
 def write(b):
  while len(buf)%4:buf.append(0)
  gl['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b)));buf.extend(b);return len(gl['bufferViews'])-1
 def put(a,typ='VEC3',kind=5126,ext=False):
  a=np.array(a,dtype={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[kind])
  data=dict(bufferView=write(a.tobytes()),count=len(a),type=typ,componentType=kind)
  if ext:
   data['min']=a.reshape(len(a),-1).min(0).tolist();data['max']=a.reshape(len(a),-1).max(0).tolist()
  gl['accessors'].append(data);return len(gl['accessors'])-1
 if vmodel:
  gl['skins']=deepcopy(arms['skins']);gl['skins'][0]['inverseBindMatrices']=put(bind,'MAT4')
  gl['animations']=[]
  for name,(p,q) in local.items():
   sam=[];ch=[]
   tin=put(np.arange(len(q))/30,'SCALAR',ext=True)
   for j in range(49):
    for path,d,typ in [('translation',p,'VEC3'),('rotation',q,'VEC4')]:
     ch.append(dict(sampler=len(sam),target=dict(node=j,path=path)))
     sam.append(dict(input=tin,output=put(d[:,j],typ),interpolation='LINEAR'))
   gl['animations'].append(dict(name=name,channels=ch,samplers=sam))
 for t in ['BaseColor','Normal','ORM']:
  gl['images'].append(dict(name=t,mimeType='image/jpeg',bufferView=write(open('tmp/'+t+'.jpg','rb').read())))
 g=pickle.load(open('tmp/'+('view' if vmodel else 'world')+'.pkl','rb'))
 # Batch fasteners and rigid fittings by assembly without merging moving parts.
 assemblies={
  "receiver":"shell stud00 stud01 stud02 stud03",
  "barrel":"jacket collar lip",
  "cover":"cover crown",
  "backplate":"heel heelplug stud04 stud05",
  "lower":"bridge stud06 stud07 stud08 stud09 stud10 stud11",
  "grip":"handle binding",
  "magazine":"magazine shoe",
  "foreguard":"foreguard swivel",
  "stock":"hinge wire0 wire1 butt ferrule0 ferrule1",
  "sights":"notch hood windage",
  "sling":"sling buckle tongue"
 }
 titles={part:label for label,names in assemblies.items() for part in names.split()}
 groups={}
 for a in g:
  key=titles.get(a['name'],a['name']) if vmodel else 'body' 
  groups.setdefault(key,[]).append(a)
 for group,items in groups.items():
  if vmodel:assert len(set(item['bone'] for item in items))==1
  name='gun-'+group if vmodel else 'w-smg-box'
  corners=np.vstack([np.column_stack([a['pos'][a['tri']].reshape(-1,3),a['norm'].reshape(-1,3),a['uv'].reshape(-1,2)]) for a in items])
  vals,idx=np.unique(corners,axis=0,return_inverse=True)
  pos=(vals[:,:3]+(rest[38] if vmodel else 0))@C*.001
  attr={'POSITION':put(pos,ext=True),'NORMAL':put(vals[:,3:6]@C),'TEXCOORD_0':put(vals[:,6:8],'VEC2')}
  node={'name':name,'mesh':len(gl['meshes'])}
  if vmodel:
   j=ids[items[0]['bone']];attr['JOINTS_0']=put(np.tile([j,0,0,0],(len(vals),1)),'VEC4',5121);attr['WEIGHTS_0']=put(np.tile([1.,0,0,0],(len(vals),1)),'VEC4')
   node['skin']=0
  gl['meshes'].append(dict(name=name,primitives=[dict(attributes=attr,indices=put(idx.ravel(),'SCALAR',5123 if len(vals)<65536 else 5125),material=0)]))
  gl['scenes'][0]['nodes'].append(len(gl['nodes']));gl['nodes'].append(node)
 while len(buf)%4:buf.append(0)
 gl['buffers']=[{'byteLength':len(buf)}]
 jb=json.dumps(gl,separators=(',',':')).encode()
 while len(jb)%4:jb+=b' '
 target='out/'+('vm' if vmodel else 'w')+'-smg-box.glb'
 with open(target,'wb') as f:
  f.write(struct.pack('<4sIII4s',b'glTF',2,len(buf)+len(jb)+28,len(jb),b'JSON'));f.write(jb);f.write(struct.pack('<I4s',len(buf),b'BIN\0'));f.write(buf)
 print(target,os.stat(target).st_size,'bytes',sum(len(a['tri']) for a in g),'triangles')
if __name__=='__main__':
 local,absolute=tracks()
 build(True,local);build(False,local)
