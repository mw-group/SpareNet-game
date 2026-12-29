import json
# Six planar families. Split at every fold-over and disconnected region.
# Track charts explicitly for baking and the seam-constrained LOD.
charts=[];objects=[]; big=[]
for idx,(ob,mat,w,n,bone,a) in enumerate(parts):
 def data(o):
  m=o.data; v=np.array([v.co[:] for v in m.vertices]);f=np.array([f.vertices[:] for f in m.polygons])
  cn=np.array([l.vector[:] for l in m.corner_normals]).reshape(-1,3,3)
  return v,f,cn
 hv,hf,hn=data(high[idx])
 big.append(np.concatenate([hv[hf],hn],axis=2))
 mesh=ob.data
 v,f,cn=data(ob);p=v[f]; norm=np.array([t.normal[:] for t in mesh.polygons])
 axis=np.argmax(abs(norm),axis=1)
 k=axis+3*(norm[np.arange(len(f)),axis]<0)
 edges={}; adj=[[] for _ in f]
 for j,tri in enumerate(f):
  for e in range(3):
   key=tuple(sorted((tri[e],tri[(e+1)%3])))
   if key in edges:
    i=edges[key];adj[i].append(j);adj[j].append(i)
   else:edges[key]=j
 seen=set();uv=np.zeros((len(f),3,2));isle=np.zeros(len(f),int)
 for j,t in enumerate(f):
  if j in seen:continue
  q=[j];seen.add(j)
  for i in q:
   for h in adj[i]:
    if h not in seen and k[h]==k[j]:q.append(h);seen.add(h)
  ax=axis[j];flat=p[q][:,:,[ (ax+1)%3,(ax+2)%3 ]].copy()
  if k[j]>2:flat[:,:,0]*=-1
  flat-=flat.min((0,1))
  weight=(1.18 if mat in ('rear','hammer','slide','sight','lever') else .72 if mat in ('mag','guide') else 1)
  if mat=='silver' and ax==1 and flat.max()<22:weight=.85
  dim=flat.max((0,1))
  isle[q]=len(charts)
  charts.append((dim*weight,uv,q,flat*weight))
 objects.append([v,f,cn,uv,isle])
 print(mat,'charts',len(set(isle)), 'deg',sum(np.linalg.norm(norm,axis=1)<.95))
# Best fit rectangular strip bin pack, always use 18px gutters
def pack(scale):
 order=sorted(range(len(charts)),key=lambda i:-max(charts[i][0]))
 free=[(0,0,4096,4096)]; loc={}
 for i in order:
  w,h=[math.ceil(s*scale)+19 for s in charts[i][0]]
  best=(1e12,)
  for j,(x,y,a,b) in enumerate(free):
   if a>=w and b>=h:best=min(best,(min(a-w,b-h),a*b,j,False))
   if a>=h and b>=w:best=min(best,(min(a-h,b-w),a*b,j,True))
  if len(best)==1:return
  _,_,j,spin=best;x,y,a,b=free.pop(j)
  if spin:w,h=h,w
  loc[i]=(x+9.5,y+9.5,spin)
  if a-w>b-h: add=[(x+w,y,a-w,b),(x,y+h,w,b-h)]
  else:add=[(x+w,y,a-w,h),(x,y+h,a,b-h)]
  free.extend(r for r in add if min(r[2:])>=19)
 return loc
s=round((4096**2/sum(np.prod(c[0]) for c in charts))**.5,1)
while True:
 loc=pack(s)
 if loc:break
 s-=.2
print('density',s,'charts',len(charts))
for i,(size,uv,q,flat) in enumerate(charts):
 x,y,spin=loc[i]
 if spin:flat=np.stack((flat[:,:,1],size[0]-flat[:,:,0]),axis=2)
 uv[q]=(flat*s+[x,y])/4096
arrays={}; meta=[]
for idx,((v,f,cn,uv,isle),(ob,mat,w,n,bone,a)) in enumerate(zip(objects,parts)):
 mesh=ob.data
 layer=mesh.uv_layers.new()
 layer.uv.foreach_set('vector',uv.astype('f').ravel())
 mesh.calc_tangents()
 tans=np.array([(*l.tangent,l.bitangent_sign) for l in mesh.loops]).reshape(-1,3,4)
 arrays.update({str(idx)+k:val for k,val in zip('vfnuti',(v,f,cn,uv,tans,isle))})
 meta.append([ob.name,mat,bone,len(f),len(big[idx])])
np.savez('tmp/lo.npz',**arrays)
json.dump(meta,open('tmp/parts.json','w'))
np.concatenate(big).astype('f').tofile('tmp/hi.bin')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/tooling.blend'),compress=True)
code('lod')
