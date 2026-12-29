from forms import *
import subprocess,os
def pack():
 def layout(scale):
  rects=sorted([(i,ceil(w*scale)+20,ceil(h*scale)+20) for i,(w,h) in enumerate(charts)],key=lambda r:-max(r[1:]))
  free=[(0,0,4096,4096)]
  result={}
  for i,x,y in rects:
   best=min(((min(w-a,h-b),max(w-a,h-b),u,v,a,b,flip) for u,v,w,h in free for a,b,flip in [(x,y,False),(y,x,True)] if w>=a and h>=b),default=None)
   if best is None:return
   _,_,u,v,a,b,flip=best
   result[i]=(u+10,v+10,a-20,b-20,flip)
   save=[]
   for l,t,w,h in free:
    if l>=u+a or t>=v+b or l+w<=u or t+h<=v:save.append((l,t,w,h));continue
    if l<u:save.append((l,t,u-l,h))
    if t<v:save.append((l,t,w,v-t))
    if u+a<l+w:save.append((u+a,t,l+w-u-a,h))
    if v+b<t+h:save.append((l,v+b,w,t+h-v-b))
   free=[]
   for l,t,w,h in set(save):
    if min(w,h)>18 and not any((l,t,w,h)!=(r,s,x,y) and l>=r and t>=s and l+w<=r+x and t+h<=s+y for r,s,x,y in save):free.append((l,t,w,h))
  return result
 scale=4096/sqrt(sum(a*b for a,b in charts))
 while not (grid:=layout(scale)):scale*=.98
 print('texels/mm',scale,'charts',len(grid),'efficiency',sum(w*h for _,_,w,h,_ in grid.values())/4096**2,flush=True)
 return grid
def make_base(form,grid):
 me=bpy.data.meshes.new(names[form.k])
 me.from_pydata(form.v,[],form.f)
 me.update()
 me.shade_smooth()
 u=me.uv_layers.new(name='UVMap')
 data=[]
 for i,q in enumerate(form.uv):
  x,y,w,h,r=grid[form.c[i]]
  for a,b in q:
   if r:a,b=b,1-a
   data.extend(((x+w*a)/4096,1-(y+h*b)/4096))
 u.data.foreach_set('uv',data)
 for k in range(12):me.materials.append(bpy.data.materials.get(str(k)) or bpy.data.materials.new(str(k)))
 me.polygons.foreach_set('material_index',np.array(form.mat,np.int32))
 obj=bpy.data.objects.new(names[form.k],me);bpy.context.collection.objects.link(obj)
 return obj
def arr(seq,attr,n=3,typ=np.float32):
 a=np.empty((len(seq),n),typ);seq.foreach_get(attr,a.ravel());return a
def meshdata(me):
 me.calc_loop_triangles()
 ix=arr(me.loop_triangles,'loops',3,np.int32)
 f=arr(me.loop_triangles,'polygon_index',1,np.int32).ravel()
 v=arr(me.loops,'vertex_index',1,np.int32).ravel()
 uv=arr(me.uv_layers[0].data,'uv',2)
 return ix,f,v,uv,arr(me.vertices,'co'),arr(me.vertices,'normal')
