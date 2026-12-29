"""Padded trim layouts in pixels. Each trim has its own relief master."""
sizes={
    **{'wood'+str(i):(1416,140 if i!=0 else 164) for i in range(6)},
    'rail':(1512,176),'beam':(1512,176),'oak':(1504,168),
    'end':(204,168),
    'case0':(288,1024),'case1':(288,1024),'case2':(288,1024),'case3':(288,1024),
    'lip':(1240,299),'olive':(680,242),
    'rust0':(742,1344),'rust1':(742,1344),'door':(950,520),'frame':(1280,202),
    'drum0':(1152,1112),'drum1':(1152,1112),'lid':(754,754),
    'cast':(1344,928),'stripe':(1344,370),
    'sack0':(922,426),'sack1':(922,426),'sack2':(922,426),'cloth':(760,760),
    'money':(938,810),'gold':(426,290),
    'steel':(1300,210),'iron':(792,136),'nickel':(1030,116),'strap':(768,108),
    'tyre':(354,108),'wheel':(214,214),'seal':(148,148),'nut':(110,110),'plug':(174,174)
}
import random
def pack():
 rng=random.Random(39)
 for i in range(1000):
  score=rng.randrange(4)
  rects=[(0,0,4096,4096)]
  res={}
  fuzz=rng.random()**2
  order=sorted(sizes,key=lambda n: (max(sizes[n]) if i%2 else sizes[n][0]*sizes[n][1])*(1+fuzz*rng.random()),reverse=True)
  for key in order:
   w,h=sizes[key]
   best=None
   for x,y,X,Y in rects:
    for rot,(a,b) in enumerate([(w+20,h+20),(h+20,w+20)]):
     dx,dy=X-x-a,Y-y-b
     if dx<0 or dy<0: continue
     val=([min(dx,dy),dx*dy+a*dy+b*dx,max(dx,dy),y+b][score],min(dx,dy),y,x,a,b,rot)
     if best is None or val<best:best=val
   if best is None:break
   _,_,y,x,a,b,rot=best
   res[key]=(x+10,y+10,rot)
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
 print(sum((w+20)*(h+20) for w,h in sizes.values())/4096**2)
 print(pack())
