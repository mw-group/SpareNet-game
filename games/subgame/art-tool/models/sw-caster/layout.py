sizes=dict(front=(262,424),back=(288,424),hood=(242,162),nape=(42,46),face=(143,183),fringe=(123,46),lip=(59,15),lining=(189,39),collar=(199,32),yoke=(420,116),neck=(196,40),seat=(139,42))
for k in 'RL':
 for name,wh in dict(fist=(94,66),palm=(27,28),glove=(137,142),pants=(131,209),shoe=(143,92),sole=(35,72),sleeve=(149,86),fly=(21,99),storm=(21,99),vent=(19,99)).items():sizes[name+k]=wh
if __name__=='__main__':
 print(sum((a+9)*(b+9) for a,b in sizes.values())/768**2)
def pack():
 import random
 rng=random.Random(4)
 for shrink in [.92,.91,.90,.89]:
  sz={k:(int(a*(shrink if k not in ('face','fringe') else 1)),int(b*(shrink if k not in ('face','fringe') else 1))) for k,(a,b) in sizes.items()}
  for it in range(200):
   loc={};free=[(0,0,768,768)]
   for k in sorted(sz,key=lambda k:-((sz[k][0]*sz[k][1])**.5+max(sz[k])*.4)*rng.uniform(.68,1.32)):
    a,b=sz[k]
    c=[((min(W-w,H-h),max(W-w,H-h)),(x,y,w,h,r)) for x,y,W,H in free for w,h,r in [(a+9,b+9,0),(b+9,a+9,1)] if W>=w and H>=h]
    if not c:break
    x,y,w,h,r=min(c)[1];loc[k]=(x+4.5,y+4.5,a,b,r)
    buf=[]
    for l,t,W,H in free:
     if x>=l+W or y>=t+H or x+w<=l or y+h<=t:buf.append((l,t,W,H));continue
     if x>l:buf.append((l,t,x-l,H))
     if y>t:buf.append((l,t,W,y-t))
     if x+w<l+W:buf.append((x+w,t,l+W-x-w,H))
     if y+h<t+H:buf.append((l,y+h,W,t+H-y-h))
    free=[s for s in set(buf) if not any(u<=s[0] and v<=s[1] and u+i>=s[0]+s[2] and v+j>=s[1]+s[3] and s!=(u,v,i,j) for u,v,i,j in buf)]
   if len(loc)==len(sz):return loc
if __name__=='__main__':print(pack())
