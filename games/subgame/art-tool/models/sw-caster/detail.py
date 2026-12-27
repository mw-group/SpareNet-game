from checks import *
def detail(ms):
 n,t,D=motions()
 h,b,a,l=ms;bot=proxy(bottle(),'flask')
 counts=defaultdict(Counter);points=defaultdict(Counter)
 testkeys=['ready','run','roll','climb','heavy','sit-down','great-heavy','pole-walk','wash','die','maul-run','great-ready','idle','guard','walk']
 for batch in np.array_split(np.arange(len(n)),64):
  P={m.name:deform(m.p,wmatrix(m),D[batch]) for m in ms+[bot]}
  for j,i in enumerate(batch):
   p=P[b.name][j]
   x=tree(p,b.f)
   for key,m in [('leg',l),('hood',h),('arm',a),('flask',bot)]:
    q=P[m.name][j];y=tree(q,m.f)
    hit=x.overlap(y)
    for f,g in hit:
     k=str(b.tags[f])
     counts['total'][k+' '+key]+=1
     if n[i] in testkeys:counts[str(n[i])][k+' '+key]+=1
     points[key+' '+k].update(b.f[f].tolist())
 for k,c in counts.items():print(k,c.most_common(14))
 for k,c in points.items():
  if len(c)>0:print(k,c.most_common(12))
