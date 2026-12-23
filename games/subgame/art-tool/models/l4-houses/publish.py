"""Serialize Blender's evaluated loop triangles, preserving the exact shared JPEG."""
from proof import *
import struct,hashlib
NAMES=['house-a','house-b','station','cabin','mast','bullwheel','sock']
assets=[a+t for a in NAMES for t in (['','-far'] if a in NAMES[:5] else [''])]
jpg=open('tmp/atlas.jpg','rb').read()
def glb(name,mesh):
 p,n,u,f,m=mesh
 def yaxis(p):return p[:,[0,2,1]]*[1,1,-1]
 # Keep UV seams; smooth the chamfers and the soft snow rolls.
 vp,gi=np.unique(p,axis=0,return_inverse=True)
 gi=gi.reshape(-1)
 counts=defaultdict(list)
 for i,j in enumerate(gi):counts[j].append(i)
 normals=n.copy()
 for d in counts.values():
  if len(d)<2:continue
  w=n[d]@n[d].T
  sm=(w>.53)@n[d]
  normals[d]=sm/np.maximum(np.linalg.norm(sm,axis=1,keepdims=True),1.e-8)
 vn=np.concatenate([yaxis(p),yaxis(normals.round(5)),u*[1,-1]+[0,1]],axis=1).astype('<f4')
 vn,inv=np.unique(vn,axis=0,return_inverse=True)
 idx=inv.reshape(-1)[f].astype('<u2')
 gl={'asset':{'version':'2.0','generator':'High Pass / Blender 5.1'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'hard'}],
  'meshes':[{'name':'hard','primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},'indices':3,'material':0}]}],
  'materials':[{'name':'set','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0},'extensions':{'KHR_materials_unlit':{}}}],
  'extensionsUsed':['KHR_materials_unlit'],'textures':[{'source':0,'sampler':0}],'samplers':[{'wrapS':33071,'wrapT':33071,'magFilter':9729,'minFilter':9987}],
  'images':[{'name':'Pass','mimeType':'image/jpeg','bufferView':4}],'accessors':[],'bufferViews':[]}
 raw=bytearray()
 def push(buf,target=0):
  view={'buffer':0,'byteOffset':len(raw),'byteLength':len(buf)}
  if target:view['target']=target
  gl['bufferViews'].append(view);raw.extend(buf);raw.extend(b'\0'*(-len(raw)%4))
 for i,(a,t) in enumerate([(vn[:,:3],'VEC3'),(vn[:,3:6],'VEC3'),(vn[:,6:],'VEC2'),(idx.reshape(-1),'SCALAR')]):
  acc={'bufferView':i,'componentType':5126 if i!=3 else 5123,'count':len(a),'type':t}
  if i==0:acc.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  gl['accessors'].append(acc);push(a.tobytes(),34963 if i==3 else 34962)
 push(jpg)
 gl['buffers']=[{'byteLength':len(raw)}]
 txt=json.dumps(gl,separators=(',',':')).encode()
 txt+=b' '*(-len(txt)%4)
 out=struct.pack('<4sIII4s',b'glTF',2,28+len(txt)+len(raw),len(txt),b'JSON')+txt+struct.pack('<I4s',len(raw),b'BIN\0')+raw
 open('out/m4-'+name+'.glb','wb').write(out)
def exported(name):
 buf=open('out/m4-'+name+'.glb','rb').read()
 length=struct.unpack_from('<I',buf,12)[0]
 gl=json.loads(buf[20:20+length])
 def sub(i):
  t=gl['bufferViews'][i];s=28+length+t['byteOffset']
  return buf[s:s+t['byteLength']]
 assert sub(4)==jpg
 def xyz(i):
  a=np.frombuffer(sub(i),'<f4').reshape(-1,3).astype(float)
  return a[:,[0,2,1]]*[1,-1,1]
 p=xyz(0);n=xyz(1)
 u=np.frombuffer(sub(2),'<f4').reshape(-1,2)*[1,-1]+[0,1]
 f=np.frombuffer(sub(3),'<u2').reshape(-1,3)
 assert np.isfinite(p).all() and u.min()>=0 and u.max()<=1 and np.max(abs(np.linalg.norm(n,axis=1)-1))<.0001
 nt=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
 area=np.linalg.norm(nt,axis=1)*.5
 assert min(area)>0
 # Backface culling uses the triangle plane, independent of the shading normal.
 ix=f.ravel()
 return p[ix],np.repeat(nt/(2*area[:,None]),3,axis=0),u[ix],np.arange(len(ix)).reshape(-1,3),None
def report():
 rows=[]
 for name in assets:
  glb(name,data(name));mesh=exported(name)
  triangles,shells=stats(name,mesh)
  limit=json.load(open('tmp/'+name+'.json'))['limit']
  assert triangles<=limit and (not name.endswith('far') or shells==1)
  rows.append(f'| m4-{name} | {triangles} / {limit} | {shells} |')
 open('out/notes.md','w').write('''# High Pass

One 1024 × 1024 JPEG, quality 96, shared byte for byte across all twelve GLBs. One unlit material `set` and one mesh `hard` per file. Shell counts use connected components after welding coincident positions across UV seams.

| Model | Triangles / limit | Shells |
| --- | ---: | ---: |
'''+ '\n'.join(rows)+'''

The sheet shows both sides at ground level. Below-ground skirts are present in the files. The far versions use small painted projections in the lower left of the same image.

The mast is the weakest distance change. Its lower frame becomes four crossed timbers and the railing disappears against sky. The station loses its thin roof rails at distance. The cabin fork reads as one grip at distance. The 60 m comparison shows these changes. I also see mirrored brushwork on long walls. Some near-model joints still overlap at timber braces, hardware and attached trim. I cannot certify the 2 cm clearance at every joint.

Rebuild with `node blender.mjs make.py` in the project directory.
''')
atlas=np.asarray(Image.open('tmp/atlas.jpg'))
bg=(251,246,232)
def paintview(name,angle,pitch,w,h,zoom=.94,aa=2,mesh=None):
 p,n,u,f,m=mesh or exported(name)
 ground=name.startswith(('house','station','mast'))
 img=raster((p,n,u,f,m),atlas,angle,pitch,(w,h),bg=bg,zoom=zoom,aa=aa,ground=ground)
 if ground:
  # Soft grounding shadow under the object, outside its painted surface
  a=np.array(img);mask=np.linalg.norm(a.astype(float)-bg,axis=-1)>6
  bottom=h-np.argmax(mask[::-1],axis=0)
  shadow=Image.new('L',(w,h))
  draw=ImageDraw.Draw(shadow)
  for x,z in enumerate(bottom):
   if 1<z<h and z>h*.77:draw.line((x,z-h*.045,x,z+h*.006),fill=78,width=1)
  fog=shadow.filter(ImageFilter.GaussianBlur(max(2,w*.009)))
  a=np.where(mask[:,:,None],a,a+(np.array([88,55,38])-bg)*np.asarray(fog)[:,:,None]/255)
  img=Image.fromarray(np.uint8(a.clip(0,255)))
 return img
def sheet():
 heights=[493,511,567,454,495]
 H=sum(heights)+570
 sheet=Image.new('RGB',(1600,H),bg);draw=ImageDraw.Draw(sheet)
 ink='#294361';red='#9b412a';line='#c6ac81'
 def label(x,y,s,z,color=ink,anchor='lt',stroke=0):
  draw.text((x,y),s,fill=color,font=ImageFont.load_default(size=z),anchor=anchor,stroke_width=stroke)
 def rule(y):
  draw.line((43,y,1557,y),fill=line,width=2);draw.line((43,y,106,y),fill=red,width=5)
 label(44,38,'High Pass',57,ink,stroke=1)
 label(354,60,'V I L L A G E    &    C A B L E   R A I L W A Y',19)
 label(1555,59,'UNLIT     /     SHARED 1024 PX ATLAS',20,ink,'rt')
 y=123
 for j,name in enumerate(NAMES[:5]):
  rule(y);label(46,y+21,f'0{j+1}',22,red);label(121,y+18,'m4-'+name,29,'#46332e')
  label(1349,y+22,'m4-'+name+'-far',23,ink,'mt')
  h=heights[j]
  draw.line((1140,y+13,1140,y+h-14),fill=line,width=1)
  for k,(a,b) in enumerate([[(27,11),(-142,17)],[(27,11),(-145,16)],[(27,12),(-145,16)],[(44,15),(-117,7)],[(25,10),(-125,20)]][j]):
   img=paintview(name,a,b,550,h-53,.965)
   sheet.paste(img,(31+552*k,y+51))
   fh=(h-52)//2
   img=paintview(name+'-far',a,b,397,fh,.925,aa=3)
   sheet.paste(img,(1150,y+48+k*fh))
  y+=h
 rule(y)
 for j,name in enumerate(NAMES[5:]):
  x=j*780
  label(x+46,y+23,f'0{j+6}',22,red);label(x+118,y+18,'m4-'+name,29,'#46332e')
  for k,(a,b) in enumerate(([(-15,57),(139,-27)] if j==0 else [(-22,12),(154,15)])):
   sheet.paste(paintview(name,a,b,378,340,.93,aa=3),(40+x+378*k,y+54))
 draw.line((800,y+10,800,y+392),fill=line,width=1)
 rule(y+399)
 sheet.save('out/sheet.png',optimize=True)
 sheet.resize((960,int(H*.6)),Image.Resampling.LANCZOS).save('tmp/sheet.png')
if __name__=='__main__' and (len(sys.argv)==1 or 'publish' in sys.argv):
 report();sheet()
