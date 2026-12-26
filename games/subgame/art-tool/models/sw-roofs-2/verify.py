"""Audit the binary assets after export. Run with python3 verify.py."""
from glbread import read
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
import hashlib,struct
from PIL import Image
from lod import masks
from studio import meshfile

root=Path(__file__).resolve().parent
def intersections(p):
    u=p[:,1]-p[:,0];v=p[:,2]-p[:,0]
    n=np.cross(u,v)
    area=np.linalg.norm(n,axis=1)
    assert area.min()>1e-8
    n/=area[:,None]
    for a in range(len(p)):
        for b in range(3):
            q=p[a,b]
            d=p[a,(b+1)%3]-q
            den=n@d
            h=((p[:,0]-q)*n).sum(axis=1)/np.where(abs(den)>1e-9,den,1)
            pt=q+h[:,None]*d-p[:,0]
            s=(np.cross(pt,v)*n).sum(axis=1)/area
            t=(np.cross(u,pt)*n).sum(axis=1)/area
            hits=np.where((abs(den)>1e-9)&(h>1e-5)&(h<1-1e-5)&(s>=-1e-6)&(t>=-1e-6)&(s+t<=1+1e-6))[0]
            assert not len(hits),(a,hits)
    return n
def inspect(path,source):
    p,n,uv,f,j,d=read(path)
    binary=path.read_bytes()
    assert struct.unpack_from('<4sII',binary)==(b'glTF',2,len(binary))
    assert all(len(d[k])==1 for k in ['meshes','nodes','materials','images','textures','buffers'])
    assert d['meshes'][0]['name']=='hard' and d['materials'][0]['name']=='set'
    assert set(d['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','TEXCOORD_0','NORMAL'}
    assert d['images'][0]['mimeType']=='image/jpeg' and j==source
    assert 0<uv.min() and uv.max()<1024
    assert len(f)<=(10 if 'hang' in path.name else 14) if '-far' in path.name else len(f)<=(90 if 'hang' in path.name else 130)
    q,inv=np.unique(p,axis=0,return_inverse=True)
    idx=inv.reshape(-1)[f]
    conn=defaultdict(set)
    edges=Counter()
    for face in idx:
        for a,b in zip(face,np.roll(face,1)):
            conn[a].add(b)
            edges[a,b]+=1
    assert all(k==1 and edges[b,a]==1 for (a,b),k in edges.items())
    avail=set(conn);shells=0
    while avail:
        todo=[avail.pop()]
        shells+=1
        for a in todo:
            other=conn[a]&avail
            todo.extend(other)
            avail-=other
    assert shells==1
    poly=p[f]
    axes=intersections(poly)
    assert np.linalg.det(poly).sum()>0
    assert (axes[:,None,:]*n[f]).sum(2).min()>.9999
    t=uv[f].astype(float)
    sc=np.linalg.solve(t[:,1:]-t[:,:1],poly[:,1:]-poly[:,:1])
    sx,sy=np.linalg.svd(sc,compute_uv=False).T
    stretch=max(sx/sy)
    assert stretch<=1.5,stretch
    print(path.stem,len(f),'tri',shells,'closed shell, max stretch',round(float(stretch),3),'hash',hashlib.sha256(j).hexdigest())
    print('  bounds',q.min(0).round(4),q.max(0).round(4))
    return q
def main():
    source=(root/'refs/gate.jpg').read_bytes()
    assert Image.open(root/'refs/gate.jpg').size==(1024,1024)
    items=sorted((root/'out').glob('*.glb'))
    assert len(items)==6
    joint=None
    for file in items:
        q=inspect(file,source)
        if 'edge' in file.name and 'far' not in file.name:
            for x in [-2,2]:
                span=q[q[:,0]==x][:,1:]
                if joint is None:joint=span
                assert np.allclose(span,joint)
    for name in ('edge-a','edge-b','hang'):
        pair=[meshfile(root/('out/sw-roof-'+name+suffix+'.glb')) for suffix in ('','-far')]
        print(name,'overlap (IoU) and mean sRGB, near and far')
        for eye in ((0,-1,0),(1,0,0),(0,-1e-7,1),(.42,-1,-.82)):
            fit,values=masks(pair,eye,640)
            print('  ',eye,'%.1f%%'%(100*fit),values)
if __name__=='__main__':main()
