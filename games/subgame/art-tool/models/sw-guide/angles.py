"""Check continuity, tangent changes and self-intersections on the solid hair."""
import numpy as np
from guide import sculpt,pose,actions
from crossings import collisions

def test(h):
    assert len(h.locks)==16
    edges={tuple(sorted((f[i-1],f[i]))) for f in h.f for i in range(3)}
    paths=[]
    for i,lock in enumerate(h.locks):
        path=[r[len(r)//2][0] for r in lock]
        assert abs(h.p[path[0]][0])<1e-6
        assert lock[0]==h.locks[(i+8)%16][0]
        assert all(tuple(sorted(pair)) in edges for pair in zip(path,path[1:]))
        paths.append(path)
    for name in ['rest',*actions]:
        p=pose(name).skin(h)
        angles=[]
        for path in paths:
            segments=np.diff(p[path],axis=0)
            segments/=np.linalg.norm(segments,axis=-1,keepdims=True)
            alpha=np.degrees(np.arccos(np.clip((segments[1:]*segments[:-1]).sum(1),-1,1)))
            angles.append(alpha.max())
        print(name,np.round(angles,1))
        assert max(angles)<=15
        solid=np.flatnonzero(np.array(h.tags)!='cut')
        pairs=collisions(h,p,solid)
        assert not [(i,j) for i,j in pairs if h.tags[i]!='cut' and h.tags[j]!='cut']
if __name__=='__main__':test(sculpt()[2])
