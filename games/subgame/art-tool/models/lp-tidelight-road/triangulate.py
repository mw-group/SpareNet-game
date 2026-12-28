"""Maximise the smallest triangle quality in a simple planar boundary."""
from functools import lru_cache
def good_tris(loop):
    n=len(loop)
    def cross(p,q):
        return p[0]*q[1]-p[1]*q[0]
    def sub(p,q):return p[0]-q[0],p[1]-q[1]
    def norm2(p):return p[0]*p[0]+p[1]*p[1]
    sign=1 if sum(cross(loop[i-1],loop[i]) for i in range(n))>0 else -1
    @lru_cache(None)
    def best(i,j):
        if i+1==j:return 10,()
        val=-1
        result=()
        for k in range(i+1,j):
            a,b,c=loop[i],loop[k],loop[j]
            d,e,f=sub(b,a),sub(c,a),sub(c,b)
            area=cross(d,e)*sign
            if area<=1e-10:continue
            q=area/(norm2(d)+norm2(e)+norm2(f))
            if q<=val:continue
            l,ll=best(i,k)
            if l<=val:continue
            r,rr=best(k,j)
            if r<=val:continue
            val=min(q,l,r)
            result=ll+rr+((i,k,j),)
        return val,result
    val,res=best(0,n-1)
    assert val>0,(val,loop)
    return res
