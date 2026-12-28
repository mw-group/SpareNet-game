# A socket cut can split a painted chart into patches touching at one point.
# Repack those patches independently, preserving the original brush coordinates.
def crop(u,v,fn,args,x,y,w,h):
 return fn(x+w*u,y+h*v,*args)
def separate(atlas,models):
 old=atlas.maps;atlas.maps=[]
 for s in models.values():
  links=collections.defaultdict(list)
  for i,(vs,uv) in enumerate(zip(s.f,s.uv)):
   for a in range(3):
    edge=tuple(sorted((vs[j],uv[j][0],round(float(uv[j][1]),8),round(float(uv[j][2]),8)) for j in (a,(a+1)%3)))
    links[edge].append(i)
  for part in components(links.values()):
   key=s.uv[min(part)][0][0]
   w,h,fn,args=old[key]
   Q=A([q[1:] for i in part for q in s.uv[i]])
   x,y=Q.min(0);dx,dy=np.ptp(Q,0)
   k=tile(max(20,round(w*dx)),max(20,round(h*dy)),crop,fn,args,x,y,dx,dy)
   for i in part:
    s.uv[i]=[(k,(u-x)/dx,(v-y)/dy) for _,u,v in s.uv[i]]
separate(atlas,models)
