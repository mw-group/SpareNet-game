from form import *
def report():
 counts=Counter()
 for c in charts:
  counts[c.name]+=((c.m-1)*(c.n-1)-len(c.skip))*2
 print(counts,sum(counts.values()),len(charts))
if __name__=='__main__':
 design();report()
from meshwork import assemble
def audit(cs,geo):
 v,w,f,u,l=geo;print(len(v),len(f))
 ed={}
 for k,(i,j,h) in enumerate(f):
  for a,b in [(i,j),(j,h),(h,i)]:ed.setdefault(tuple(sorted((a,b))),[]).append((a<b,cs[l[k]].name))
 print('nonmanifold',Counter(tuple(t[1] for t in a) for a in ed.values() if len(a)>2))
 print('boundaries',Counter(a[0][1] for a in ed.values() if len(a)==1))
 print('flipped',Counter(tuple(t[1] for t in a) for a in ed.values() if len(a)==2 and a[0][0]==a[1][0]))
 for c in cs:
  if c.name in ['face','cap','vest','trouser','boot','earcup','scarf','finger','webbing','sleeve']:print(c.name,c.rect)
if __name__=='__main__':audit(charts,assemble(charts))
