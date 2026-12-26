from motion import *
from examine import collision
from collections import Counter
b=body();S=stone()
def ck(f):
 v=f.skin(b);w=f.skin(S)
 hit=collision(b,va=v)
 print(' min',round(v[:,2].min()),v[:,2].argmin(),'body',len(hit),Counter(str(q) for i,j,q in hit),'slab',len(collision(b,S,v,w)),len(collision(S,b,w,v)))
for name in ['lift','slam','turn','knee']:
 f=testpose(name);print(name,f.p['armL'],f.p['foreL'],f.p['handL']);ck(f)
for f in [lies(0),stoops(0),stoops(60)]:ck(f)
for i in range(48):
 f=trudge(i)
 if i%4==0 or max(f.errors.values())>.01:
    print(i,round(f.errors['legL']),round(f.errors['legR']),end='');ck(f)
