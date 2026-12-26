"""Independent GLB check. Evaluate skeleton and skin in glTF coordinates, including inter-frame contact."""
import sys,json,struct,numpy as np,math,io
from PIL import Image
from collections import Counter
data=open('out/sw-household.glb','rb').read()
size=struct.unpack_from('<I',data,12)[0]
g=json.loads(data[20:20+size]); buf=data[28+size:]
def read(i):
    a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
    t={5126:'f4',5125:'u4',5123:'u2',5121:'u1'}[a['componentType']]
    return np.frombuffer(buf,dtype=t,count=b['byteLength']//np.dtype(t).itemsize,offset=b.get('byteOffset',0)).reshape((a['count'],-1)).astype(float)
def trs(node):
    x,y,z,w=node.get('rotation',[0,0,0,1])
    m=np.eye(4)
    m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+y*w)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-y*w),2*(y*z+w*x),1-2*(x*x+y*y)]])*node.get('scale',[1,1,1])
    m[:3,3]=node.get('translation',[0,0,0])
    return m
assert len(g['images'])==len(g['textures'])==1
view=g['bufferViews'][g['images'][0]['bufferView']]
im=Image.open(io.BytesIO(buf[view['byteOffset']:view['byteOffset']+view['byteLength']]))
assert im.format=='JPEG' and im.size==(1024,1024)
assert 'cameras' not in g and not g.get('extensionsUsed')
nodes=g['nodes'];skin=g['skins'][0];joints=skin['joints']
ib=read(skin['inverseBindMatrices']).reshape((-1,4,4)).transpose(0,2,1)
print('mesh names',[o['name'] for o in g['meshes']])
tri=0;foot={};pts=[];uv=0
for ob in g['meshes']:
    for p in ob['primitives']:
        a={k:read(i) for k,i in p['attributes'].items()}
        assert set(a)==set(['POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'])
        assert np.abs(a['WEIGHTS_0'].sum(1)-1).max()<.0001
        assert np.abs(np.linalg.norm(a['NORMAL'],axis=1)-1).max()<.0001
        pos=a['POSITION'];pts.append(pos)
        idx=read(p['indices']).astype(int).reshape(-1,3);tri+=len(idx)
        u,v,w=a['TEXCOORD_0'][idx].transpose(1,0,2)
        uv+=abs((v[:,0]-u[:,0])*(w[:,1]-u[:,1])-(v[:,1]-u[:,1])*(w[:,0]-u[:,0])).sum()*.5
        if ob['name'].startswith('leg'):
            for name in (['legB1','legB2'] if ob['name']=='legsB' else [ob['name']]):
                j=a['JOINTS_0'].astype(int)
                names=np.array([nodes[q]['name'] for q in joints])
                ids=(names[j[:,0]]==name+'c')&(pos[:,1]<.001)
                foot[name]=(j[ids],a['WEIGHTS_0'][ids],np.c_[pos[ids],np.ones(sum(ids))])
print('tri',tri,'extent',np.vstack(pts).min(0),np.vstack(pts).max(0),'mapped area',uv,'materials',len(g['materials']),'textures',g['textures'])
for act in g['animations']:
    pairs=[];times=None
    seam=0;dv=0
    for c in act['channels']:
        sam=act['samplers'][c['sampler']];ts=read(sam['input']).ravel()
        values=read(sam['output'])
        assert sam['interpolation']=='LINEAR'
        i=c['target']['node']
        if nodes[i]['name']=='root':assert np.max(np.abs(values-values[0]))<1e-6
        if times is None:times=ts
        assert len(times)==len(ts)
        pairs.append((i,c['target']['path'],values))
        seam=max(seam,np.abs(values[0]-values[-1]).max())
        dv=max(dv,np.abs(values[1]+values[-2]-2*values[0]).max())
    print(act['name'],len(times),times[-1], 'loop err',seam,'slope err',dv)
    def evaluate(t):
        cur=[n.copy() for n in nodes]
        for i,k,v in pairs:
            j=int(t);b=t-j
            u=v[min(j+1,len(v)-1)]
            val=v[j]*(1-b)+u*b
            if k=='rotation':
                dot=float(v[j]@u)
                if dot<0:u=-u
                if abs(dot)<.999999:
                    phi=math.acos(abs(dot))
                    val=(v[j]*math.sin((1-b)*phi)+u*math.sin(b*phi))/math.sin(phi)
            cur[i][k]=val/np.linalg.norm(val) if k=='rotation' else val
        m=[trs(n) for n in cur]
        def rec(i):
            for child in nodes[i].get('children',[]):m[child]=m[i]@m[child];rec(child)
        for i in g['scenes'][0]['nodes']:rec(i)
        return np.stack([m[q] for q in joints])@ib
    if act['name']=='walk':
        err=0;plant=0;floor=0;distance=0;worst=''
        hist={n:[] for n in foot};nmin=6
        for tick in range(193):
            t=tick/4;M=evaluate(t);contacts=0
            for n,(j,w,x) in foot.items():
                p=np.einsum('vjab,vj,vb->va',M[j],w,x)[:,:3]
                u=(t+(6 if n in ('legF1','legM2','legB1') else 30))%48
                floor=min(floor,p[:,1].min())
                if u<=24:
                    plant=max(plant,abs(p[:,1]).max())
                    contacts+=int(abs(p[:,1]).max()<.005)
                    hist[n].append(p+np.array([0,0,u*1.9/30]))
            nmin=min(nmin,contacts)
        for n,v in hist.items():
            d=np.linalg.norm(np.ptp(np.array(v),axis=0),axis=1).max()
            print(n,'plant drift mm',round(d*1000,3))
            err=max(err,d)
        print('min contacts',nmin,'max slip',err,'max planted height error',plant,'min height',floor)

assert len(joints)==35 and tri<=7000 and len(g['meshes'])==14
assert nmin>=3 and err<.025
assert [a['name'] for a in g['animations']]==['count','idle','walk']
