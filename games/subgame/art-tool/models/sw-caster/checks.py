from stress import *
from mathutils.bvhtree import BVHTree
from types import SimpleNamespace as NS
import time,csv
def proxy(d,label):
 return NS(p=d['p'],f=d['f'],name=label,tags=np.array([label]*len(d['f'])),w=d['w'])
def tree(p,f):return BVHTree.FromPolygons(p.tolist(),f if isinstance(f,list) else f.tolist(),all_triangles=True)
def check(ms,args):
 h,b,a,l=ms;H,B,A,L=[proxy(m,'old'+str(i)) for i,m in enumerate(old)];bot=proxy(bottle(),'flask')
 def close(p,q):
  x=tree(p.p,p.f);y=tree(q.p,q.f)
  hits=x.overlap(y)
  if p is q:
   hits=[(i,j) for i,j in hits if j>i and not set(p.f[i])&set(q.f[j])]
  print(p.name,q.name,len(hits),Counter((str(p.tags[i]),str(q.tags[j])) for i,j in hits).most_common(16))
  if hits:
   ix=sorted(set(p.f[[i for i,j in hits]].ravel().tolist()))
   jx=sorted(set(q.f[[j for i,j in hits]].ravel().tolist()))
   print('  ids',ix[:45],jx[:45])
  if p is not q:
   for m,t in [(p,y),(q,x)]:
    bad=[(round(d,2),i,m.p[i].round().astype(int).tolist()) for i,P in enumerate(m.p) if (d:=t.find_nearest(P)[3])<10]
    if bad:print('   near',m.name,len(bad),sorted(bad)[:7])
 for m in ms:close(m,m)
 for p,q in [(h,b),(h,B),(H,b),(a,b),(a,B),(A,b),(l,b),(l,B),(L,b),(b,bot)]:close(p,q)
 if 'audit' not in args:return
 n,t,D=motions()
 t0=time.time()
 segments={}
 def seg(label,m,cond):
  f=m.f[cond]
  ids,idx=np.unique(f,return_inverse=True)
  segments[label]=(m,ids,idx.reshape(-1,3).tolist())
 def select(m,*tags):return np.isin(m.tags,tags)
 seg('skirt',b,select(b,'front','back','inset','ventR','ventL','flyL','flyR','stormL','stormR')&(b.p[b.f,2].min(1)<1080))
 seg('trunk',b,select(b,'front','back','yoke','neck')&(b.p[b.f,2].max(1)>770)&(abs(b.p[b.f,0].mean(1))<206))
 seg('shoulder',b,select(b,'yoke','neck','sleeveL','sleeveR'))
 seg('upper',b,select(b,'sleeveL','sleeveR'))
 seg('lower',a,select(a,'gloveR','gloveL'))
 seg('leg',l,slice(None));seg('hood',h,slice(None));seg('bottle',bot,slice(None))
 seg('apron',b,b.p[b.f,2].min(1)<1150)
 pairs=[('leg','skirt',1),('upper','trunk',-1),('lower','trunk',-1),('shoulder','hood',-1),('bottle','apron',-1)]
 whole=ms+[bot];rows=[];contacts=[]
 stretchvals=np.array([stretch(m,D).max(1) for m in ms]).T
 print('stretch',stretchvals.max(0))
 regions=defaultdict(Counter)
 for batch in np.array_split(np.arange(len(n)),40):
  P={m.name:deform(m.p,wmatrix(m),D[batch]) for m in whole}
  for j,i in enumerate(batch):
   s={}
   for key,(m,ids,f) in segments.items():
    p=P[m.name][j,ids];s[key]=(tree(p,f),p,f,ids)
   row=[n[i],t[i]]
   exposed=0.
   for u,v,sign in pairs:
    x,p,f,ids=s[u];y,q,g,jds=s[v]
    hit=x.overlap(y)
    if u=='upper':
     # Sharing the seam at the armscye is not a collision.
     hit=[(r,c) for r,c in hit if not set(ids[f[r]])&set(jds[g[c]])]
    deep=0.
    if hit:
     if u=='leg':
      # Extra check for a trouser vertex actually poking outside the shell.
      # Cast out from that vertex perpendicular to the nearest cloth face.
      # Then check for a panel immediately behind it in the opposite direction.
      full=tree(P[b.name][j],b.f)
     # Signed depth of the incident vertices relative to the nearest face.
     # Use the normal component at an open border (not distance along it).
     # Check both surfaces. Outer cloth goes into the leg, not vice versa.
     for xyz,indices,tris,mesh,orient,first in [(p,{r for r,_ in hit},f,y,sign,True),(q,{c for _,c in hit},g,x,-1,False)]:
      for k in {k for j0 in indices for k in tris[j0]}:
       pt=xyz[k]
       near,no,ix,d=mesh.find_nearest(pt)
       amount=orient*np.dot(pt-near,no)
       if amount>deep:deep=amount
       if u=='leg' and first and amount>exposed:
        vtx=pt+np.array(no)*.01
        if full.ray_cast(vtx,no)[0] is None and x.ray_cast(vtx,no)[0] is None:
         site,normal,face,dist=full.ray_cast(vtx,-no)
         if site is not None and dist<amount+1. and normal.dot(no)>.01:
          exposed=amount
       if amount>8:
        ids0,ids1=(ids,jds) if first else (jds,ids)
        tri=(g if first else f)[ix]
        contacts.append([i,u,int(first),int(ids0[k]),*ids1[tri].tolist(),round(amount,2)])
       if first and amount>10:regions[u][int(ids[k])]+=1
    row.extend([len(hit),round(deep,3)])
   rows.append(row+stretchvals[i].tolist()+[round(exposed,3)])
 with open('tmp/points.csv','w') as fp:csv.writer(fp).writerows(contacts)
 with open('tmp/audit.csv','w') as fp:
  writer=csv.writer(fp)
  writer.writerow(['clip','t']+[z for u,v,s in pairs for z in (u+'-hits',u+'-mm')]+[m.name for m in ms]+['leg-outward-mm']);writer.writerows(rows)
 for j,(u,_,_) in enumerate(pairs):
  z=np.array([r[2+2*j:4+2*j] for r in rows]);print(u,'contacts',sum(z[:,0]>0),'>20',sum(z[:,1]>20),'max',z[:,1].max(),Counter(n[z[:,1]>20]).most_common(8),regions[u].most_common(12))
 print('analysis seconds',time.time()-t0)

