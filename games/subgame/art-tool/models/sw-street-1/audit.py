import struct,json
from pathlib import Path
import numpy as np
from collections import defaultdict
from PIL import Image,ImageDraw

def read(path):
    b=path.read_bytes()
    magic,ver,size,jlen=struct.unpack_from('<4sIII',b)
    assert (magic,ver,size)==(b'glTF',2,len(b))
    doc=json.loads(b[20:20+jlen])
    def view(k):
        v=doc['bufferViews'][k];i=v['byteOffset']+28+jlen
        return b[i:i+v['byteLength']]
    img=view(doc['images'][0]['bufferView'])
    assert img==Path('trim.jpg').read_bytes()
    assert len(doc['meshes'])==len(doc['materials'])==len(doc['images'])==len(doc['nodes'])==1
    assert set(doc['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
    assert doc['materials'][0]['name']=='set' and doc['meshes'][0]['name']=='hard'
    def acc(k):
        a=doc['accessors'][k]
        return np.frombuffer(view(a['bufferView']),'<f4' if k!=3 else '<u2').reshape(a['count'],-1)
    idx=acc(3).reshape(-1,3)
    xyz=acc(0)[:,[0,2,1]]*[1,-1,1]
    uv=acc(2)
    assert uv.min()>=0 and uv.max()<=1
    A=xyz[idx];N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])
    assert (np.linalg.norm(N,axis=1)>1e-7).all()
    tex=uv[idx]
    area=np.linalg.norm(N,axis=1)
    density=np.sqrt(abs(np.linalg.det(tex[:,1:]-tex[:,:1]))*1024**2/area)
    assert min(density)>=100,(path,min(density))
    assert np.allclose(np.linalg.norm(acc(1),axis=1),1,atol=2e-5)
    return A,tex
def inspect(A):
    adj=defaultdict(list);es=defaultdict(list)
    for i,tri in enumerate(A):
        for a,b in zip(tri,np.roll(tri,-1,axis=0)):
            a,b=tuple(a),tuple(b)
            adj[a].append(b);adj[b].append(a)
            es[tuple(sorted((a,b)))].append((a<b,i))
    visited=set();shells=0
    for p in adj:
        if p in visited:continue
        shells+=1
        todo=[p]
        while todo:
            i=todo.pop()
            if i in visited:continue
            visited.add(i)
            todo.extend(adj[i])
    edge=[]
    for (a,b),ls in es.items():
        if len(ls)==1:edge.append(np.array([a,b]))
        else:assert len(ls)==2 and ls[0][0]!=ls[1][0],(ls,a,b)
    return shells,np.array(edge)
def project(A,uv,theta,el=0):
    d=np.deg2rad(theta);e=np.deg2rad(el)
    T=np.array([[np.cos(d), np.sin(d),0],[-np.sin(d)*np.sin(e),np.cos(d)*np.sin(e),np.cos(e)]])
    out=Image.new('1',(900,900));dr=ImageDraw.Draw(out)
    for q in (A@T.T)*160+450:
        dr.polygon([tuple(p) for p in q],fill=1)
    return np.asarray(out)
if __name__=='__main__':
    assert len(list(Path('out').glob('*.glb')))==26
    atlas=Image.open('trim.jpg')
    assert atlas.size==(1024,1024) and atlas.format=='JPEG'
    trims=list(json.loads(Path('trim.json').read_text()).values())
    for i,(x,y,w,h) in enumerate(trims):
        for u,v,p,q in trims[i+1:]:
            assert max(u-x-w,v-y-h,x-u-p,y-v-q)>=8
    stats={}
    for path in sorted(Path('out').glob('*.glb')):
        name=path.stem
        A,uv=read(path);s,e=inspect(A)
        mn=A.min((0,1));mx=A.max((0,1))
        allowed=[]
        if 'post' in name or 'rope' in name:allowed=[(2,mn[2]),(2,mx[2])]
        else:
            if 'under' not in name and 'airsteps' not in name:allowed.append((1,0))
            if any(k in name for k in ('tie','eave','under')):allowed.extend([(0,mn[0]),(0,mx[0])])
            if 'under' in name:allowed.extend([(2,0),(1,-2),(1,2)])
        for a,b in e:
            if name=='sw-under-far' and abs(a[0])<.14 and np.allclose([a[2],b[2]],-.258):
                assert abs(a[0])==abs(b[0]) and abs(a[0])<.14
                continue
            assert any(a[j]==v and b[j]==v for j,v in allowed),(name,a,b)
        print('%-22s %3d %d %2d'%(name,len(A),s,len(e)),mn.round(3),mx.round(3))
        stats[name]=dict(t=len(A),s=s)
        if name.endswith('-far'):
            B,tuv=read(Path(str(path).replace('-far','')))
            score=[]
            for az,el in [(0,0),(45,0),(90,0),(-45,0),(25,30),(25,-30),(0,90)]:
                a=project(A,uv,az,el);b=project(B,tuv,az,el)
                score.append(round(np.count_nonzero(a&b)*100/max(1,np.count_nonzero(a|b))))
            print(' overlap %',score)
            stats[name]['iou']=score
    Path('tmp/stats.json').write_text(json.dumps(stats))
