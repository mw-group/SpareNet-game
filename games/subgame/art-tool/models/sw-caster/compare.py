"""Compare the vent weights over the same full clip library, then audit the best."""
import cut,mantle
from tailor import *
options=[(.31,.11,.88,.21,.19),(.63,.12,.85,.09,.25),(.37,.03,.99,.04,.43),
 (.48,.22,.78,.19,.11),(.71,.20,.96,.085,.10),(.44,.44,.96,.33,.12)]
def candidate(fit):
 mantle.fit=fit
 m=Pattern('body')
 coat(m);m.finish();adjust([m]);return m
if __name__=='__main__':
 for fit in options:
  print(fit,flush=True);candidate(fit)
def compare(ms):
 from checks import tree
 n,t,D=motions()
 # All poses, excluding duplicates (shared lower body motion across weapon sets).
 l=ms[-1];b=ms[1];keys=['hips','spine','legL','legR','shinL','shinR','footR','footL','toeR','toeL','skirtB','skirtF']
 R=np.linalg.inv(D[:,bones.index('hips')])[:,None]@D
 _,frames,count=np.unique(R[:,[bones.index(k) for k in keys]].round(3).reshape(len(n),-1),axis=0,return_index=True,return_counts=True)
 print('Unique poses',len(frames),flush=True)
 DF=R[frames];Q=deform(l.p,wmatrix(l),DF)
 f=l.f.tolist()
 sf=b.f[np.isin(b.tags,'front back inset flyR flyL ventR ventL stormR stormL'.split())&(b.p[b.f,2].min(1)<1080)]
 ids,idx=np.unique(sf,return_inverse=True);g=idx.reshape(-1,3).tolist()
 bot=bottle()
 flask=tree(bot['p'],bot['f'])
 low=bot['p'].min(0);high=bot['p'].max(0)
 to_local=np.linalg.inv(DF[:,bones.index('skirtB')])
 best=None
 for fit in options+[(.61,.61,.87,.112,1.)]:
  m=candidate(fit)
  P=deform(m.p[ids],wmatrix(m)[ids],DF)
  # Reject a candidate with any flask contact before ranking the leg samples.
  r=P@to_local[:,:3,:3].transpose(0,2,1)+to_local[:,None,:3,3]
  small=idx.reshape(-1,3)
  strike=False
  for pos in r:
   T=pos[small]
   sel=((T.min(1)<=high)&(T.max(1)>=low)).all(1)
   if sel.any() and flask.overlap(tree(pos,small[sel])):
    strike=True
    break
  if strike:
   print('Flask contact',fit,flush=True)
   continue
  vals=[];hitcount=0
  for j,(p,q) in enumerate(zip(P,Q)):
   x=tree(q,f);y=tree(p,g)
   hit=x.overlap(y);val=0
   if hit:
    hitcount+=len(hit)*count[j]
    for xyz,indices,tris,mesh,orient in [(q,{r for r,_ in hit},f,y,1),(p,{c for _,c in hit},g,x,-1)]:
     for k in {k for j0 in indices for k in tris[j0]}:
      pt=xyz[k];near,no,ix,d=mesh.find_nearest(pt);val=max(val,orient*np.dot(pt-near,no))
   vals.append(val)
  vals=np.array(vals)
  extra=(vals>np.array([40 if 'roll' in n[i] or 'fall' in n[i] else 20 for i in frames]))
  excess=int(count@extra)
  score=excess+.003*(count@vals)+.80*vals.max()+.001*hitcount+.43*(count@(vals>65))
  print('GRADE',fit,'score',round(score,2),'fails',excess,'peak',round(vals.max(),2),n[frames[vals.argmax()]],'hitcount',hitcount,flush=True)
  if best==None or score<best[0]:best=score,fit,m
 if best is None:return
 ms[1]=best[2]
 print('Selected',best[1],flush=True)
 Path('tmp/selection.txt').write_text(str(best[1]))
