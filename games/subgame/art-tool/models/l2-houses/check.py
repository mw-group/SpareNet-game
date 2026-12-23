from inspect_glb import *
from collections import Counter
def check(nm):
 v,f,q,j,d=read('out/m2-'+nm+'.glb')
 v,ids=np.unique(v.round(5),axis=0,return_inverse=True); f=ids[f]
 E=Counter(tuple(sorted((i,j))) for t in f for i,j in zip(t,np.roll(t,1)))
 print(nm,len(shells(v,f)),Counter(E.values()))
 for g in sorted(shells(v,f),key=len,reverse=True)[:1]:
  for (i,j),n in E.items():
   if i in g and n!=2 and max(v[i,2],v[j,2])>0:print(n,v[i].round(2),v[j].round(2))
if __name__=='__main__':
 for n in sys.argv[1:]:check(n)
