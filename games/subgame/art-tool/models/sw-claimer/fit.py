from acting import *
m=body()
p=np.array(m.P)
names=list(bones)+['cape1','cape2','skirtF','skirtB']
W=np.array([[w.get(n,0) for n in names] for w in m.W])
def shape(f):
 d=palette(f)
 mat=np.stack([d[n] for n in names])
 return np.einsum('nij,nj->ni',(W@mat.reshape(32,12)).reshape(-1,3,4),np.column_stack((p,np.ones(len(p)))))
def cubeDist(name,t,pr=False):
 f=pose(name,t)
 x=shape(f)
 if name in ('holds','talk2') or name=='lifts' and t>=36:
    x=(x-f.pos('chest'))@f.rot('chest')-loadOffset
    x=x@pitch(-90)
 else:x=x-boxPos
 # chamfered edges
 d=abs(x)-.150
 q=np.maximum(np.amax(d,1),(np.sum(np.maximum(d+.013,0),1)-.013)*.707)
 q=np.where((d<-.013).all(1),np.amax(d,1),q)
 if pr:
    print('closest',[(np.argmin(q[a:b])+a,np.round(x[a+np.argmin(q[a:b])],3)) for a,b in [(476,951),(1119,1201),(1369,1451)]])
 return [round(q[a:b].min()*1000) for a,b in [(0,476),(476,951),(951,1119),(1119,1201),(1201,1369),(1369,1451)]]
if __name__=='__main__':
 for a,l in lengths.items():
    for t in range(0,l+1,6 if a!='flinch' else 3):
        vals=cubeDist(a,t)
        print(a,t,*vals)
