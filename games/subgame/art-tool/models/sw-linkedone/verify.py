"""Re-read deployed GLB with only Python, NumPy and Pillow. Evaluate linear skinning
including mid-key SLERP, projected contact tracks, shells, UVs and motion seams."""
import json,struct,io
from PIL import Image
from audit import uvcheck,contacts
from garment import *
blob=open('out/sw-linkedone.glb','rb').read()
size=struct.unpack_from('<I',blob,12)[0]
g=json.loads(blob[20:20+size]);data=blob[28+size:]
def buf(i):
    view=g['bufferViews'][i];a=view.get('byteOffset',0);return data[a:a+view['byteLength']]
def read(i):
    a=g['accessors'][i]
    return np.frombuffer(buf(a['bufferView']),{5123:'<u2',5121:'u1',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
def mat(q,t):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),t[0]],
                     [2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),t[1]],
                     [2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y),t[2]], [0,0,0,1]])
nodes=g['nodes'];skin=g['skins'][0];js=skin['joints'];ns=[nodes[j]['name'] for j in js]
p={c:j for j,n in enumerate(nodes) for c in n.get('children',[])}
bind=read(skin['inverseBindMatrices']).astype(float).reshape(-1,4,4).transpose(0,2,1)
mesh=g['meshes'][0]['primitives'][0];atts={k:read(i) for k,i in mesh['attributes'].items()}
pts=atts['POSITION'];weights=atts['WEIGHTS_0'];joints=atts['JOINTS_0']
unsplit,back,remap=np.unique(pts,axis=0,return_inverse=True,return_index=True)
faces=read(mesh['indices']).reshape(-1,3)
P=np.c_[pts,np.ones(len(pts))]
m=Skin();m.F=remap[faces];m.uv=atts['TEXCOORD_0'][faces].astype(float)*512
def gap(uv):
    idx={};groups={}
    for i,tri in enumerate(uv):
        for xy in tri:
            key=tuple(np.round(xy,4))
            idx.setdefault(key,set()).add(i)
            groups.setdefault(i,set()).add(key)
    seen=set();islands=[]
    for t in groups:
        if t in seen:continue
        new=set();q=[t];seen.add(t)
        for a in q:
            new.update(groups[a])
            for key in groups[a]:
                for j in idx[key]-seen:q.append(j);seen.add(j)
        islands.append(np.array(q))
    best=512
    for i,ii in enumerate(islands):
        T=uv[ii]
        for j,jj in enumerate(islands):
            if i==j:continue
            U=uv[jj]
            if np.maximum(T.min((0,1))-U.max((0,1)),U.min((0,1))-T.max((0,1))).max()>best:continue
            a=np.unique(T.reshape(-1,2),axis=0)
            b=U.reshape(-1,2)
            d=np.roll(U,1,axis=1).reshape(-1,2)-b
            v=a[:,None,:]-b
            x=np.clip((d*v).sum(2)/(d*d).sum(1),0,1)
            dist=np.linalg.norm(v-x[:,:,None]*d,axis=2)
            best=min(best,dist.min())
    return len(islands),best
def load(an):
    name=an['name'];assert name in dur
    times=np.round(read(an['samplers'][0]['input']).ravel().astype(float)*30,4)
    assert set(range(dur[name]+1))<=set(times)
    rot=np.zeros((len(times),len(js),4));loc=np.zeros((len(rot),len(js),3))
    for i,j in enumerate(js):
        loc[:,i]=nodes[j].get('translation',[0,0,0])
    todo=set(js)
    for ch in an['channels']:
        sm=an['samplers'][ch['sampler']]
        assert sm['interpolation']=='LINEAR'
        assert np.allclose(read(sm['input']).ravel()*30,times,atol=.0001)
        j=ch['target']['node']
        if ch['target']['path']=='rotation':
            rot[:,js.index(j)]=read(sm['output'])
            todo.remove(j)
        else:loc[:,js.index(j)]=read(sm['output'])
    assert not todo and np.allclose(rot[:,0],rot[0,0]) and np.allclose(loc[:,0],0)
    assert np.allclose(rot[0],rot[-1]) and np.allclose(loc[0],loc[-1])
    def evaluate(t):
        i=times.searchsorted(t,side="right")-1;u=(t-times[i])/(times[i+1]-times[i]) if i+1<len(times) else 0
        a,b=rot[i],rot[min(i+1,len(rot)-1)]
        ang=np.arccos(np.clip((a*b).sum(1,keepdims=True),-1,1))
        ang=np.maximum(ang,1.e-8)
        q=(a*np.sin((1-u)*ang)+b*np.sin(u*ang))/np.sin(ang)
        q/=np.linalg.norm(q,axis=1,keepdims=True)
        pos=(1-u)*loc[i]+u*loc[min(i+1,len(loc)-1)]
        matrices={p[js[0]]:np.eye(4)}
        for k,j in enumerate(js):
            r=mat(q[k],pos[k]);r[:3,:3]*=nodes[j].get('scale',[1,1,1])
            matrices[j]=matrices[p[j]]@r
        world=np.array([matrices[j] for j in js])
        palette=world@bind
        V=np.einsum('ij,ijkl,il->ik',weights,palette[joints],P)[:,:3]
        return V[:,[0,2,1]]*[1000,-1000,1000]
    return evaluate
