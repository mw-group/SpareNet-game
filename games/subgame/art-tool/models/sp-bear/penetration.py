def score(k,f,details=False):
 P=posed(k,f)
 # bound the movement of an intrusion into the other region
 # nearest opposing triangle on independent charts of the surface, check facing
 bad=check(P)
 a,b=tr.T[:2]
 parts={'torso':['vest','tail'],'collar':['scarf','tab','underside'],'head':['face','nape']}
 for s in ['.L','.R']:
  parts['ear'+s]=['ear'+s]
  parts['hand'+s]=['paw'+s,'thumb'+s]+['digit%d'%i+s for i in range(3)]
  parts['leg'+s]=['foot'+s]
 parts["tongue"]=["tongue"]
 parts["mouth"]=["lip","throat"]
 label={j:t for t,m in parts.items() for j in m}
 trees={}
 def tree(t):
  if t not in trees:
   faces=tr[np.isin(zone,parts[t])]
   trees[t]=BVHTree.FromPolygons(P,faces,all_triangles=True)
  return trees[t]
 scores={}
 for s,t in set((label.get(zone[i]),label.get(zone[j])) for i,j in bad):
  if s is None or t is None or t==s:continue
  for n,m in [(s,t),(t,s)]:
   test=tree(m)
   me=tree(n)
   pts=np.unique(tr[np.isin(zone,parts[n])])
   for j in pts:
    p=P[j]
    close,nn,idx,dd=test.find_nearest(p,.14)
    if not dd or dd<=.001:continue
    if (np.array(close)-p)@nn<dd*.97:continue
    # require that the intrusion is within a neighbourhood of the intersection 
    D=test.ray_cast(p,nn,.13)
    if D[0] is None or D[1].dot(nn)<.5:continue
    if me.ray_cast(p+.0003*np.array(nn),nn,dd)[0] is not None:continue
    if dd>=.020:
     # An open region alone can classify points outside the solid as inside.
     # Resolve deep candidates by winding of the entire surface, minus
     # the triangles incident on the vertex under examination.
     t=tr[np.all(tr!=j,axis=1)]
     A,B,C=normalized(P[t]-p).transpose(1,0,2)
     num=(np.cross(A,B)*C).sum(1)
     den=1+((A*B)+(B*C)+(C*A)).sum(1)
     if np.arctan2(num,den).sum()<2*pi:continue
    sc=round(dd*1000,3)
    pair=n+'>'+m
    if sc>scores.get(pair,(0,0))[0]:scores[pair]=(sc,int(j))
 if details:print(k,f,len(bad),scores)
 return scores
worst=(0,'','',0)
for k,m in poses.items():
 results=defaultdict(list)
 for f in range(len(m)):
  for key,(v,j) in score(k,f).items():
   worst=max(worst,(v,k,key,f))
   if v>12:results[key].append((v,f,j))
 print(k,{s:(max(arr),len(arr)) for s,arr in results.items()})
print("Deepest sampled contact",worst)
