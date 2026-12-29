import random
sizes=dict(lever=(258,306),
 boards=(268,268),rail=(320,74),corner=(85,75),timber=(308,82), 
 green=(120,340),ochre=(46,340),handle=(154,116),latch=(88,124),lip=(224,92),
 red=(216,302),beam=(268,84),lock=(84,88),
 teal=(242,458),lid=(282,282),
 cast=(282,274),stripe=(282,144), 
 sack=(326,152),cloth=(324,176),
 steel=(206,56),pipe=(194,30), 
 bullion=(210,145),money=(172,194),wheel=(72,72),strap=(163,30)
)
def pack():
 rng=random.Random(39)
 for i in range(12000):
  score=rng.randrange(4)
  rects=[(0,0,1024,1024)]
  res={}
  fuzz=rng.random()**2
  order=sorted(sizes,key=lambda n: (max(sizes[n]) if i%2 else sizes[n][0]*sizes[n][1])*(1+fuzz*rng.random()),reverse=True)
  for key in order:
   w,h=sizes[key]
   best=None
   for x,y,X,Y in rects:
    for rot,(a,b) in enumerate([(w+8,h+8),(h+8,w+8)]):
     dx,dy=X-x-a,Y-y-b
     if dx<0 or dy<0: continue
     val=([min(dx,dy),dx*dy+a*dy+b*dx,max(dx,dy),y+b][score],min(dx,dy),y,x,a,b,rot)
     if best is None or val<best:best=val
   if best is None:break
   _,_,y,x,a,b,rot=best
   res[key]=(x+4,y+4,rot)
   r=[]
   for l,t,L,T in rects:
    if l>=x+a or t>=y+b or L<=x or T<=y: r.append((l,t,L,T));continue
    if x>l:r.append((l,t,x,T))
    if y>t:r.append((l,t,L,y))
    if L>x+a:r.append((x+a,t,L,T))
    if T>y+b:r.append((l,y+b,L,T))
   rects=[p for p in r if not any(q!=p and q[0]<=p[0] and q[1]<=p[1] and q[2]>=p[2] and q[3]>=p[3] for q in r)]
  if len(res)==len(order): return res
if __name__=='__main__':
 print(sum((w+8)*(h+8) for w,h in sizes.values())/1024**2)
 print(pack())