def locate(ms):
 h,b,a,l=ms
 bt=proxy(bottle(),'flask');n,t,D=motions()
 for key,it in [('sit-table',2),('run',1),('climb',0),('great-heavy',4),('heavy',2),('die',2),('rest',1),('guard',1),('ready',2)]:
  R=D[n==key][it]
  T=np.linalg.inv(R[-1])@R
  P=deform(b.p,wmatrix(b),T[None])[0]
  x=tree(P,b.f)
  for o in [bt,l]:
   q=deform(o.p,wmatrix(o),T[None])[0]
   y=tree(q,o.f)
   hit=x.overlap(y)
   if not hit:continue
   mask=[f for f,g in hit]
   print(key,o.name,len(hit),Counter(b.tags[mask]))
   ids=set(b.f[mask].ravel().tolist())
   if o==bt:
    for ii in sorted(ids):
     d=y.find_nearest(P[ii]);print(ii,b.p[ii].round().astype(int),P[ii].round().astype(int),round(d[-1],1),np.dot(P[ii]-d[0],d[1])<0,{k:round(v,2) for k,v in b.w[ii].items()})
   else:print('trouser ids',sorted(set(o.f[[g for f,g in hit]].ravel().tolist()))[:50], 'coat ids',sorted(ids)[:26])
