from sheet import *
from PIL import ImageDraw
from forms import plane,Z
from forms import vecuv

import sys
from collections import defaultdict
def mask(pts,tris,az,el,bounds,s=160):
    a,b=plane(az)
    v=Z*cos(radians(el))-b*sin(radians(el))
    p=np.stack((a,-v),axis=-1)
    low,high=bounds
    ends=np.array([[x,y,z] for x in [low[0],high[0]] for y in [low[1],high[1]] for z in [low[2],high[2]]])@p
    xy=(np.array(pts)@p-ends.min(0))*s+2
    image=Image.new('1',tuple(np.ceil(np.ptp(ends,axis=0)*s+4).astype(int)),0)
    d=ImageDraw.Draw(image)
    for f in tris:
        d.polygon(xy[f].ravel().tolist(),1)
    return np.asarray(image)
def verify(m):
    g=m.g
    assert len(g['nodes'])==len(g['meshes'])==len(g['materials'])==len(g['images'])==1
    assert g['meshes'][0]['name']=='hard' and g['materials'][0]['name']=='set'
    assert 'KHR_materials_unlit' in g['materials'][0]['extensions']
    assert set(g['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
    pts,ix=np.unique(m.pts,axis=0,return_inverse=True)
    tris=ix[m.tris]
    edges=defaultdict(list)
    geom=pts[tris]
    uvs=m.uvs[m.tris]
    distortion=np.array([vecuv(*t,st) for t,st in zip(geom,uvs)])
    assert distortion.max()<1.5
    assert np.min(uvs)>0 and np.max(uvs)<1024
    for j,t in enumerate(tris):
        for k in range(3):edges[tuple(sorted((t[k],t[k-1])))].append((j,t[k]>t[k-1]))
    assert all(len(e)==2 and e[0][1]!=e[1][1] for e in edges.values())
    volumes=[]
    for part in components(m):
        keep=np.isin(ix[m.tris][:,0],np.nonzero([np.any((part==p).all(1)) for p in pts])[0])
        A,B,C=geom[keep].transpose(1,0,2)
        volumes.append(round(float((np.cross(A,B)*C).sum()/6),5))
    print(m.name,len(tris),len(volumes),m.sha,'stretch %.4f'%max(distortion),'min edge %.4f'%np.min(np.linalg.norm(geom-np.roll(geom,1,1),axis=2)),volumes)
    assert min(volumes)>0
    # Look for folded flat pairs, even where they share a vertex.
    a,b,c=geom.transpose(1,0,2)
    n=np.cross(b-a,c-a);n/=np.linalg.norm(n,axis=1)[:,None]
    dots=sorted((n[i]@n[j],i,j) for ((i,_),(j,_)) in edges.values())
    print('sharpest edge angles',[(round(np.degrees(np.arccos(np.clip(-dp,-1,1))).item(),2),i,j) for dp,i,j in dots[:6]])
    assert m.tex.shape==(1024,1024,3)
def orbit(a,b,step=15):
    pts=np.vstack((a.pts,b.pts))
    bounds=pts.min(0),pts.max(0)
    scale=(880 if step<10 else 740)/np.ptp(pts,axis=0).max()
    values=[]
    for el in range(0,91,step):
        for az in range(0,1 if el==90 else 180 if el==0 else 360,step):
            p=mask(a.pts,a.tris,az,el,bounds,scale)
            q=mask(b.pts,b.tris,az,el,bounds,scale)
            r=(p&q).sum()/(p|q).sum()
            values.append((float(round(100*r,3)),az,el))
    print(a.name,'min',min(values),'count',len(values),'horizontal min',min(r for r,az,el in values if el==0),'mean',round(np.mean([r for r,az,el in values]),2),'wins',sorted(values)[:6],flush=True)
def brightness(m):
    values=[]
    for az in range(0,360,45):
        ang=radians(az)
        cam=Camera(380,380,V(0,0,0),V(sin(ang),-cos(ang),.08)*25,1,1)
        projected=m.pts@cam.basis
        cam.e+=cam.basis@((projected.max(0)+projected.min(0))*.5)
        cam.scale=362/np.ptp(projected[:,:2],0).max()
        cam.show(m)
        rgb=cam.pic[np.isfinite(cam.z)]
        values.append((rgb@V(.2126,.7152,.0722)).mean())
    return round(float(np.mean(values)),1)
if __name__=='__main__':
    for name in ['sw-crest-a','sw-crest-b','sw-bracing']:
        a,b=read(name),read(name+'-far')
        verify(a);verify(b)
        print("Mean unlit luma across eight directions",brightness(a),brightness(b))
        orbit(a,b,int(sys.argv[1]) if len(sys.argv)>1 else 15)
