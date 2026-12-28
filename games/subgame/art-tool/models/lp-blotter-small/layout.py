dims={"collar":(92,45),"rubber":(74,74),"fastener":(46,46),"clay":(54,54),"eye":(36,24),'dial':(228,228),'rear':(156,156),'shell':(196,54),'bell':(144,74),'foot':(82,42),'steel':(76,36),
'cup':(360,150),'grip':(84,60),'brew':(184,184),'basecup':(66,66),
'pot':(212,108),'soil':(92,92),'leaf':(78,142),'leaf2':(78,142),'under':(58,94),'stem':(42,56),
'shade':(230,100),'light':(152,152),'base':(176,68),'brass':(68,36),'joint':(58,58),'bulb':(64,52),
'biscuit':(224,224),'crust':(82,82),
'glass':(174,100),'glass2':(174,100),
'pin':(146,104),'candy':(62,62),
'pearl':(132,132),'pink':(90,90),
'wire':(156,34)}
for col in ('gold','silver','copper'):
 dims[col]=(104,104)
 dims[col+'rim']=(108,28)
for i in range(12):dims['die'+str(i)]=(88,88)
# Maximal rectangles packing, deterministic in both Python runtimes
pad=6
def pack(scale):
 free=[(0,0,1024,1024)]
 rects={}
 for key in sorted(dims,key=lambda k: -max(dims[k])**1.2*min(dims[k])**.45):
  w,h=[round(k*scale)+2*pad for k in dims[key]]
  opts=[(min(W-w,H-h),max(W-w,H-h),x,y) for x,y,W,H in free if W>=w and H>=h]
  if not opts:return
  a,b,x,y=min(opts)
  rects[key]=(x+pad,y+pad,w-2*pad,h-2*pad)
  dst=[]
  for i,j,m,n in free:
   if i+m<=x or j+n<=y or x+w<=i or y+h<=j:dst.append((i,j,m,n))
   else:
    if i<x:dst.append((i,j,x-i,n))
    if j<y:dst.append((i,j,m,y-j))
    if i+m>x+w:dst.append((x+w,j,i+m-x-w,n))
    if j+n>y+h:dst.append((i,y+h,m,j+n-y-h))
  dst=sorted(set(dst),key=lambda p:-p[2]*p[3])
  free=[]
  for i,j,m,n in dst:
   if not any(i>=a and j>=b and i+m<=a+c and j+n<=b+d for a,b,c,d in free): free.append((i,j,m,n))
 return rects
for scale in range(120,96,-1):
 rect=pack(scale/100)
 if rect:break
if __name__=='__main__':print(scale,rect)
# Pairs of chocolate, sweet crumb and stray nibs. Position in the disc of dough.
chips=[(-.59,.38,.102),(-.16,.68,.093),(.36,.57,.115),(.70,.12,.085),(.22,.19,.076),(-.23,.24,.118),(-.70,-.135,.074),(-.44,-.48,.105),(-.04,-.19,.077),(.46,-.28,.124),(.14,-.695,.099),(.635,.36,.037),(-.48,.16,.03),(-.22,-.61,.043),(.63,-.47,.041),(-.085,.39,.032),(.13,-.445,.037),(.33,-.065,.024)]
# Local horizontal, vertical and outward basis for each face
faces=[((1,0,0),(0,1,0),(0,0,1)),((0,1,0),(0,0,1),(1,0,0)),((-1,0,0),(0,0,1),(0,1,0)),((1,0,0),(0,-1,0),(0,0,-1)),((0,-1,0),(0,0,1),(-1,0,0)),((1,0,0),(0,0,1),(0,-1,0))]
