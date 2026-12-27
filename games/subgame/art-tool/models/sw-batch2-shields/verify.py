"""Independent verification against the emitted GLB files."""
import numpy as np
from rig import GLB
from collections import defaultdict
import io,sys
from PIL import Image

def islands(edges,count):
    links=defaultdict(list)
    for lst in edges.values():
        for a in lst:links[a].extend(lst)
    mark=np.full(count,-1)
    i=0
    for a in range(count):
        if mark[a]>=0:continue
        queue=[a]
        mark[a]=i
        for j in queue:
            for b in links[j]:
                if mark[b]==-1:mark[b]=i;queue.append(b)
        i+=1
    return i,mark
def incidence(tris):
    edges=defaultdict(list)
    for i,t in enumerate(tris):
        for j in range(3):edges[tuple(sorted((tuple(t[j]),tuple(t[j-1]))))].append(i)
    return edges
def dot(a,b):return (a*b).sum(-1)
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def uvcheck(tris):
    edges=incidence(tris.round(4))
    n,mark=islands(edges,len(tris))
    a,b,c=tris.transpose(1,0,2)
    assert min(abs(cross(a-c,b-c)))>.01
    # separating axes for UV triangles
    d=np.roll(tris,1,axis=1)-tris
    axes=d[:,:,::-1]*[1,-1]
    p=np.einsum('iad,jpd->ijap',axes,tris)
    k=np.arange(len(tris))
    sep=(p.max(-1)<=p[k,k].min(-1)[:,None]+.002)|(p.min(-1)>=p[k,k].max(-1)[:,None]-.002)
    touch=sep.any(-1)
    invalid=np.argwhere(~(touch|touch.T|np.eye(len(tris),dtype=bool)))
    assert not len(invalid),invalid
    border=np.array([e for e,l in edges.items() if len(l)==1])
    imark=np.array([mark[l[0]] for e,l in edges.items() if len(l)==1])
    t=border[:,1]-border[:,0]
    m=border[None,:,0]-border[:,None,0]
    u=np.clip(dot(m,t[:,None])/dot(t,t)[:,None],0,1)
    dm=np.linalg.norm(m-u[:,:,None]*t[:,None],axis=2)
    margin=dm[imark[:,None]!=imark].min()
    print('  UV',n,'islands, minimum gap %.2f px, fill %.1f%%'%(margin,abs(cross(a-c,b-c)).sum()*.5/512**2*100))
    assert margin>=8
def contacts(a,b):
    # Segment vs triangles, both directions, excluding grazing edges.
    i,j=np.where(((a.max(1)[:,None,:]>=b.min(1))&(a.min(1)[:,None,:]<=b.max(1))).all(-1))
    ok=np.zeros(len(i),bool)
    for first,second in [(a[i],b[j]),(b[j],a[i])]:
        d=np.roll(first,-1,axis=1)-first
        x,y,z=second.transpose(1,0,2)[:,:,None,:]
        r=first-x
        m,n=y-x,z-x
        h=np.cross(d,n)
        q=np.cross(r,m)
        det=dot(m,h)
        inv=1/np.where(abs(det)>1e-13,det,1.)
        u=dot(r,h)*inv
        v=dot(d,q)*inv
        t=dot(n,q)*inv
        ok|=((u>0)&(v>0)&(u+v<1)&(t>0)&(t<1)&(abs(det)>1e-13)).any(-1)
    return i[ok],j[ok]
def check(name,limit):
    obj=GLB('out/sw-'+name+'.glb')
    g=obj.g
    print(name)
    assert not {'skins','cameras','animations','lights'}.intersection(g)
    assert set(g['extensionsUsed'])=={'KHR_materials_unlit'}
    assert len(g['images'])==len(g['materials'])==len(g['textures'])==1
    assert all(set(n)=={'mesh','name'} for n in g['nodes'])
    assert 'KHR_materials_unlit' in g['materials'][0]['extensions']
    img=Image.open(io.BytesIO(obj.texture()))
    assert img.size==(512,512) and img.format=='JPEG'
    assert [m['name'] for m in g['meshes']]==(['mold','print'] if name=='mold' else ['slab'])
    total=0
    uvs=[]
    for mi,(nm,v,uv,t) in enumerate(obj.parts()):
        p=g['meshes'][mi]['primitives'][0]
        assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        ns=obj.read(p['attributes']['NORMAL'])
        assert np.allclose(np.linalg.norm(ns,axis=1),1,atol=.001)
        if nm=='print':assert len(t)<=60 and v[:,2].min()>.106
        total+=len(t)
        uvs.append(uv[t].astype(float)*512)
        tri=v[t].round(6)
        edges=incidence(tri)
        shells,_=islands(edges,len(t))
        assert shells==1 and all(len(h)==2 or nm=='print' for h in edges.values())
        assert min(np.linalg.norm(np.subtract(*e)) for e in edges)>.012
        print(' ',nm,len(t),'triangles,',shells,'shell, bounds in mm',np.round(1000*v.min(0),2),np.round(1000*v.max(0),2))
        if nm!='print':body=tri
    assert total<=limit
    uvcheck(np.vstack(uvs))
    # Fit the forearm through both loops in the supplied poses.
    hero=GLB('refs/sw-hero.glb')
    for clip,t in [('ready',.26),('guard',.68),('idle',.1),('parry',.65)]:
        M=hero.pose(clip,t).M
        a=M['foreL'][:3,:3]
        T=np.array([-a[:,1],a[:,0],a[:,2]])
        for nm,v,_,faces in hero.parts():
            if nm!='part-hands':continue
            arm=(v-M['gripL'][:3,3])@T.T
            i,j=contacts(body,arm[faces])
            # The wrapped fingers close on the handhold. Report other contacts.
            bad=i[(body[i].mean(1)[:,0]>.06)|(body[i].mean(1)[:,2]>.06)]
            print(' ',clip,len(bad),'arm contacts away from handle',np.unique(bad))
if __name__=='__main__':
    check('mold',420)
    check('slab',360)
