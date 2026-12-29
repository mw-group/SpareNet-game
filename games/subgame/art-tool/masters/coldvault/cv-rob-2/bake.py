# Dense subdivided surface and UV-space transfer to the skinned cage.
from mathutils.bvhtree import BVHTree
import mathutils
def getarr(seq,prop,n=1,typ=np.float32):
 a=np.empty(len(seq)*n,typ)
 seq.foreach_get(prop,a)
 return a if n==1 else a.reshape(-1,n)
def unit(a):return a/np.maximum(1.e-10,np.linalg.norm(a,axis=-1,keepdims=True))
def highmesh(level):
 mod=ob.modifiers.new('Wax','SUBSURF');mod.levels=level;mod.uv_smooth='NONE'
 dg=bpy.context.evaluated_depsgraph_get()
 high=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
 ob.modifiers.remove(mod)
 p=getarr(high.vertices,'co',3)*1000;normals=getarr(high.vertices,'normal',3)
 chartidx=getarr(high.attributes['tailor'].data,'value',1,np.int32)
 cid=np.zeros(len(p),np.int32)
 cid[getarr(high.loops,'vertex_index',1,np.int32)]=np.repeat(chartidx,getarr(high.polygons,'loop_total',1,np.int32))
 cloth=np.array([c[0] in 'wrap knot sash fl ap pocket cuff trouser seat vest'.split() for c in C])[cid]
 x,y,z=p.T
 # fine bias wrinkles, tension under belt and knees
 r=cloth*(.85*np.sin(z*.24+2*np.sin(x*.035)+y*.048)+.37*np.sin(z*.47+x*.12+y*.04)+.48*np.sin(x*.19+y*.16+z*.013))
 p+=normals*r[:,None]
 high.vertices.foreach_set('co',np.ravel(p*.001))
 high.update()
 n=getarr(high.vertices,'normal',3)
 ed=getarr(high.edges,'vertices',2,np.int32)
 curv=np.zeros(len(p),np.float32)
 for i in [0,1]:
  a,b=ed[:,i],ed[:,1-i]
  np.add.at(curv,a,np.sum(unit(p[a]-p[b])*n[a],1))
 curv=np.clip(curv*.55,-1,1)
 stamp('sculpt',len(p))
 tree=BVHTree.FromPolygons(p.tolist(),getarr(high.loop_triangles,'vertices',3,np.int32).tolist(),all_triangles=True)
 ao=np.zeros(len(n),np.float32)
 count=18 if level>=2 else 8
 dirs=[(sqrt((i+.5)/count)*cos(i*2.4),sqrt((i+.5)/count)*sin(i*2.4),sqrt(1-(i+.5)/count)) for i in range(count)]
 for i,(v,no) in enumerate(zip(p.tolist(),n.tolist())):
  no=Vector(no);o=Vector(v)+no*.54
  ax=no.orthogonal().normalized();ay=no.cross(ax)
  occ=0
  for a,b,c in dirs:
   d=tree.ray_cast(o,ax*a+ay*b+no*c,100)[3]
   if d!=None:occ+=(1-d/100)**1.6
  ao[i]=occ/count
 stamp('occlusion')
 return high,np.column_stack((p,n,ao,curv))
def triangles(mesh,attr=None):
 ids=getarr(mesh.loop_triangles,'loops',3,np.int32)
 idx=getarr(mesh.loops,'vertex_index',1,np.int32)
 uv=getarr(mesh.uv_layers.active.data,'uv',2)
 kinds=getarr(mesh.attributes['tailor'].data,'value',1,np.int32)[getarr(mesh.loop_triangles,'polygon_index',1,np.int32)]
 if attr is None:
  mesh.calc_tangents()
  attr=np.column_stack((getarr(mesh.corner_normals,'vector',3),getarr(mesh.loops,'tangent',3),getarr(mesh.loops,'bitangent_sign'),getarr(mesh.vertices,'co',3)[idx]*1000))
 else:attr=attr[idx]
 return uv[ids],kinds,attr[ids]
