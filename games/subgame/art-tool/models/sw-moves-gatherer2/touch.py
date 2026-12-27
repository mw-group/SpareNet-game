from motion import *
from review import *
def parts():
 ls=['drum','mantle','sleeveR','armR','handR','sleeveL','armL','handL','eye','crown','pin','tail','wisp','bundle']
 ends=[640,1464,1624,2168,2688,2848,3392,3912,4512,4740,5055,5415,5535,6039]
 return np.repeat(ls,np.diff([0]+ends))
lab=parts()
def hits(P):
 T=np.ascontiguousarray(P[F]);boxes=np.ascontiguousarray(np.stack([T.min(1),T.max(1)],1))
 ids=np.unique(lab,return_inverse=True)[1].astype(np.int32)
 buf=np.empty((20000,2),np.int32);n=lib.pairs(len(F),ptr(T),ptr(boxes),ptr(ids),ptr(buf))
 hits=defaultdict(list)
 for i,j in buf[:n]:
  # Ignore intersections at sewn edges of the same surface.
  if j<5535 and np.min(np.linalg.norm(m.p[F[i]][:,None]-m.p[F[j]],axis=-1))<.00005:continue
  hits[str(lab[i])+'-'+str(lab[j])].append((i,j))
 return hits
if __name__=='__main__':
 for n,frames in [('grasp',[0,17,35,87,93]),('gather',[15,27,31,41,58,69]),('open',[12,18,90]),('killed',[48]),('ties',[14,27,33,37,42,46,186]),('die',[30,60,88,150])]:
  for t in frames:
   D=controls(n,t);P=skin(D)
   print(n,t,{k:len(a) for k,a in hits(P).items()})
