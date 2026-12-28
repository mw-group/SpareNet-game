# Last hand edits on the tucked poses
x,y,z=xyz.copy().T*1000
u=abs(x)
def brush(cx,cy,cz,r):
 return np.exp(-((u-cx)**2+(y-cy)**2+(z-cz)**2)/r**2)
def bias(bname,amt):
 wt[:]*=(1-amt)[:,None];wt[:,bones.index(bname)]+=amt
bias('hips',mark('foot')*(.095*brush(162,-142,90,75)+.086*brush(237,-70,30,66)))
for s in [-1,1]:
 bias('leg2'+side(s),mark('foot')*(x*s>0)*.072*brush(64,-44,118,47))
bias('chest',mark('paw')*.135*brush(320,20,336,51))
limit()
xyz[:,1]+=mark('paw')*.012*brush(358,-72,323,64)
xyz[:,0]+=np.sign(x)*mark('torso')*(-.009*brush(220,0,360,95))
xyz[:,0]+=np.sign(x)*mark('paw')*.008*brush(217,-70,484,74)
xyz[:,1]+=mark('skull')*.008*brush(0,-328,772,43)
bias('chest',.088*mark('torso')*brush(220,41,332,81)+.072*mark('paw')*brush(327,-19,301,34))
bias('hips',.095*mark('torso')*brush(44,-194,239,74)+.091*mark('foot')*brush(165,-120,71,64))
for s in [-1,1]:
 bias('leg2'+side(s),mark('foot')*(s*x>0)*.060*brush(69,-49,108,33))
limit()
xyz[:,0]-=np.sign(x)*mark('paw')*.006*brush(455,29,285,38)
xyz[:,2]+=mark('paw')*.0075*brush(426,36,277,43)
# retain the soft volume of the back of the mittens, the ankles and the heels
ip=xyz.copy()
a,b,h=ip.T*1000
w=abs(a)
q=mark('paw')*ease(197,320,w)
xyz[:,1]+=q*.009*ease(20,85,b)*ease(330,380,h)
xyz[:,0]+=q*np.sign(a)*.002
xyz[mark('head'),2]=1.2
# Round each fingertip in the plane normal to its axis, then cup the palm.
if 'oldpaw' not in args:
 for s in [-1,1]:
  for zname in ['digit0','digit1','digit2','thumb']:
   th=zname=='thumb'
   chosen=zone==zname+side(s)
   rings=[np.unique(tr[chosen][uv[chosen,:,1]==j]) for j in np.unique(uv[chosen,:,1])]
   centers=np.array([xyz[ids].mean(0) for ids in rings])
   axis=unit(centers[-1]-centers[1])
   for j,idx in enumerate(rings):
    if j==0:continue
    c=centers[j]
    if j==len(rings)-1:
     xyz[idx]=centers[-2]+axis*(.010 if th else .008)
     continue
    f=ease(.5,len(rings)-2.3,j)
    rim=xyz[idx]-c
    d=rim-axis*(rim@axis)[:,None]
    coords,sig,R=np.linalg.svd(d,full_matrices=False)
    radius=np.array(([.031,.026] if j<4 else [.023,.021]) if th else ([.028,.0143] if j<3 else [.021,.0127]))
    arc=coords[:,:2]@(R[:2]*radius[:,None]*sqrt(len(idx)/2))
    xyz[idx]=c+rim*(1-.61*f)+arc*.61*f
   if th:
    for j,idx in enumerate(rings):
     xyz[idx]+=ease(0,4,j)*np.array([-.002*s,.003,.005])
  xyz[:,0]-=s*mark('paw'+side(s))*.008*brush(456,25,289,36)
  xyz[:,2]+=mark('paw'+side(s))*.0045*brush(456,25,289,39)
  for j,idx in enumerate(rings):
   xyz[idx,1]+=.010*ease(.6,4,j)
   xyz[idx,2]+=.003*ease(.6,4,j)