def main():
    assert len(g['images'])==len(g['materials'])==len(g['meshes'])==1
    im=Image.open(io.BytesIO(buf(g['images'][0]['bufferView'])))
    assert im.size==(512,512) and im.format=='JPEG'
    assert len(faces)==1200 and len(back)==602 and len(js)==20
    assert set(atts)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    assert {a['name'] for a in g['animations']}=={'lies','crawls'}
    assert 'cameras' not in g and 'KHR_draco_mesh_compression' not in g.get('extensionsUsed',[])
    edges=np.concatenate([m.F[:,[0,1]],m.F[:,[1,2]],m.F[:,[2,0]]])
    assert len(np.unique(edges,axis=0))==len(edges)
    assert len(np.unique(np.sort(edges,axis=1),axis=0))*2==len(edges)
    graph=[set() for _ in range(len(back))]
    for x,y in edges:graph[x].add(y)
    seen={0};todo=[0]
    for x in todo:
        todo.extend(graph[x]-seen);seen.update(graph[x])
    assert len(seen)==len(back)
    print('One closed shell')
    print('texture',im.size,im.format,'vertex count',len(pts),'welded',len(back),'tris',len(faces),'influences',np.sum(weights>0,1).max())
    assert np.allclose(weights.sum(1),1)
    islands,gutter=gap(m.uv)
    print('uv islands and gutter',islands,gutter)
    assert gutter>=8
    uvcheck(m)
    print('bind dims',np.ptp(pts,axis=0))
    source=create()
    V0=pts[back][:,[0,2,1]]*[1000,-1000,1000]
    order=np.linalg.norm(V0[:,None]-source.V,axis=2).argmin(1)
    assert np.max(np.abs(V0-source.V[order]))<.01
    for an in g['animations']:
        n=an['name'];evaluate=load(an)
        V=np.stack([evaluate(t) for t in range(dur[n]+1)])
        error=np.linalg.norm(V[:,back]-np.stack([source.deform(pose(n,t))[order] for t in range(len(V))]),axis=2).max()
        assert error<.01
        print(n,'max key error vs controls (mm)',error,'loop speed delta max mm/frame',np.linalg.norm(2*V[0]-evaluate(dur[n]-.001)-evaluate(.001),axis=1).max()/.001,'height min/max',V[:,:,2].min(),V[:,:,2].max())
        if n=='crawls':
            for side,start,end in [('L',16,33),('R',0,16.5)]:
                times=np.arange(start,end+.001,.125)
                A=np.stack([evaluate(t) for t in times])
                ids=(joints[:,0]==ns.index('hand'+side))&(weights[:,0]>.999)
                diff=A[:,ids]-A[0,ids]-(times-start)[:,None,None]*Y*1300/30
                assert np.linalg.norm(diff,axis=2).max()<15
                print(side,'worst slip mm',np.linalg.norm(diff,axis=2).max(),'min/max contact plane',A[:,ids,2].min(1).min(),A[:,ids,2].min(1).max())
            hits=[]
            for t in np.arange(0,33,.25):
                h=contacts(evaluate(t)[back],m.F)
                if h:hits.append((t,h[:3]))
            print('crawl hits',hits[:10])
            assert not hits
if __name__=='__main__':main()
