# Check the topology and island separation before serialization.
from mathutils.kdtree import KDTree
assert len(F)<=5500 and P[used,2].min()==0
assert shells==1 and all(len(e)==2 for e in edges.values()) and not hits
kd=KDTree(len(used))
for i in used:kd.insert(P[i],i)
kd.balance()
gap=min(d for i in used for p,k,d in kd.find_n(P[i],2) if i!=k)
assert gap>=6
assert all(len(W[i])<=4 and abs(sum(W[i].values())-1)<.00001 for i in used)
for n,(x,y,w,h,swapped) in layout.items():
    assert min(x,y)>=6 and max(x+w,y+h)<=1018
    for m,(a,b,c,d,_) in layout.items():
        if m!=n:assert max(x-a-c,y-b-d,a-x-w,b-y-h)>=12
a,b,c=UV.transpose(1,0,2)
e=b-a;v=c-a
assert np.min(np.abs(e[:,0]*v[:,1]-e[:,1]*v[:,0]))>1.e-7
print('Minimum vertex distance',round(gap,2),'mm. Rest self-intersections',len(hits))
