"""Run on the arrays decoded from GLB, in glTF axes, before rendering."""
import numpy as np
from mathutils.bvhtree import BVHTree

# Bounds of distinct iron paintings, in JPEG pixels. Overlapping uses of the
# same paint are intentional. Padding is built into the source trim sheet.
zones=[(8,8,248,248),(264,8,504,248),(8,264,504,344),(8,360,504,440),(8,456,504,536)]
zones+=[(7,y,505,y+32) for y in [552,600,648,696,744,792,840]]
zones+=[(0,888,256,1024),(256,888,512,1024)]
def clearance(tri,h):
    # Intersect the projected solid with the two centre lines of the aperture.
    result=[]
    for k,cut in ((1,h/2),(0,0)):
        s=1-k
        a=tri[:,:,k]-cut
        b=np.roll(a,1,axis=1)
        where=(a*b<=0)&(a!=b)
        t=a[where]/(a[where]-b[where])
        x=tri[:,:,s]
        ends=x[where]*(1-t)+np.roll(x,1,axis=1)[where]*t
        mid=0 if s==0 else h/2
        result.extend([ends[ends<mid].max(),ends[ends>mid].min()])
    return result

def audit(meshes,verbose=False):
    caps={'sw-oval':420,'sw-round':300,'sw-oval-far':90,'sw-round-far':70}
    for n,(tri,uv,st) in meshes.items():
        oval='oval' in n
        low='-far' in n
        w,h=(10,4.1) if oval else (4.8,4.2)
        width,height=(9,3.5) if oval else (3.7,3.7)
        assert len(tri)<=caps[n] and st.max()<=1.5
        limits=clearance(tri,h)
        print(n,'aperture',np.round(limits,4),'stretch',round(st.max(),4))
        assert np.allclose(limits,[-width/2,width/2,(h-height)/2,(h+height)/2],atol=.00001)
        pts,ix=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
        f=ix.reshape((-1,3))
        for x in (-w/2,w/2):
            for y in (0,h):
                for z in (-.3,.3):
                    assert np.min(np.linalg.norm(pts-[x,y,z],axis=1))<1e-5
        outer=(abs(abs(pts[:,0])-w/2)<1e-6)|(abs(pts[:,1])<1e-6)|(abs(pts[:,1]-h)<1e-6)
        assert np.allclose(abs(pts[outer,2]),.3)
        depth=.388 if low else .4
        assert np.allclose(pts.min(0),[-w/2,0,-depth]) and np.allclose(pts.max(0),[w/2,h,depth])
        if not low:
            for d in [0,.4,-.4]:
                assert (abs(pts[:,2]-d)<1e-6).sum()>=(40 if oval else 28)
        edges=np.linalg.norm(tri-np.roll(tri,1,axis=1),axis=2)
        assert edges.min()>.04
        tree=BVHTree.FromPolygons(pts.tolist(),f.tolist(),all_triangles=True)
        hits=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(f[a]).intersection(f[b])]
        assert not hits,hits
        rects={}
        for i,t in enumerate(uv):
            matches=[k for k,(x0,y0,x1,y1) in enumerate(zones)
                     if (t.min(0)>=[x0,y0]).all() and (t.max(0)<=[x1,y1]).all()]
            assert len(matches)==1,(n,i,t)
            rects.setdefault(matches[0],[]).extend(t)
        if verbose:
            for k,v in sorted(rects.items()):
                print('UV panel',k,np.min(v,0).round(2),np.max(v,0).round(2))
