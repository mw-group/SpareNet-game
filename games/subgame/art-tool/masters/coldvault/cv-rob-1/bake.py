import pickle,subprocess,time
def pack(m):
 group=[c for c in charts if c['mat']==m]
 def dims(c):
  k=c['name']
  factor={'face':1.92,'lock':.78,'hair':.74,'scarf':1.08,'plate':1.18,'web':1.05,'ear':1.55,'tread':.7,'yoke':.85}.get(k,1.)
  return [max(11,d)*factor for d in c['size']]
 scale=sqrt(4096**2/sum(math.prod(dims(c)) for c in group))
 for step in range(80):
  rects=[(0,0,4096,4096)]
  for c in sorted(group,key=lambda c:-max(dims(c))):
   w,h=[int(d*scale)+22 for d in dims(c)]
   fits=[(min(W-w,H-h),max(W-w,H-h),y,x) for x,y,W,H in rects if w<=W and h<=H]
   if not fits:break
   _,_,y,x=min(fits)
   c['xywh']=x+11,y+11,w-22,h-22
   tmp=[]
   for a,b,W,H in rects:
    if a>=x+w or a+W<=x or b>=y+h or b+H<=y:tmp.append((a,b,W,H));continue
    if a<x:tmp.append((a,b,x-a,H))
    if b<y:tmp.append((a,b,W,y-b))
    if a+W>x+w:tmp.append((x+w,b,a+W-x-w,H))
    if b+H>y+h:tmp.append((a,y+h,W,b+H-y-h))
   rects=[r for j,r in enumerate(tmp) if not any(a<=r[0] and b<=r[1] and a+W>=r[0]+r[2] and b+H>=r[1]+r[3] and l!=j for l,(a,b,W,H) in enumerate(tmp))]
  else:
   print('density',m,scale,'coverage',sum(c['xywh'][2]*c['xywh'][3] for c in group)/4096**2,flush=True)
   return
  scale*=.985
 raise Exception('atlas')
for i in range(2):pack(i)
me.materials.clear()
for k in ['body','head']:me.materials.append(bpy.data.materials.new(k))
uvmap=me.uv_layers.new(name='UVMap')
for p,(f,i,uv) in zip(me.polygons,F):
 c=charts[i];x,y,w,h=c['xywh'];p.material_index=c['mat']
 lu={imap[j]:ab for j,ab in zip(f,uv)}
 for li in p.loop_indices:
  a,b=lu[me.loops[li].vertex_index];uvmap.data[li].uv=((x+w*a)/4096,(y+h*b)/4096)
# soften the control surface, preserve seam boundaries
bm=bmesh.new();bm.from_mesh(me)
for amt in [.38,.24]:
 bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary and len(v.link_edges)<=6],factor=amt,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.to_mesh(me);bm.free();me.update()
run("fit")
floor_z=min(v.co.z for v in me.vertices);tip_z=max(v.co.z for v in me.vertices)
for vtx in me.vertices:
 z=vtx.co.z;vtx.co.z+=S(1.69,tip_z,z)*(1.78-tip_z)-S(.07,floor_z,z)*floor_z
me.update()
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),.000001)
def dot(a,b):return np.sum(a*b,axis=-1)
def subdiv(v,periodic,smooth=True):
 a=v[:-1];b=v[1:];middle=(a+b)*.5
 if smooth:
  left=np.concatenate([v[-2:-1] if periodic else v[:1],a[:-1]],axis=0)
  right=np.concatenate([b[1:],v[1:2] if periodic else v[-1:]],axis=0)
  middle+=(a+b-left-right)*.0625
 q=np.empty((v.shape[0]*2-1,*v.shape[1:]))
 q[::2]=v;q[1::2]=middle
 return q