def high(obj,k,file):
 # Dense Catmull-Clark sculpt with direct UV correspondence to retopology cage
 mod=obj.modifiers.new('Cast radii','SUBSURF');mod.levels=3;mod.uv_smooth='NONE'
 dg=bpy.context.evaluated_depsgraph_get()
 ob=obj.evaluated_get(dg);me=ob.to_mesh()
 p=arr(me.vertices,'co');n=arr(me.vertices,'normal');x,y,z=p.T;r=np.hypot(x,y);t=np.arctan2(y,x)
 rng=np.random.default_rng(171+k)
 disp=.022*np.sin(x*1.9+z*.23)*np.sin(y*2-z*1.36)+rng.normal(0,.012,len(p))
 if k==3:
  disp*=.44
  disp+=np.where(z>163,.39*np.sin(t*11-z*.5)+.18*np.sin(t*19+z*.15),.055*np.cos(t*7+z*.24))
 else:
  disp+=np.where((r>11)&(r<14)&(z>H[k]+1.6)&(z<H[k]+5),.155*np.cos(54*t),0)
  disp+=np.where((abs(y)>8)&(abs(y)<10)&(abs(x+8)<2.4)&(abs(z-H[k]-12.3)<.46),-.36,0)
  if k==0:
   disp+=np.where((z>33.5)&(z<37.2)&(r>32),.125*np.sin(t*108+2*z),0)
  if k==1:
   for a,h in [(1,71),(4,24),(5.6,48),(2,33)]:
    disp-=.72*np.exp(-((np.sin((t-a)*.5)*10)**2+((z-h)/4)**2))*(r<29)
  if k==2:
   disp+=np.where(((z>1.9)&(z<5)|(z>84.8)&(z<88))&(r>25)&(r<27),.22*np.cos(68*t+z*1.45)*np.cos(68*t-z*1.45),0)
 p+=n*disp[:,None]
 me.vertices.foreach_set('co',p.ravel());me.update()
 ix,f,v,uv,p,n=meshdata(me)
 mat=arr(me.polygons,'material_index',1,np.int32)[f]
 print(names[k],'high',len(ix),'triangles',flush=True)
 np.array([len(p),len(ix)],np.int32).tofile(file)
 np.hstack([p,n]).astype('f').tofile(file)
 out=np.zeros((len(ix),10),np.float32)
 out.view('i')[:,:3]=v[ix];out.view('i')[:,3:4]=mat
 out[:,4:]=uv[ix].reshape(-1,6);out.tofile(file)
 ob.to_mesh_clear()
 obj.modifiers.remove(mod)
def low(obj,form,file):
 import bmesh
 me=obj.data
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=list(bm.faces))
 bm.to_mesh(me);bm.free();me.update();me.calc_tangents()
 ix,f,v,uv,p,n=meshdata(me)
 tan=arr(me.loops,'tangent')
 s=arr(me.loops,'bitangent_sign',1)
 # positive blender V. glTF image coordinates invert V and bitangent sign
 vdata=np.hstack([p[v],n[v],tan,s,uv])
 np.array([len(ix)],np.int32).tofile(file)
 vdata[ix].astype('f').tofile(file)
 # preserve original loop tangent splits
 ids,lookup=np.unique(vdata,axis=0,return_index=True,return_inverse=True)[1:]
 np.savez('tmp/'+names[form.k]+'.npz',vd=vdata[ids],tri=lookup.ravel()[ix],bones=np.array(form.b)[v[ids]],faces=len(ix))
def build(ff):
 # Reserve a separate UV rectangle for the lit wick and its tip
 first=len(charts);charts.extend([[8,14],[2,2]])
 grid=pack()
 np.save("tmp/flameuv.npy",np.array([grid[first],grid[first+1]],int))
 with open('tmp/bake.bin','wb') as file:
  for form in ff:
   ob=make_base(form,grid);high(ob,form.k,file);low(ob,form,file)
def flame():
 form=Form(4);rows=[]
 for x,y,z,w in [(10,2,201,4),(10,3,205,8),(12,2,210,9),(14,3,216,6),(11,4,223,4.4),(11,5,227,3.1),(15,6,233,1.15)]:
  rows.append([V((x+w*cos(t),y+w*.58*sin(t),z+w*.58*sin(t*2+z*.39))) for t in [tau*j/8 for j in range(8)]])
 form.loft(rows,6,'part2',bottom=False)
 ids=sorted(set(form.c))
 grid=dict(zip(ids,np.load("tmp/flameuv.npy").tolist()))
 names.append('lit')
 ob=make_base(form,grid)
 with open('tmp/ember.bin','wb') as f:low(ob,form,f)
 names.pop()
