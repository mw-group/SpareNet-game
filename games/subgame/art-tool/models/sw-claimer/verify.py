"""Read the shipped glTF bytes independently of Blender's pose evaluator."""
import numpy as np
import json,struct,io
from PIL import Image
def load(fn):
    f=open(fn,'rb').read()
    n=struct.unpack_from('<I',f,12)[0]
    g=json.loads(f[20:20+n])
    def view(i):
        b=g['bufferViews'][i]
        k=b.get('byteOffset',0)+28+n
        return f[k:k+b['byteLength']]
    def acc(i):
        a=g['accessors'][i]
        return np.frombuffer(view(a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    return g,view,acc
h,_,ha=load('refs/sw-hero.glb')
g,b,a=load('out/sw-claimer.glb')
ns=g['nodes']
S=g['skins'][0]
ids=S['joints']
assert all(ns[j]==h['nodes'][j] for j in ids) and ids==h['skins'][0]['joints']
inv=a(S['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
assert np.array_equal(inv.ravel(),ha(h['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).ravel())
assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
tex=np.array(Image.open(io.BytesIO(b(g['images'][0]['bufferView']))).convert('RGB'))
assert tex.shape==(1024,1024,3) and not np.any(np.ptp(tex,axis=2))
print('Rig matches. Grayscale JPEG verified.')
m={}
total=0
for obj in g['meshes']:
 p=obj['primitives'][0]
 n=obj['name']
 tri=a(p['indices']).size//3
 total+=tri
 d={k:a(i) for k,i in p['attributes'].items()}
 assert set(d)==set(['POSITION','TEXCOORD_0','NORMAL','JOINTS_0','WEIGHTS_0'])
 assert np.allclose(np.linalg.norm(d['NORMAL'],axis=1),1,atol=1e-4)
 J=d['JOINTS_0'];W=d['WEIGHTS_0']
 assert np.allclose(W.sum(axis=1),1)
 used={ns[ids[i]]['name'] for i in J[W>0]}
 print(n,tri,'triangles',np.max((W>0).sum(1)),'influences',len(used) if n=='body' else used)
 m[n]=(np.column_stack((d['POSITION'],np.ones(len(W)))),J,W)
assert total<=3400
def trs(q):
 x,y,z,w=np.array(q).T
 return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]]).transpose(2,0,1)
def pts(name,transform):
 p,j,w=m[name]
 return np.einsum('tvkij,vj,vk->tvi',transform[:,j,:3,:],p,w,optimize=True)
expected=dict(stay=180,talk=120,flinch=36,lifts=90,holds=150,talk2=120)
assert [i['name'] for i in g['animations']]==list(expected)
clips={}
for act in g['animations']:
 n=act['name'];nf=expected[n]+1
 r={}
 for c in act['channels']:
    i,p=c['target']['node'],c['target']['path']
    s=act['samplers'][c['sampler']]
    assert s['interpolation']=='LINEAR'
    assert np.allclose(a(s['input']).ravel()*30,np.arange(nf))
    r[i,p]=a(s['output']).astype(float)
 assert all((i,'rotation') in r for i in ids)
 glob={}
 for ii,i in enumerate(ids):
    node=ns[i]
    mat=np.tile(np.eye(4),(nf,1,1))
    mat[:,:3,:3]=trs(r[i,'rotation'])@np.diag(node.get('scale',[1]*3))
    mat[:,:3,3]=r.get((i,'translation'),node.get('translation',[0,0,0]))
    parent=next((j for j in ids if i in ns[j].get('children',())),None)
    glob[i]=mat if not parent else glob[parent]@mat
 T=np.stack([glob[j] for j in ids],axis=1)@inv
 clips[n]=T
 assert np.allclose(T[:,0],T[0,0])
 if n not in ('flinch','lifts'):
    assert np.allclose(T[0],T[-1]) and np.allclose(T[1],T[-2],atol=1e-6)
 p,j,w=m['body'];feet=np.where(p[:,1]<.011)[0]
 shoe=np.einsum('tvkij,vj,vk->tvi',T[:,j[feet],:3,:],p[feet],w[feet])
 planted=np.ones(len(feet),bool)
 if n in ('flinch','holds'):planted=p[feet,0]<0
 slip=np.linalg.norm(shoe[:,planted]-shoe[0,planted],axis=-1).max()
 print(n,'planted slip mm',round(slip*1000,4))
 assert slip<.005
 if n=='lifts':
    u,v=[pts(x,T[36:37])[0] for x in ('block','load')]
    error=np.linalg.norm(u[:,None,:]-v[None,:,:],axis=2).min(1).max()
    print('Switch max error mm',round(error*1000,4))
    assert error<.0001 and np.allclose(np.ptp(u,axis=0),.30) and np.allclose((u.max(0)+u.min(0))*.5,[0,.15,.55],atol=1e-5)
for n,i,p,k in [('talk',0,'lifts',0),('talk',0,'flinch',0),('talk',0,'flinch',-1),('lifts',-1,'holds',0),('holds',0,'talk2',0)]:
 assert np.allclose(clips[n][i],clips[p][k],atol=1e-6)
print('Verified',total,'triangles and',sum(expected.values())+6,'samples')
