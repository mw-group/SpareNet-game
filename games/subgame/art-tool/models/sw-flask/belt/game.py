# The file for the game, soulwork/assets/models/flask.glb: one mesh for each way the bottle is seen (one draw), without the knots, picture 256. Then art/faint.mjs.
import io; from g import *; from PIL import Image
j,b=load('sw-flask.glb'); out=bytearray(); v=[]; ac=[]
def put(a,t,ct,target):
    while len(out)%4: out.append(0)
    v.append({'buffer':0,'byteOffset':len(out),'byteLength':a.nbytes,'target':target}); out.extend(a.tobytes()); x={'bufferView':len(v)-1,'componentType':ct,'count':len(a),'type':t}
    if t=='VEC3': x['min']=[float(q) for q in a.min(0)]; x['max']=[float(q) for q in a.max(0)]
    ac.append(x); return len(ac)-1
def get(n): p=next(m for m in j['meshes'] if m['name']==n)['primitives'][0]; return [acc(j,b,p['attributes'][k]) for k in('POSITION','NORMAL','TEXCOORD_0')]+[acc(j,b,p['indices'])[:,0].astype(int)]
M=[]
for name,parts in (('full',['flask']),('dry',['dry']),('full-cord',['flask','sling']),('dry-cord',['dry','sling'])):
    P=[];n=0
    for q in map(get,parts): P.append(q[:3]+[q[3]+n]); n+=len(q[0])
    c=[np.concatenate(x) for x in zip(*P)]; M.append({'name':name,'primitives':[{'attributes':{'POSITION':put(c[0].astype('<f4'),'VEC3',5126,34962),'NORMAL':put(c[1].astype('<f4'),'VEC3',5126,34962),'TEXCOORD_0':put(c[2].astype('<f4'),'VEC2',5126,34962)},'indices':put(c[3].astype('<u2'),'SCALAR',5123,34963),'material':0}]}); print(name,len(c[3])//3)
i=j['bufferViews'][j['images'][0]['bufferView']]; o=i.get('byteOffset',0); s=io.BytesIO(); Image.open(io.BytesIO(bytes(b[o:o+i['byteLength']]))).resize((256,256),Image.LANCZOS).save(s,'JPEG',quality=90); 
while len(out)%4: out.append(0)
v.append({'buffer':0,'byteOffset':len(out),'byteLength':len(s.getvalue())}); out.extend(s.getvalue())
g={'asset':{'version':'2.0'},'extensionsUsed':['KHR_materials_unlit'],'scene':0,'scenes':[{'nodes':[0,1,2,3]}],'nodes':[{'name':m['name'],'mesh':k} for k,m in enumerate(M)],'meshes':M,'materials':[{'name':'Dew','extensions':{'KHR_materials_unlit':{}},'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1}}],'textures':[{'source':0,'sampler':0}],'samplers':[{'magFilter':9729,'minFilter':9987}],'images':[{'name':'sw-flask','bufferView':len(v)-1,'mimeType':'image/jpeg'}],'buffers':[{}],'bufferViews':v,'accessors':ac}
save('flask.glb',g,out); print(len(out))
