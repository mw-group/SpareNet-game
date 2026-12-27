from check import *
r=bind();m=build_body(r);b=build_bundle(r)
print('triangles',len(m.f),len(b.f),'bounds',m.p.min(0),m.p.max(0))
assert crosses(m,b,details=True)=={}
def check(M,show):
 P=deform(m,M)
 if show:
  Q=deform(b,M)
  return crosses(m,b,P,Q)
 return crosses(m,None,P)
for n in hard:
 M=transforms(solve(r,n,0),r)
 print(n,check(M,False),flush=True)
for n,L in duration.items():
 cnt=Counter()
 for i in range(L+1):
  M=transforms(solve(r,n,i),r)
  h=check(M,True)
  cnt.update(h.keys())
 print(n,cnt,flush=True)
