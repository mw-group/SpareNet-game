# Find the lowest distortion fit of short or sheared UV triangles inside
# their assigned trim. Preserve the original orientation and sample centre.
def resolve(k,uv,P):
 x,y,w,h=areas[k]
 left=np.array((x+5.5,y+5.5));sz=np.array((w-11,h-11))
 p=np.array(uv);p0=p.copy()
 avg=p.mean(0)
 def fit(q):
  return np.clip(q+np.clip([0,0],left-q.min(0),left+sz-q.max(0)),left,left+sz)
 def det(a):
  e,f=a[1:]-a[0]
  return abs(e[0]*f[1]-e[1]*f[0])
 t0=det(p);target=2*P.area*71**2
 if t0<target:
  if t0<.02*target:
   # The end of a shaped strip can collapse on a single scanline.
   i=np.argmax([np.linalg.norm(b-a) for a,b in cycle(list(p))]);j=(i+1)%3
   l=p[j]-p[i];p[(i+2)%3]+=np.array([-l[1],l[0]])*target/max(.01,l@l)
   t0=det(p)
  p=(p-p.mean(0))*sqrt(target/max(t0,.001))+avg
 if (np.ptp(p,axis=0)>sz).any():
  q=fit(p0)
  # adapt to the trim aspect ratio
  r=np.minimum(1,sz/np.maximum(1,np.ptp(p,axis=0)))
  i=np.argmax(r)
  r[i]/=r.prod()
  p=(p-avg)*r+avg
  if (np.ptp(p,axis=0)>sz+.01).any() or det(p)<target*.997:
   pp=fit(p0);rel=(pp-left)/sz
   if det(rel)*np.prod(sz)>=target:return pp
   kk={'deck':'plank','oak':'plank','tar':'plank','deep':'slate','slate':'stone','wall':'wash'}.get(k,k)
   if np.prod(sz)<target or kk!=k and k in ('tar','deck','deep','slate'):
    x,y,w,h=areas[kk];left=np.array((x+5.5,y+5.5));sz=np.array((w-11,h-11))
   p=left+sz*np.array([[0,0],[1,0],[.54,min(1,target/np.prod(sz)+.04)]])
 return fit(p)
