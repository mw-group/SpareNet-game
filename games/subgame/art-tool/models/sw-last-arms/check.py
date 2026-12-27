"""Inspect the actual delivered glTF files, independently of Blender."""
from reference import GLB
from collections import defaultdict,Counter
from PIL import Image
import io, pathlib
import numpy as np

def charts(tris):
    edges=defaultdict(list)
    for i,face in enumerate(tris.tolist()):
        for a,b in zip(face,face[1:]+face[:1]):
            edges[tuple(sorted((a,b)))].append(i)
    graph=defaultdict(list)
    for faces in edges.values():
        for f in faces:graph[f]+=faces
    labels=np.full(len(tris),-1)
    n=0
    for idx in range(len(tris)):
        if labels[idx]>=0:continue
        todo=[idx]
        while todo:
            i=todo.pop()
            if labels[i]<0:
                labels[i]=n
                todo+=graph[i]
        n+=1
    return edges,labels,n

def det(a,b):
    return a[...,0]*b[...,1]-a[...,1]*b[...,0]

def overlap(trip):
    # Convex interiors must separate on at least one edge normal.
    delta=np.roll(trip,-1,axis=1)-trip
    mins=trip.min(1);maxs=trip.max(1)
    a,b=np.where(np.triu(((maxs[:,None]>mins)&(mins[:,None]<maxs)).all(2),1))
    def sep(a,b):
        q=det(delta[a,:,None],trip[b,None,:,:]-trip[a,:,None,:])
        p=det(delta[a],-np.roll(delta[a],1,axis=1))
        return (q*np.sign(p)[:,:,None]<=1.e-5).all(2).any(1)
    fails=~(sep(a,b)|sep(b,a))
    assert not fails.any(),(a[fails],b[fails])

def margin(uv,tris):
    edges,labels,n=charts(tris)
    border=[e for e,f in edges.items() if len(f)==1]
    border=border+[(b,a) for a,b in border]
    lab=np.array([labels[edges[tuple(sorted(e))][0]] for e in border])
    a,b=uv[np.asarray(border)].transpose(1,0,2)
    d=b-a
    diff=a[:,None]-a[None,:]
    proj=np.clip((diff*d).sum(2)/(d*d).sum(1),0,1)
    dist=np.linalg.norm(diff-d*proj[:,:,None],axis=2)
    dist[lab[:,None]==lab]=np.inf
    i,j=np.unravel_index(dist.argmin(),dist.shape)
    print(n,'UV islands, closest',round(float(dist.min()),3),'px',a[i],a[j],b[j])
    return dist.min()

def inspect(name,mesh,limit,height,genus):
    path=pathlib.Path('out/sw-'+name+'.glb')
    g=GLB(path);j=g.d
    print(name)
    assert len(j['nodes'])==len(j['meshes'])==len(j['images'])==len(j['materials'])==len(j['textures'])==1
    assert not {'animations','skins','cameras','lights'}.intersection(j)
    assert j['nodes'][0]=={'mesh':0,'name':mesh} and j['meshes'][0]['name']==mesh
    p=j['meshes'][0]['primitives'][0]
    assert len(j['meshes'][0]['primitives'])==1
    assert set(p['attributes'])=={'POSITION','TEXCOORD_0','NORMAL'}
    assert 'targets' not in p
    assert j['extensionsUsed']==['KHR_materials_unlit']
    assert j['materials'][0]['extensions']=={'KHR_materials_unlit':{}}
    assert not j['materials'][0]['name'].endswith('_shine')
    im=Image.open(io.BytesIO(g.image()));im.load()
    assert im.format=='JPEG' and im.size==(512,512)
    v,t,u=g.model()
    norm=g.acc(p['attributes']['NORMAL'])
    assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=.0001)
    assert np.allclose([v[:,1].min(),v[:,1].max()],height)
    assert len(t)<=limit and t.max()<len(v)
    xyz,weld=np.unique(v,axis=0,return_inverse=True)
    tris=weld[t]
    edge,_,count=charts(tris)
    assert count==1
    assert sum(len(f)!=2 for f in edge.values())==0
    assert len(xyz)-len(edge)+len(tris)==2-2*genus
    assert np.linalg.det(v[t]).sum()>0
    orient=Counter((a,b) for face in tris.tolist() for a,b in zip(face,face[1:]+face[:1]))
    assert all(orient[b,a]==1==n for (a,b),n in orient.items())
    print(len(t),'triangles,',count,'watertight shell. Extents in m',np.ptp(v,axis=0).round(4))
    uv=u.astype(float)*512
    assert np.all((uv>=0)&(uv<=512))
    d=uv[t][:,1:]-uv[t][:,:1]
    area=abs(det(d[:,0],d[:,1]))*.5
    print('UV coverage %.1f%%'%(area.sum()*100/512**2))
    assert area.min()>.01
    overlap(uv[t])
    assert margin(uv,t)>=8
if __name__=='__main__':
    inspect('spareneedle','great',520,[-.42,1.56],1)
    inspect('glassaxe','axe',540,[-.36,.84],0)
