import numpy as np
from guide import *
from crossings import collisions
from collections import Counter
def test(h):
    def part(i):
        return len([l for l in h.locks if l[0][0][0]<=min(h.f[i])])-1
    p=pose('rest').skin(h)
    print('lock contacts',Counter((part(i),part(j)) for i,j in collisions(h,p,np.where(np.array(h.tags)=='lock')[0]) if h.tags[i]==h.tags[j]=='lock'))
    assert 14<=len(h.locks)<=18 and min(map(len,h.locks))>=9
    for name in ['rest',*actions]:
        p=pose(name).skin(h)
        angles=[]
        for ringlist in h.locks:
            spine=np.array([np.mean(p[[v[0] for v in r[:-1]]],axis=0) for r in ringlist]+[p[ringlist[-1][-2][0]+1]])
            segments=np.diff(spine,axis=0)
            segments/=np.linalg.norm(segments,axis=-1,keepdims=True)
            alpha=np.degrees(np.arccos((segments[1:]*segments[:-1]).sum(1)))
            angles.append(alpha.max())
        print(name,np.round(angles,1))
        assert max(angles)<=15
        pairs=collisions(h,p,np.where(np.array(h.tags)=='lock')[0])
        assert not [(i,j) for i,j in pairs if h.tags[i]==h.tags[j]=='lock']
if __name__=='__main__':test(sculpt()[2])
