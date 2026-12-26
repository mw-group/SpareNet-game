import struct,json,glob
from pathlib import Path
from PIL import Image,ImageDraw
import io
import numpy as np
common=[]
def parse(path):
    data=path.read_bytes()
    ident,v,total,l,ft=struct.unpack_from('<4sIIII',data,0)
    assert ident==b'glTF' and total==len(data)
    g=json.loads(data[20:20+l])
    blob=memoryview(data)[28+l:]
    def view(i):
        s=g['bufferViews'][i]
        return blob[s['byteOffset']:s['byteOffset']+s['byteLength']]
    prim=g['meshes'][0]['primitives'][0]
    def access(i,k):
        a=g['accessors'][i]
        return np.frombuffer(view(a['bufferView']),'<f4' if a['componentType']==5126 else '<u2').reshape(-1,k)
    assert len(g['materials'])==1 and g['materials'][0]['name']=='set' and g['meshes'][0]['name']=='hard'
    assert len(g['nodes'])==len(g['meshes'])==1
    t=access(prim['indices'],3).astype(int)
    p=access(prim['attributes']['POSITION'],3).astype(float)[:,[0,2,1]]
    p[:,1]*=-1
    u=access(prim['attributes']['TEXCOORD_0'],2).copy()*1024
    n=access(prim['attributes']['NORMAL'],3).copy()
    assert np.max(np.abs(np.linalg.norm(n,axis=1)-1))<1e-5
    photo=bytes(view(g['images'][0]['bufferView']))
    if not common: common.append(photo)
    assert photo==common[0]
    return p[t],u[t],t
def audit(name):
    P,U,T=parse(name)
    a,b=np.moveaxis(P[:,1:]-P[:,:1],1,0)
    x,y=np.moveaxis(U[:,1:]-U[:,:1],1,0)
    area=np.linalg.norm(np.cross(a,b),axis=1)*.5
    dens=np.sqrt(abs(x[:,0]*y[:,1]-x[:,1]*y[:,0])*.5/area)
    print('%-20s %3d  deg %2d range %4d..%3d px/m  uv %3d..%4d'%(name.stem,len(T),sum(dens<1),min(dens),np.sqrt(np.average(dens**2,weights=area)),U.min(),U.max()),P.min(axis=(0,1)).round(3),P.max(axis=(0,1)).round(3))
    for k in np.where(dens<1)[0]:print('  zero UV area',k,P[k].round(3).tolist())
def projection(P,a,el):
    u=np.array([np.cos(a),np.sin(a),0.])
    v=np.array([-np.sin(a)*np.sin(el),np.cos(a)*np.sin(el),np.cos(el)])
    return np.stack([P@u,P@v],axis=-1)
def compare(name):
    a,_,_=parse(name)
    b,_,_=parse(name.with_name(name.stem+'-far.glb'))
    matches=[]
    for ang in np.arange(0,180,15):
        for elev in [0,30,-30,75,90]:
            p,q=[projection(g,*np.deg2rad([ang,elev])) for g in [a,b]]
            mn=np.minimum(p.min(axis=(0,1)),q.min(axis=(0,1)))
            sz=np.maximum(p.max(axis=(0,1)),q.max(axis=(0,1)))-mn
            if sz.min()<1e-5:continue
            def fill(t):
                im=Image.new('1',(512,512))
                d=ImageDraw.Draw(im)
                for f in (t-mn)*510/sz:d.polygon(f.flatten().tolist(),1)
                return np.array(im)
            A,B=fill(p),fill(q)
            m=(A&B).sum()/max(1,(A|B).sum())
            matches.append((round(m*100,1),int(ang),elev))
    print('%-20s silhouette worst, median '%name.stem,min(matches),round(np.median([i[0] for i in matches]),1))
if __name__=='__main__':
    for name in sorted(Path('out').glob('*.glb')):audit(name)
    for name in sorted(Path('out').glob('*.glb')):
        if '-far' not in name.stem:compare(name)
def crosses(path):
    # Open segments vs interiors, so shared seams and end contacts do not count.
    t,u,_=parse(path)
    v0=t[:,0];e1=t[:,1]-v0;e2=t[:,2]-v0
    bad=set()
    for j in range(3):
        a=t[:,j,None,:];d=t[:,(j+1)%3,None,:]-a
        h=np.cross(d,e2)
        det=(h*e1).sum(2)
        inv=np.where(abs(det)>1e-9,1./np.where(abs(det)>1e-9,det,1.),0.)
        q=a-v0;u=inv*(h*q).sum(2);tmp=np.cross(q,e1);v=inv*(d*tmp).sum(2)
        dist=inv*(e2*tmp).sum(2)
        eps=1e-5
        hits=np.argwhere((dist>eps)&(dist<1-eps)&(u>eps)&(v>eps)&(u+v<1-eps))
        bad.update([tuple(map(int,h))for h in hits])
    if bad:print(path,bad)
if __name__=='__main__':
    for f in Path('out').glob('*.glb'):crosses(f)