def raster(tris,which,x,y,w,h,n):
 uv,cids,data=tris
 keep=(uv[:,:,0].max(1)*n>=x)&(uv[:,:,1].max(1)*n>=y)&(uv[:,:,0].min(1)*n<=x+w)&(uv[:,:,1].min(1)*n<=y+h)&which
 ids=np.where(keep)[0]
 t=uv[ids]*n-A([x+.5,y+.5],np.float32)
 b=np.maximum(0,np.ceil(t.min(1))).astype(int)
 e=np.minimum([w-1,h-1],np.floor(t.max(1))).astype(int)
 length=np.maximum(0,e+1-b)
 count=length[:,0]*length[:,1]
 out=np.zeros((h,w,data.shape[2]+1),np.float32)
 out[:,:,-1]=-1
 for lo in range(0,len(ids),3000):
  i=np.arange(lo,min(lo+3000,len(ids)))
  j=np.repeat(i,count[i])
  if not len(j): continue
  r=np.arange(len(j))-np.repeat(np.cumsum(count[i])-count[i],count[i])
  xx=r%length[j,0]+b[j,0];yy=r//length[j,0]+b[j,1]
  (ax,ay),(bx,by),(cx,cy)=t.transpose(1,2,0)
  dx,dy=bx-ax,by-ay;ex,ey=cx-ax,cy-ay
  d=dx*ey-ex*dy
  px=xx.astype(np.float32)-ax[j];py=yy.astype(np.float32)-ay[j]
  d[d==0]=1e-11
  v=(px*ey[j]-py*ex[j])/d[j];u=(py*dx[j]-px*dy[j])/d[j]
  ok=(u>=-1.e-5)&(v>=-1.e-5)&(u+v<=1.00001)
  xx=xx[ok];yy=yy[ok];a=ids[j[ok]];v=v[ok,None];u=u[ok,None]
  out[yy,xx,:-1]=data[a,0]*(1-u-v)+data[a,1]*v+data[a,2]*u
  out[yy,xx,-1]=cids[a]
 return out
def source(name):
 im=bpy.data.images.load(os.path.abspath('paint/'+name+'.png'));im.colorspace_settings.name='Non-Color'
 v=np.empty(im.size[0]*im.size[1]*4,np.float32);im.pixels.foreach_get(v)
 return (v.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255).copy()
def writejpg(a,f):
 h,w=a.shape[:2];im=bpy.data.images.new('paint',width=w,height=h,alpha=False,float_buffer=False,is_data=True)
 rgba=np.ones((h,w,4),np.float32);rgba[:,:,:3]=a*(1/255)
 im.pixels.foreach_set(rgba.ravel());im.update()
 sc.view_settings.view_transform='Raw'
 sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95;sc.render.image_settings.color_mode='RGB'
 im.save_render(os.path.abspath(f),scene=sc);bpy.data.images.remove(im)
def paint(n,level):
 high,attr=highmesh(level)
 lo=triangles(ob.data);hi=triangles(high,attr)
 exec(open('colour.py').read(),globals())
 for head in [0,1]:
  atlas=np.zeros((n,n,9),np.uint8)
  atlas[:,:,3:6]=[128,128,255];atlas[:,:,6:]=[255,165,0]
  ishead=A([c[1] for c in C])==head
  for y in range(0,n,512):
   for x in range(0,n,512):
    L=raster(lo,ishead[lo[1]],x,y,512,512,n)
    D=raster(hi,ishead[hi[1]],x,y,512,512,n)
    tile=atlas[y:y+512,x:x+512]
    localshade(L,D,tile,x,y,n)
   stamp('baked',head,y)
  for j,tag in enumerate(['color','normal','orm']):
   dst=atlas[:,:,3*j:3*j+3]
   writejpg(dst,'tmp/%s%d.jpg'%(tag,head))
   if 'final' in args:
    # separate mip for the LOD atlas
    if head==0:far=np.zeros((1024,1024,3),np.uint8)
    width=[736,288][head]
    ix=np.linspace(0,n,width+1).astype(int)
    t=dst.reshape(1024,n//1024,n,3).mean(axis=1,dtype=np.float32)
    smip=np.add.reduceat(t,ix[:-1],axis=1)/np.diff(ix)[None,:,None]
    np.save('tmp/%s%d.npy'%(tag,head),smip.astype(np.uint8))
    if head:writejpg(np.concatenate([np.load('tmp/%s0.npy'%tag),smip],1),'tmp/'+tag+'2.jpg')
 bpy.data.meshes.remove(high)
if 'load' not in args:paint(4096 if 'final' in args else 1024,2 if 'final' in args else 1)
def material(i):
 mat=bpy.data.materials.new(['body','head','far'][i]);mat.use_nodes=True
 nd=mat.node_tree.nodes;link=mat.node_tree.links.new;bs=nd.get('Principled BSDF')
 def tex(label):
  node=nd.new('ShaderNodeTexImage');node.image=bpy.data.images.load(os.path.abspath('tmp/%s%d.jpg'%(label,i)))
  if label!='color':node.image.colorspace_settings.name='Non-Color'
  return node
 diff=tex('color');nor=tex('normal');orm=tex('orm')
 sep=nd.new('ShaderNodeSeparateColor');bn=nd.new('ShaderNodeNormalMap')
 link(orm.outputs[0],sep.inputs[0]);link(sep.outputs[1],bs.inputs['Roughness']);link(sep.outputs[2],bs.inputs['Metallic'])
 link(diff.outputs[0],bs.inputs['Base Color']);link(nor.outputs[0],bn.inputs['Color']);link(bn.outputs[0],bs.inputs['Normal'])
 nd.active=diff
 return mat
for i in range(2):ob.data.materials.append(material(i))
for p in ob.data.polygons:p.material_index=C[ob.data.attributes['tailor'].data[p.index].value][1]