def refine(a,c,smooth=True):return subdiv(subdiv(a,c['cyclic'],smooth).swapaxes(0,1),c['loop'],smooth).swapaxes(0,1)
def render_bakes():
 t0=time.time();P=np.array(V,float);L=np.zeros_like(P)
 P[keep]=np.array([v.co for v in me.vertices])*1000;L[keep]=np.array([v.normal for v in me.vertices])
 highp=[];highf=[];fields=[]
 for c in charts:
  r=c['r'];k=c['name']
  p=refine(P[r],c);n=unit(refine(L[r],c,False))
  rows,cols=p.shape[:2]
  a,b=np.meshgrid(np.linspace(0,1,cols),np.linspace(0,1,rows))
  X,Y,Z=p.transpose(2,0,1)
  # sculpt residual tension and small bias wrinkles on dense garment
  env=np.sin(pi*b)**.55
  d=0.
  if k in ('trousers','sleeve','coat','scarf','waist','yoke'):
   length=1.6 if k=='sleeve' else 1.4
   if k=='scarf':length=.87
   stress={'trousers':np.exp(-((Z-520)/112)**2)+np.exp(-((Z-171)/80)**2)+np.exp(-((Z-760)/80)**2),'sleeve':np.exp(-((Z-1177)/112)**2),'coat':np.exp(-((Z-1111)/106)**2)}.get(k,1.)
   d=(np.sin(.136*Z+X*.07+.045*Y+1.7*np.sin(Y*.071-Z*.022))+.53*np.sin(.23*Z-.087*X+np.cos(.042*Y)))*length*(.31+stress)*env
  if k=='lock':d=.9*np.sin(6*tau*a+1.1*np.sin(9*b))*env
  if k=='web':d=.8*np.sin(4*tau*a)*env
  if k=='plate':d=1.3*np.sin(14*a+6*b)*np.cos(18*b)
  if k=='face':d=.24*np.sin(.39*Z+np.sin(.08*X))
  p+=n*np.asarray(d)[...,None]
  jj,ii=np.indices((rows-1,cols-1))
  valid=np.ones(((rows-1)//2,(cols-1)//2),bool)
  if c['end']-c['start']!=valid.size:
   valid[:]=False
   for _,_,uv in F[c['start']:c['end']]:valid[round(min(u[1] for u in uv)*valid.shape[0]),round(min(u[0] for u in uv)*valid.shape[1])]=True
  ix=(jj*cols+ii)[valid[jj//2,ii//2]]+len(highp)
  highp.extend(p.reshape(-1,3).tolist())
  highf.extend(np.stack((ix,ix+1,ix+cols+1,ix+cols),-1).tolist())
  dp,dq=np.gradient(p,axis=(1,0));hn=unit(np.cross(dp,dq))
  hn*=np.where(dot(n,hn)<0,-1,1)[...,None]
  hn=unit(hn+n*.36)
  tang=unit(dp-n*dot(dp,n)[...,None]);bit=unit(np.cross(n,tang));bit*=np.where(dot(bit,dq)<0,-1,1)[...,None]
  delta=np.stack((dot(hn,tang),dot(hn,bit)),axis=-1)
  curve=dot(np.gradient(hn,axis=1),unit(dp))+dot(np.gradient(hn,axis=0),unit(dq))
  fields.append((p,hn,delta,curve))
 print('high relief',len(highp),len(highf)*2,'time',time.time()-t0,flush=True)
 tree=bvhtree.BVHTree.FromPolygons(highp,highf)
 samples=32
 dirs=[Vector((sqrt((i+.5)/samples)*cos(2.39996*i),sqrt((i+.5)/samples)*sin(2.39996*i),sqrt(1-(i+.5)/samples))) for i in range(samples)]
 def trace(xyz,nn):
  normal=Vector(nn);origin=Vector(xyz)+normal*1.25;rot=normal.to_track_quat('Z','Y')
  occ=0.
  for r in dirs:
   dst=tree.ray_cast(origin,rot @ r,105)[3]
   if dst!=None:occ+=1/(1+dst*.037)
  return 1-min(.89,occ/samples)
 for c,(p,hn,delta,curve) in zip(charts,fields):
  ao=np.array([trace(x,n) for x,n in zip(p.reshape(-1,3).tolist(),hn.reshape(-1,3).tolist())]).reshape(p.shape[:2])
  c['data']=np.dstack((p,delta,curve,ao)).astype('f')
 print('baked',time.time()-t0,flush=True)
 pickle.dump(charts,open('tmp/plates.p','wb'))
if 'cached' not in args and 'maps' not in args:render_bakes()
if 'cached' not in args and 'bake' not in args:
 subprocess.run(['python3','pigment.py'],check=True)
if 'clearance' in args:run('trim');seating(True);ground();run('geomcheck');run('clearance')
elif 'bake' not in args:run('trim');seating(True);ground();run('geomcheck');run('export')
