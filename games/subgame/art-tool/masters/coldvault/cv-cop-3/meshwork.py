from form import *
colors=dict(pant=(42,47,64),cargo=(43,48,65),flap=(48,54,72),vest=(47,55,72),web=(51,59,76),knit=(35,40,57),cuff=(131,124,119),boot=(46,41,40),hide=(46,40,38),lace=(63,55,49),belt=(44,40,40),lid=(56,48,45),stripe=(210,201,188),steel=(73,72,70),brass=(148,124,87),dial=(26,28,32),skin=(173,119,92),finger=(176,118,92),face=(165,112,84),scarf=(128,104,83),cap=(47,47,57),visor=(47,47,57),pad=(31,30,30),olive=(84,83,61))
def rectpack(cs,D):
 # use shelf skyline packing, testing a range of scales, 20px gaps
 sizes=np.array([c.size for c in cs]); pad=20
 def arrange(scale):
  dims=np.maximum(8,np.ceil(sizes*scale).astype(int))+pad
  skyline=np.zeros(D,np.int32)
  rects=[None]*len(cs)
  for i in sorted(range(len(cs)),key=lambda i:-max(dims[i])-.32*min(dims[i])):
   w,h=map(int,dims[i]);options=[]
   for a,b,rot in [(w,h,False),(h,w,True)]:
    if a>D:continue
    xs=np.unique(np.r_[0,np.nonzero(np.diff(skyline))[0]+1,D-a])
    for x in xs[(xs>=0)&(xs+a<=D)]:
     y=int(skyline[x:x+a].max())
     if y+b<=D:options.append((y+b,y,int(x),a,b,rot))
   if not options:return
   top,y,x,a,b,rot=min(options);skyline[x:x+a]=top
   rects[i]=(x+10,y+10,w-pad,h-pad,rot)
  return rects
 lo=0;hi=D/np.sqrt(np.prod(sizes,axis=1).sum())
 for _ in range(11):
  s=(hi+lo)/2;trial=arrange(s)
  if trial is None:hi=s
  else:lo=s;chosen=trial
 for c,r in zip(cs,chosen):c.rect=r
 print(cs[0].group,round(lo,3),'pixels/mm. coverage',sum(r[2]*r[3] for r in chosen)/D**2,flush=True)
def assemble(cs,D=4096,pack=True):
 if pack:
  for group in ['body','head']:rectpack([c for c in cs if c.group==group],D)
 verts=[];weights=[];faces=[];uvs=[];labels=[];weld={}
 for ni,c in enumerate(cs):
  if not pack:c.rect=(10,10,2000,2000,False)
  x,y,w,h,r=c.rect
  grid=np.empty((c.m,c.n),int);uv=np.empty((c.m,c.n,2))
  for j,row in enumerate(c.p):
   for i,pt in enumerate(row):
    p=tuple(np.round(pt,5))
    if p not in weld:
     weld[p]=len(verts);verts.append(pt);weights.append({c.weight:1} if type(c.weight)==str else c.weight(*pt))
    grid[j,i]=weld[p]
    U,V=c.u[i]/c.u[-1],c.v[j]/c.v[-1]
    uv[j,i]=((x+h*(1-V),y+w*U) if r else (x+w*U,y+h*V))
  c.grid=grid
  for j in range(c.m-1):
   for i in range(c.n-1):
    if (j,i) in c.skip:continue
    ids=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
    if c.reverse:ids.reverse()
    if np.linalg.norm(c.p[ids[0]]-c.p[ids[2]])>np.linalg.norm(c.p[ids[1]]-c.p[ids[3]]):ids=ids[1:]+ids[:1]
    for tri in (ids[:3],[ids[k] for k in [0,2,3]]):
     f=tuple(grid[k] for k in tri)
     if len(set(f))==3:
      faces.append(f);uvs.append([uv[k] for k in tri]);labels.append(ni)
 skinfit(cs,verts,weights,weld)
 # discard unused pattern points inside armholes
 used,remap=np.unique(np.ravel(faces),return_inverse=True)
 return np.array(verts)[used]*.001,[weights[i] for i in used],remap.reshape(-1,3),np.array(uvs)/D,np.array(labels)
def skinfit(cs,verts,weights,weld):
 # diffuse joint influence following the sewn edges, keep hard kit rigid
 def transfer(c,j,i,w):
  k=weld[tuple(np.round(c.p[j,i],5))]
  weights[k]={b:a for b,a in w.items() if a>.00001}
 for c in cs:
  S=side(1 if c.p[:,:,0].mean()>0 else -1)
  for j in range(c.m):
   for i,(x,y,z) in enumerate(c.p[j]):
    name=c.name
    if name in ['trouser','rise'] and z>706:
     r=1-smooth((z-774)/188)
     a=1+69*smooth((z-722)/164);k=smooth((x+a)/(2*a))
     q=1-.72*gp(x,67)*smooth((z-705)/163)
     
     transfer(c,j,i,{'hips':1-r*q,'leg1.L':k*r*q,'leg1.R':(1-k)*r*q})
    if name in ['belt','loop','clasp','claspbar','kit','lid','popper']:transfer(c,j,i,{'hips':.72,'spine':.28})
    if name in ['watch','dial','watchband']:transfer(c,j,i,{'arm2.L':1})
    if name=='sleeve' and j<=8:
     k=cl((z-1240)/185)
     u=smooth((j-.25)/(8.8-3.2*k))
     a=smooth((abs(x)-115)/95)*(.09+.32*k)
     transfer(c,j,i,{'chest2':(1-a)*(1-u),'clavicle'+S:a*(1-u),'arm1'+S:u})
    if name in ['forearm','palm'] and z<1005:transfer(c,j,i,along(z,[(919,'hand'+S),(963,'arm2'+S)]))
    if name=='tuck' and j<4:transfer(c,j,i,along(z,[(1024,'hips'),(1114,'spine')]))
    if name=='face' and j==0:transfer(c,j,i,{'neck':.33,'head':.67})
