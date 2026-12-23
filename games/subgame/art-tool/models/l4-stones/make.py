"""Run with node blender.mjs make.py, using only the local source paintings in art/."""
import os,sys,math,subprocess,struct,json
sys.path.insert(0,os.getcwd())
import bpy,numpy as np
from math import pi,sin,cos,sqrt,atan2,exp
from atlas import tile,uv
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
python='python3'
def outside(*a):subprocess.run([python,'review.py',*a],check=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
outside('base')
tex=bpy.data.images.load(os.path.abspath('tmp/paint.png'))
mats=[]
for tag in ('set','lit_shine'):
 mat=bpy.data.materials.new(tag)
 mat.use_nodes=True
 n=mat.node_tree.nodes;lk=mat.node_tree.links
 n.clear()
 out=n.new('ShaderNodeOutputMaterial')
 em=n.new('ShaderNodeEmission')
 col=n.new('ShaderNodeTexImage');col.image=tex
 lk.new(col.outputs[0],em.inputs[0]);lk.new(em.outputs[0],out.inputs[0])
 mat.use_backface_culling=True
 mats.append(mat)
limits={'wall-long':560,'wall-low':360,'wall-end':480,'pillar':320,'gate':900,'fall':700,'icicles':72,'rock-a':170,'rock-b':330,'rock-c':110,'cairn':240,'peaks':1400}
limits.update({k+'-far':v for k,v in zip(('wall-long','wall-end','gate','fall','rock-a','rock-b'),(50,40,80,40,24,40))})
models={}
A=np.array
def norm(x):return np.linalg.norm(x)
def lerp(a,b,t):return a+(b-a)*t
def clamp(x,a=0.,b=1.):return min(b,max(a,x))
def corr(i,n):return (i+1)%n
def new(name):
 global current,vs,lookup,fs,rnd,light
 current=name;vs=[];lookup={};fs=[];light=0
 rnd=np.random.default_rng(sum((i+1)*ord(c) for i,c in enumerate(name))).uniform
def vi(v):
 k=tuple(round(float(x),6) for x in v)
 if k not in lookup:lookup[k]=len(vs);vs.append(k)
 return lookup[k]
def face(P,t,st,flip=False,split=0):
 if flip:P,st=P[::-1],st[::-1]
 pts=[vi(p) for p in P]
 coord=[uv(t,*s) for s in st]
 tri=((0,1,2),) if len(pts)==3 else (((0,1,3),(1,2,3)) if split else ((0,1,2),(0,2,3)))
 for f in tri:
  idx=tuple(pts[j] for j in f)
  if len(set(idx))<3:continue
  fs.append((idx,[coord[j] for j in f],light))
def patch(P,t,xa=0,xb=1,va=1,vb=0,flip=False,split=False):
 face(P,t,[(xa,va),(xb,va),(xb,vb),(xa,vb)],flip,split)
def link(a,b,paint,flip=False):
 for i in range(len(a)):
  j=corr(i,len(a))
  q=[a[i],a[j],b[j],b[i]]
  mat=paint(i,j) if callable(paint) else paint
  if isinstance(mat,str):mat=(mat,)
  patch(q,*mat,flip=flip,split=norm(a[i]-b[j])>norm(a[j]-b[i]))
def lid(r,key='cap',scale=.4,flip=False):
 # A boundary fan avoids spending a vertex under the snow cushion.
 n=len(r)
 for j in range(1,n-1):
  P=A([r[0],r[j],r[j+1]])
  if current=='rock-b' and key=='cap':
   # Align the longest crossing with the long axis of the snow trim.
   xy=P[:,:2]
   ee=xy-np.roll(xy,1,axis=0)
   u=ee[np.linalg.norm(ee,axis=1).argmax()];u=u/norm(u)
   st=xy@np.column_stack([u,[u[1],-u[0]]])
   st=(st-st.min(0))/np.maximum(.01,np.ptp(st,axis=0))
   face(P,key,.015+.97*st,flip)
  else:face(P,key,project(P,key,scale),flip)
def project(p,t,scale=.4,offset=(0,0)):
 c=(A(p)[:,:2]+offset)*[1,-1]
 w,h=tile[t][2:]
 res=c*scale*[1,w/h]
 # A planar snowfield may fold back across a matching border.
 res-=res.min(0);res/=np.maximum(1.,res.max(0))
 return res+(.5-res.max(0)*.5)
def roof(r,k,mat='cap',flip=False):
 indices=[]
 # k+1 points along each face plus two chamfered corners on each end.
 indices.append([0,k*2+3,k*2+4,k*2+5])
 for i in range(k):indices.append([i,i+1,2*k+2-i,2*k+3-i])
 indices.append([k,k+1,k+2,k+3])
 for idx in indices:
  q=r[idx];face(q,mat,project(q,mat,.44),flip)
def finish():
 inspect()
 assert len(fs)<=limits[current],(current,len(fs))
 verts=A(vs);objs=[]
 for level in [0,1]:
  tag=['hard','hard-light'][level]
  tri=[(f,co) for f,co,m in fs if m==level]
  if not tri:continue
  faces=A([f for f,co in tri]);ids,ii=np.unique(faces.ravel(),return_inverse=True)
  mesh=bpy.data.meshes.new(tag)
  mesh.from_pydata(verts[ids].tolist(),[],ii.reshape(-1,3).tolist())
  mesh.update()
  assert not mesh.validate(),current
  attr=mesh.uv_layers.new(name='UVMap')
  coords=A([co for f,co in tri]).reshape((-1,2))
  assert coords.min()>=0 and coords.max()<=1,(current,coords.min(),coords.max())
  coords[:,1]=1-coords[:,1]
  attr.data.foreach_set('uv',coords.astype('f').ravel())
  mesh.materials.append(mats[level])
  for pol in mesh.polygons:pol.use_smooth=True
  ob=bpy.data.objects.new(tag,mesh)
  bpy.context.collection.objects.link(ob);objs.append((level,ob))
 models[current]=objs
 print('%-18s %4d tri'%(current,len(fs)),verts.min(0).round(3),verts.max(0).round(3),flush=True)
def export(name,objs,jpeg):
 # Pack Blender mesh corners directly to keep names and JPEG bytes identical across files.
 d={'asset':{'version':'2.0','generator':'High Pass / Blender '+bpy.app.version_string},'scene':0,'scenes':[{'nodes':list(range(len(objs)))}],'nodes':[],'meshes':[],'materials':[],'textures':[{'source':0}],'accessors':[],'bufferViews':[]}
 buf=bytearray()
 def view(raw):
  n=len(d['bufferViews']);d['bufferViews'].append({'buffer':0,'byteOffset':len(buf),'byteLength':len(raw)})
  buf.extend(raw);buf.extend(bytes(-len(buf)%4));return n
 def acc(a,k):
  a=A(a,dtype='<H' if k=='SCALAR' else '<f')
  i=len(d['accessors']);entry={'bufferView':view(a.tobytes()),'componentType':5123 if k=='SCALAR' else 5126,'count':len(a),'type':k}
  if k=='VEC3':entry.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  d['accessors'].append(entry);return i
 for idx,(lvl,o) in enumerate(objs):
  tag=['hard','hard-light'][lvl];m=o.data
  def axes(v):return (v.x,v.z,-v.y)
  seen={};p=[];normal=[];uvs=[];indices=[]
  for l in m.loops:
   u,v=m.uv_layers.active.data[l.index].uv;k=(l.vertex_index,u,v)
   if k not in seen:
    seen[k]=len(p);pt=m.vertices[k[0]]
    p.append(axes(pt.co));normal.append(axes(pt.normal));uvs.append((u,1-v))
   indices.append(seen[k])
  d['nodes'].append({'name':tag,'mesh':idx})
  d['materials'].append({'name':m.materials[0].name,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0.,'roughnessFactor':1.}})
  d['meshes'].append({'name':tag,'primitives':[{'attributes':{'POSITION':acc(p,'VEC3'),'NORMAL':acc(normal,'VEC3'),'TEXCOORD_0':acc(uvs,'VEC2')},'indices':acc(indices,'SCALAR'),'material':idx}]})
 d['images']=[{'mimeType':'image/jpeg','bufferView':view(jpeg),'name':'High Pass'}];d['buffers']=[{'byteLength':len(buf)}]
 txt=json.dumps(d,separators=(',',':')).encode();txt+=b' '*(-len(txt)%4)
 Path('out/m4-'+name+'.glb').write_bytes(struct.pack('<4sII I4s',b'glTF',2,28+len(buf)+len(txt),len(txt),b'JSON')+txt+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def rim(cx,w,d,k,r=.16,y=0):
 side=np.linspace(-w/2+r,w/2-r,k+1)
 p=[(x,-d*.5) for x in side]+[(w*.5,-d*.5+r),(w*.5,d*.5-r)]+[(-x,d*.5) for x in side]+[(-w*.5,d*.5-r),(-w*.5,-d*.5+r)]
 return A(p)+[cx,y]
def height(xy,z):
 return np.column_stack((xy,np.broadcast_to(z,len(xy))))
def roll(a,b,va,vb,shade=None):
 n=len(a)
 def sel(i,j):
  mid=(a[i]+a[j])*.5
  key='drift' if (shade if shade!=None else (a[j,1]-a[i,1]>.25)) else 'lip'
  offset=(.033*i+.12)% .24
  return (key,offset,min(1,offset+max(.37,norm(a[i]-a[j])*.56)),va,vb)
 link(a,b,sel)
def split_edge(a,b,t,offset):
 # Insert a silhouette point on a shared edge, preserving both UV charts.
 i,j=vi(a),vi(b)
 m=vi(lerp(a,b,t)+offset)
 count=0
 for idx in range(len(fs)):
  f,st,mat=fs[idx]
  if i not in f or j not in f:continue
  count+=1
  w=f[f.index(i)-1]==j
  l,r=(j,i) if w else (i,j)
  p=f.index(l);q=(p+1)%3;g=(p+2)%3
  uv=lerp(A(st[p]),A(st[q]),1-t if w else t)
  fs[idx]=((l,m,f[g]),[st[p],uv,st[g]],mat)
  fs.append(((m,r,f[g]),[uv,st[q],st[g]],mat))
 assert count==2,(current,i,j,count)
def cushion(a,xy,z,k,depth=3):
 center=xy.mean(0);ext=np.max(np.abs(xy-center),0)
 top=np.broadcast_to(z,len(a))
 # Overturn the skirt. The underside is shared with the upper course.
 b=height(xy,lerp(a[:,2],top,.345)+rnd(-.026,.026,len(a)))
 c=height((xy-center)*(1-[.055,.054]/ext)+center,top-.064+rnd(-.018,.018,len(a)))
 d=height((xy-center)*(1-[.19,.19]/ext)+center,top)
 if depth>=4:
  b[:,2]=np.maximum(b[:,2],a[:,2]+.115)
  k0=height(lerp(a[:,:2],xy,.64),a[:,2]+.057)
  roll(a,k0,1,.79)
  roll(k0,b,.79,.51)
 else:roll(a,b,1,.51)
 roll(b,c,.51,.13)
 if current in ('wall-long','wall-low','wall-end'):
  # Hold the playable part of each pad level. Join the two terraces by a
  # narrow saddle, keeping a continuous cushion out to the rounded arris.
  if current=='wall-long':
   coords=[-2.65,-1.949,-1.65,-.75,-.45,.45,.75,1.65,1.949,2.65]
   heights=[3.545,3.545,3.351,3.351,3.545,3.545,3.351,3.351,3.545,3.545]
  elif current=='wall-low':
   coords=[-2.065,-1.396,-1.104,-.145,.145,1.104,1.396,2.065]
   heights=[1.65,1.65,1.45,1.45,1.65,1.65,1.45,1.45]
  else:
   coords=[-1.208,-.149,.141,1.205]
   heights=[4.75,4.75,4.55,4.55]
  nk=len(coords)-1
  front=height(A([[x,-.367 if current!='wall-low' else -.332] for x in coords]),heights)
  back=front[::-1]*[1,-1,1]
  newtop=np.vstack([front,d[k+1:k+3],back,d[-2:]])
  for start,end in [(0,0),(k+3,nk+3)]:
   ci=c[start:start+k+1];di=newtop[end:end+nk+1]
   i=j=0
   while i<k or j<nk:
    if (j==nk or (i<k and (i+.5)/k<=(j+.5)/nk)):
     q=[ci[i],ci[i+1],di[j]]
     face(q,'cap',[(.105,.83),(.86,.83),(.54,.449)])
     i+=1
    else:
     face([ci[i],di[j+1],di[j]],'cap',[(.491,.83),(.86,.449),(.105,.449)])
     j+=1
  for i,j in [(k,nk),(2*k+3,2*nk+3)]:
   for kk in range(3):
    patch([c[i+kk],c[(i+kk+1)%len(c)],newtop[(j+kk+1)%len(newtop)],newtop[j+kk]],'cap',.14,.82,.84,.4)
  roof(newtop,nk)
 else:
  roll(c,d,.13,0)
  roof(d,k)
 # Longer wind-scoured sections alternate with low, round overhangs.
 for i in list(range(k))+list(range(k+3,2*k+3)):
  f=.51+sin(4.7*i+2.2)*.092
  droop=.047+.043*cos(5*i+1.15)
  sign=-1 if i<=k else 1
  split_edge(a[i],a[i+1],f,A([0,sign*.029,-droop]))
  if depth==4:
   split_edge(k0[i],k0[i+1],f,A([0,sign*.029,-droop*.91]))
  if (k==6 and i in (1,12)) or (k==5 and i in (1,3,8,10,12)) or k<5:
   split_edge(b[i],b[i+1],f,A([0,sign*.015,-droop*.58]))
def block_uv(i,k):
 if i==2*k+5:return (.0,.2)
 if i==k:return (.8,1.)
 if i==k+2:return (0,.2)
 if i==2*k+3:return (.8,1)
 h=i if i<=k else i-k-3
 return (.20 if h==0 else 0, .8 if h==k-1 else 1)
def seat(q,hole,key,uvs,sign):
 # Project a timber mortise into local jamb coordinates and stitch its rim.
 from mathutils.geometry import delaunay_2d_cdt
 co=np.vstack([q,hole])
 pp=[Vector([a[1]*(-sign),a[2]]) for a in co]
 res=delaunay_2d_cdt(pp,[],[list(range(4)),list(range(4,9))[::sign]],0,1e-6)
 for tri,islands in zip(res[2],res[5]):
  if 0 not in islands or 1 in islands:continue
  ids=[res[3][i][0] for i in tri]
  st=[]
  for i in ids:
   if i<4:st.append(uvs[i]);continue
   z=(co[i,2]-q[0][2])/(q[3][2]-q[0][2])
   u=lerp(q[0][1],q[3][1],z);v=lerp(q[1][1],q[2][1],z)
   st.append(((co[i,1]-u)/(v-u),.46*(1-z)))
  face(co[ids],key,st)
def brace(sign,u):
 xx=1.689-.32*u-.725*u*u
 zz=3.795+1.99*u-.69*u*u
 c=A([xx*sign,0,zz])
 e=A([sin(u*pi/2)*sign,0,cos(u*pi/2)])
 r=A([c+e*h+[0,y,0] for h,y in [(-.13,0),(-.072,-.151),(.122,-.151),(.122,.151),(-.072,.151)]])
 if u==1:r[:,2]=5.10-.086*(.817-r[:,1])/(.817+.978)
 return r
def masonry(cx,w,d,k,levels,endxy,arch=False,gate=False):
 n=2*k+6
 z0=levels[0]
 rings=[]
 for j,lv in enumerate(levels):
  bottom=j==0;top=j==len(levels)-1
  xy=rim(cx,w-.115,d-.12,k,.145)
  if k>1:
   for i in range(1,k):
    # Wandering joints, opposite bonds on the rear.
    for h in [i,i+k+3]:
     xy[h,0]+=(-1)**j*(.193 if h<=k else -.181)+rnd(-.098,.098)
  xy+=rnd(-.024,.024,(n,2))
  z=lv if bottom or top else lv+rnd(-.051,.051,n)
  if arch and not (bottom or top):
   x=xy[:,0]
   if j==len(levels)-2:
    z=z+.255-.81*(x/1.55)**2
    for h in (1,2,7,8):
     xy[h,0]=np.sign(xy[h,0])*.48
   if j==len(levels)-3:
    for h in (1,2,7,8):
     xy[h,0]=np.sign(xy[h,0])*.285
    z=z+.19-.59*(x/1.55)**2
  if top:
   xy=endxy.copy()
   if current=='pillar':z=np.minimum(z,3.935)
   if k>1 and not arch:
    for h in range(1,k):
     xy[h,0]+=.09*sin(h*1.764)
     xy[h+k+3,0]-=.086*sin(h*1.923)
  if gate and j in (len(levels)-3,len(levels)-2):z=lv
  rings.append(height(xy,z))
 for j,(a,b) in enumerate(zip(rings,rings[1:])):
  top=(j==len(levels)-2)
  low=j==0 or (j==1 and z0<=-.95)
  # Keep the upper arris proud of the mortar bed.
  center=rim(cx,w-(.027 if j%2 else 0),d-(.044 if j%2 else 0),k,.16)
  f=.17 if k>1 else .54
  c=lerp(a,b,f)
  if k>1:
   for t in range(1,k):
    for h in [t,t+k+3]:
     c[h,0]=b[h,0]+rnd(-.052,.052)
     c[h,2]=max(c[h,2],a[h,2]+.068)
  base=rim(cx,w-.115,d-.12,k,.145)
  c[:,:2]+=center-base+rnd(-.032,.032,(n,2))
  if current=="wall-low":c[:,1]=np.clip(c[:,1],-.538,.538)
  if not gate and w>5.5:
   c[[0,k],1]-=.046
  if gate and j==4:
   slot=2 if cx<0 else 6
   for p in (b,c):p[slot:slot+2,0]=np.sign(cx)*1.689
  codes=[]
  prev=-1
  for i in range(n):
   opts=[8,9,10,11] if top else [12,13] if low else [0,1,2,3,4,7]
   if i in [k+1,2*k+4] or (gate and i==2 and cx<0) or (gate and i==6 and cx>0):
    opts=[3,7,10,13] if top else [3,7,13]
   if not top and not low and rnd()<.12:opts=[5,6,14,15]
   val=int(rnd(0,len(opts)))
   if opts[val]==prev:val=(val+1)%len(opts)
   prev=opts[val];codes.append('s'+str(prev))
  if gate and j==3 and cx>0:codes[0]='s5'
  if gate and j==2 and cx<0:codes[4]='s14'
  if arch and j==3:codes[0]='s15'
  for m in (0,k+3):
   codes[m-1]=codes[m];codes[m+k]=codes[m+k-1]
  if arch and j==len(levels)-3:
   codes[:3]=['s1','s4','s1']
   codes[k+3:k+6]=['s1','s4','s1']
   codes[-1]=codes[k]=codes[k+2]=codes[2*k+3]='s1'
   c[:k+1,1]-=.044
  if arch and j==len(levels)-4:
   codes[:3]=['s7','s11','s3']
   codes[-1]=codes[0];codes[k]=codes[k-1]
  def draw(lo,hi,va,vb):
   for i in range(n):
    x,y=block_uv(i,k);h=corr(i,n)
    if gate and i in (0,4):x,y=.145,.855
    if gate and i in (1,5):x=.855
    if gate and i in (3,7):y=.145
    q=[lo[i],lo[h],hi[h],hi[i]]
    if gate and j==4 and vb==0 and i==slot:
     seat(q,brace(int(np.sign(cx)),0),codes[i],[(x,va),(y,va),(y,vb),(x,vb)],int(np.sign(cx)))
    else:patch(q,codes[i],x,y,va,vb,split=(i+j)%2)
  if j==0:draw(a,b,1,0)
  else:
   draw(a,c,1,1-f)
   draw(c,b,1-f,0)
 return rings[-1]
def walls(key,w,k,levels,tops,d=1.1):
 new(key)
 pillar=key=='pillar'
 x0=rim(0,w-.06,d-.092,k,.16)
 xy=rim(0,w-.019 if not pillar else 1.505,d-.003 if not pillar else 1.49,k,.225)
 n=len(xy)
 xy+=rnd(-.011,.011,(n,2))
 if key=='wall-low':xy[:,1]*=.975
 if key in ('wall-long','wall-end'):
  xy[:k+1,1]-=rnd(.022,.072,k+1)
 def prof(x):
  return np.interp(x,*(np.array(tops).T))
 z=prof(xy[:,0])
 if key=='wall-long':
  z[:7]=[3.53,3.505,3.365,3.545,3.365,3.511,3.53];z[k+3:2*k+4]=z[:7][::-1]
 if key=='wall-low':
  z[:6]=[1.648,1.63,1.46,1.641,1.458,1.447];z[k+3:2*k+4]=z[:6][::-1]
 a=masonry(0,w,d,k,levels+[z-rnd(.335,.58,n)],x0,arch=key=='wall-end')
 if pillar:
  crown=height(rim(0,1.43,1.43,1,.21),4.033)
  link(a,crown,('cut',0,1,1,.54))
  b=height(rim(0,1.415,1.415,1,.2),4.18+rnd(-.086,.036,n))
  link(crown,b,('cut',0,1,.54,0));a=b
 cushion(a,xy,z,k,4 if key=='wall-low' else 3)
 finish()
def gate():
 new('gate')
 bases=[]
 for x in (-2.5,2.5):
  foot=rim(x,1.49,1.49,1,.16)
  bases.append(masonry(x,1.695,1.684,1,[-1,-.19,.61,1.64,2.82,3.963,4.46,5.10],foot,gate=True))
 # A beam with a recessed soffit between the springers. The two returns around
 # the piers are stitched into the underside. Profile keyed around the shield.
 xf=[-3.36,-3.02,-2.43,-2.20,-1.13,-.86,-.41,0,.41,.86,1.13,2.20,2.43,3.02,3.36]
 k=len(xf)-1;n=2*k+6
 def beam(w,d,x,y,z,corner=.17):
  co=rim(0,w,d,k,corner)
  co[:k+1,0]=x;co[:k+1,1]=y
  co[k+3:2*k+4,0]=x[::-1]
  return height(co,z)
 def center(x):return np.abs(x)<=1.14
 x=A(xf);sel=center(x)
 y=np.where(sel,-.978,-.816)
 y[[3,11]]=-.84
 # lower narrow bevel of the lintel
 line=beam(7.08,1.634,x,y,5.10)
 line[:k+1,2]-=np.where(sel,.086,0)
 # triangulate only the exposed underside, with exact pier holes
 from mathutils.geometry import delaunay_2d_cdt
 outlines=[line,*bases,brace(-1,1)[::-1],brace(1,1)]
 allpoints=np.vstack(outlines)
 paths=[];off=0
 for r in outlines:paths.append(list(range(off,off+len(r))));off+=len(r)
 pts=[Vector(p[:2]) for p in allpoints]
 res=delaunay_2d_cdt(pts,[],paths,0,1e-6)
 for tri,regions in zip(res[2],res[5]):
  if set(regions)!={0}:continue
  q=allpoints[[res[3][idx][0] for idx in tri]]
  face(q,'r1',project(q,'r1',.44),True)
 high=[5.43,5.37,5.52,5.55,5.60,5.69,5.775,5.793,5.775,5.69,5.60,5.55,5.47,5.39,5.44]
 zz=np.r_[high,[5.4,5.47],5.46+rnd(-.09,.089,k+1),[5.5,5.39]]
 x2=x.copy()
 x2[4:11]*=1.033
 x2[[0,-1]]=[-3.376,3.376]
 upper=beam(7.115,1.66,x2,y-.015,zz)
 # Shape and light the architrave relief; each little face drives an
 # intentional part of the drawing. One connected surface to the back.
 for i in range(n):
  j=corr(i,n)
  p=[line[i],line[j],upper[j],upper[i]]
  l=min(i,k-1-i)
  if 4<=i<10:
   face(p,'crest',[((v[0]/(2.26 if h<2 else 2.26*1.033))+.5,float(h<2)) for h,v in enumerate(p)])
  elif 0<=i<k and l in (1,3):
   patch(p,'brass' if l==1 else 'wing',.025 if i<7 else .968,.968 if i<7 else .025,1,.06)
  elif i<k:
   patch(p,'r0',.032,.203,.95,.01)
  else:
   patch(p,'r1',.14+(.09*(i%4)),.66+(.09*(i%4)),.82,.05)
 outside=beam(7.21,1.748,x2,np.where(sel,-.998,-.875),zz+.109,.229)
 outside[:k+1,1]+=rnd(-.015,.015,k+1)
 outside[:k+1,2]=np.minimum(outside[:k+1,2],5.847)
 above=beam(7.13,1.674,x2*.99,np.where(sel,-.93,-.832),5.844+rnd(-.07,.016,n),.253)
 above[5:10,2]=5.875
 top=beam(6.83,1.32,x2*.951,np.where(sel,-.713,-.66),5.89+rnd(-.025,.013,n),.26)
 roll(upper,outside,1,.52)
 roll(outside,above,.52,.137)
 roll(above,top,.137,0)
 roof(top,k)
 # bent timber braces. Open joint faces at the seating planes.
 for sign in [-1,1]:
  old=None
  for u in np.linspace(0,1,5):
   r=brace(sign,u)
   if old is not None:
    for i in range(5):
     j=corr(i,5)
     ya,yb=[(.975,.651),(.76,.125),(.08,.61),(.125,.76),(.64,.96)][i]
     face([old[i],old[j],r[j],r[i]],'wood',[(u-.25,ya),(u-.25,yb),(u,yb),(u,ya)],flip=sign<0)
   old=r
 finish()
def shaped(n,angle=0,soft=.86):
 t=np.arange(n)*2*pi/n+angle
 p=np.column_stack((np.cos(t),np.sin(t)))
 return np.sign(p)*abs(p)**soft
def fit(p,box):
 l,b,r,t=box
 return (p-p.min(0))/np.ptp(p,0)*[r-l,t-b]+[l,b]
def granite(a,b,va,vb,variation=0):
 n=len(a)
 # Project continuous strips across pairs of adjoining facets.
 seq={8:[(0,2),(2,4),(4,6),(6,8)],9:[(0,2),(2,4),(4,6),(6,7),(7,9)],10:[(0,2),(2,5),(5,7),(7,10)]}[n]
 for side,(start,stop) in enumerate(seq):
  xx=np.linspace(0,1,stop-start+1)
  if stop-start>1:xx[1:-1]+=.046*sin(variation*4+side)
  key='r1' if side in (0,1) else 'r0'
  if variation==1:
   key='r0' if side in (1,3) else 'r1'
   xx=xx[::-1]
  if variation==3:
   xx=xx[::-1]
  if side==0 or (side==3 and n==9):xx=xx[::-1]
  for h in range(start,stop):
   i,j=h,h-start
   patch([a[i],a[(i+1)%n],b[(i+1)%n],b[i]],key,xx[j],xx[j+1],va,vb,split=(i%2==0))
def rock(key):
 new('rock-'+key)
 n=dict(a=10,b=9,c=8)[key]
 base=shaped(n,-1.23 if key!='c' else -1.77,.88)
 rad=rnd(.898,1.1,(n,1))
 def cr(box,z,var=0,shift=0):
  p=fit(base*rad+rnd(-.075,.075,(n,2))+shift*np.roll(base,1,axis=0),box)
  return height(p,z+rnd(-var,var,n))
 def shrink(a,z,inset=.14,scatter=0):
  p=a[:,:2];c=p.mean(0)
  return height(p-inset*(p-c)/np.linalg.norm(p-c,axis=1)[:,None],z+rnd(-scatter,scatter,n))
 def summit(a,z):
  b=shrink(a,z-.206,-.085,.045)
  b[:,2]=lerp(a[:,2],z,.401)
  c=shrink(b,z-.06,.087,.018)
  d=shrink(c,z,.154)
  roll(a,b,1,.57)
  roll(b,c,.57,.16)
  roll(c,d,.16,0)
  lid(d,'cap',.44)
  for i in {'a':[9],'b':[0,2,5,7],'c':[0,3,5,7]}[key]:
   j=(i+1)%n
   v=(a[i,:2]+a[j,:2])*.5
   split_edge(a[i],a[j],.46,A([*(v/norm(v)*.047),-.064]))
 def shelf(a,z,q):
  b=shrink(a,z-.09,-.047,.043)
  b[:,2]=lerp(a[:,2],z,.58)
  c=shrink(b,z,.15)
  roll(a,b,1,.46)
  roll(b,c,.46,.045)
  link(c,q,('cap',.06,.94,.1,.84))
  for i in ([3,8] if z>4 else [0,7]):
   j=(i+1)%n;v=(a[i,:2]+a[j,:2])*.5
   split_edge(a[i],a[j],.46,A([*(v/norm(v)*.025),-.081]))
 if key=='c':
  a=cr((-1.04,-.76,.84,.90),-1)
  b=cr((-.96,-.89,.925,.88),-.024,.071)
  c=cr((-.92,-.917,.908,.91),.476,.141,-.153)
  d=cr((-.8,-.767,.807,.782),.704,.155,-.14)
  granite(a,b,1,.82);granite(b,c,.82,.31);granite(c,d,.31,0)
  summit(d,1.1)
 elif key=='a':
  a=cr((-1.342,-1.50,1.79,1.572),-1)
  b=cr((-1.295,-1.39,1.696,1.51),-.096,.064)
  c=shrink(b,.213,.18,.011)
  d=cr((-1.165,-1.073,1.165,1.331),1.161,.21,.184)
  e=cr((-1.09,-1.096,.825,1.156),1.849,.142,.05)
  f=cr((-.994,-1.02,.753,1.052),2.183,.176,.031)
  granite(a,b,.94,.3)
  roll(b,c,.98,.085)
  granite(c,d,1,.56);granite(d,e,.56,.226);granite(e,f,.226,0)
  summit(f,2.6)
 else:
  # Separate climbing shelves flow round one continuous faceted core.
  a=cr((-2.477,-3.011,2.514,2.348),-1)
  b=cr((-2.45,-3.062,2.499,2.32),-.064,.06)
  c=shrink(b,.25,.225)
  d=cr((-2.395,-2.224,2.118,2.015),1.152,.203,.21)
  e=cr((-2.765,-2.08,2.612,2.578),2.136,.243,.045)
  f=cr((-1.826,-1.624,2.277,2.134),2.575,0,.017)
  granite(a,b,1,.32)
  roll(b,c,.98,.025)
  granite(c,d,1,.483)
  granite(d,e,.483,0)
  shelf(e,2.576,f)
  g=cr((-1.983,-1.781,2.12,1.92),3.567,.256,-.138)
  h=cr((-2.223,-2.511,1.96,2.012),4.46,.201,-.08)
  i=shrink(h,4.881,.392)
  granite(f,g,1,.55,1);granite(g,h,.55,0,1)
  shelf(h,4.885,i)
  j=cr((-2.28,-2.705,1.832,1.911),5.383,.045,.112)
  k=cr((-2.202,-2.611,1.726,1.85),5.752,.182,.059)
  granite(i,j,1,.37,3);granite(j,k,.37,0,3)
  summit(k,6.20)
 finish()

def cairn():
 new('cairn')
 # Five balanced slabs. A single waist on each actual contact, no coincident bottoms.
 spans=[(-.535,-.597,.536,.462),(-.40,-.4,.511,.521),(-.443,-.441,.328,.341),(-.30,-.247,.289,.318),(-.141,-.222,.246,.164)]
 n=6;base=shaped(n,.123,.855)
 a=height(base*[.328,.337],-.1)
 for i,box in enumerate(spans):
  z=-.1+.24*i
  xy=fit(base+rnd(-.13,.13,(n,2)),box)
  tilt=(xy[:,0]*(.037 if i in (0,2,3) else -.06)+xy[:,1]*.026)
  b=height(xy,z+.083+tilt+rnd(-.019,.019,n))
  c=height(lerp(xy,xy.mean(0),.127)+rnd(-.019,.019,(n,2)),z+.178+tilt)
  d=height(base*(.25-i*.048)+([.036,0] if i==4 else xy.mean(0)*.48),z+.24)
  for h in range(n):
   k=corr(h,n)
   l,r=(.09,.756) if i%2 else (.94,.2)
   key='r1' if i in (1,4) or h in [0,5] else 'r0'
   l=.12+.1*(i%3)+.2*(h%2);r=l+.19
   if h%2==1:l,r=r,l
   for p,q,va,vb in [(a,b,.993,.71),(b,c,.71,.291),(c,d,.291,.012 if i!=4 else .16)]:
    patch([p[h],p[k],q[k],q[h]],key,l,r,va,vb)
  a=d
 # The fly is sewn into the pole boundary. Shared vertices close the cloth root.
 e=height(shaped(n,-pi/6,1)*.056+[.066,-.009],2.498)
 m=height(shaped(n,-pi/6,1)*.056+[.048,-.003],1.86)
 for i in range(6):
  k=corr(i,n)
  y0,y1=(i%3/3,(i%3+1)/3)
  if i==0:face([a[i],a[k],m[k],m[i]],'staff',[(0,y0),(0,y1),(.54,y1),(.54,y0)])
  elif i in (1,5):
   ix=[a[i],a[k],e[k],e[i]]
   st=[(0,y0),(0,y1),(1,y1),(1,y0)]
   if i==1:
    for h in range(3):face([m[i],ix[h],ix[h+1]],'staff',[(.54,y0),st[h],st[h+1]])
   else:
    for h in [2,3,0]:face([m[k],ix[h],ix[(h+1)%4]],'staff',[(.54,y1),st[h],st[(h+1)%4]])
  else:face([a[i],a[k],e[k],e[i]],'staff',[(0,y0),(0,y1),(1,y1),(1,y0)])
 lid(e,'cut',4)
 # Padded, wind-curved cloth with a rolled hem and its own back.
 old=None
 for u,x,y,dz in [(0,.11,-.009,0),(.28,.286,.104,.012),(.545,.47,.036,-.052),(.795,.643,-.107,-.023),(1,.79,-.16,-.076)]:
  z=2.49+dz
  r=A([[x,y-.028,1.86+.17*u+dz],[x,y+.028,1.86+.17*u+dz],[x,y+.028,z],[x,y-.028,z]])
  if u==0:r=A([m[0],m[1],e[1],e[0]])
  if old is not None:
   for i in range(4):
    j=corr(i,4)
    ya,yb=[(1,.93),(1,0),(0,.068),(0,1)][i]
    face([old[i],old[j],r[j],r[i]],'flag',[(last,ya),(last,yb),(u,yb),(u,ya)])

  last=u;old=r
 patch(r,'flag',.93,1,1,0)
 finish()
def icicles():
 global light
 new('icicles');light=1
 # Six unequal drops. The cap and the two widest shoulders control the silhouette.
 for j,(x,y,r,h) in enumerate([(-1.707,0,.21,.76),(-1.106,.011,.228,1.574),(-.525,-.023,.194,2),(.194,.054,.186,.949),(.91,-.012,.217,1.834),(1.747,.018,.222,1.181)]):
  a=height(shaped(5,-pi*.69,1)*r+[x,y],.05)
  c=A([x+rnd(-.059,.059),y+rnd(-.053,.053),-h])
  key='ice'+str((1,0,2,1,0,1)[j])
  # The camera-facing facets carry the broadest blue streaks.
  for k in range(5):
   u0,u1=[(.2,.61),(.61,.99),(0,.32),(.32,.72),(.72,1)][k]
   face([a[k],c,a[(k+1)%5]],key,[(u0,.024),((u0+u1)*.5,.61+.097*(j%3)),(u1,.024)])
  lid(a,key,1.53)
  for k in (2,4):
   t=.19+.084*((k+j)%3)
   split_edge(a[k],c,t,A([*(a[k,:2]-[x,y])*.135,0]))
 finish()

def fall():
 global light
 new('fall')
 light=1
 # A fluted perimeter with broad convex channels on both faces.
 widths=A([-.02,.135,.313,.394,.581,.711,.873,1])
 xx=-2.69+5.39*widths
 ys=[-.42,-.58,-.409,-.513,-.385,-.585,-.39,-.425]
 anchors=A(list(zip(xx,ys))+[(x+.04,y) for x,y in zip(xx[::-1],[.433,.611,.544,.508,.632,.423,.56,.481])])
 n=len(anchors)*3
 order=[1,2,1,0,2,1,0,1,0,2,1,2,0,0,1,2]
 def waterRing(stage):
  arr=[]
  for h,p in enumerate(anchors):
   q=anchors[corr(h,16)]
   delta=q-p
   back=h>7
   normal=A([0,-1]) if h<7 else A([0,1]) if h<15 and back else A([1,0]) if h==7 else A([-1,0])
   lift=[.243,.438,.315,.28,.439,.397,.298,.246,.309,.482,.315,.398,.254,.327,.52,.228][h]
   t=[0,.279+sin(4*h+stage)*.063,.706+cos(3*h+stage)*.054]
   for i,s in enumerate(t):
    pt=p+delta*s
    if i:pt+=normal*lift*[.97,.92,1.045,.96][stage]
    if stage in (1,2):
     pt[0]+=.057*sin(h+stage*2.2);pt[1]+=.042*cos(h*4.35+stage)
    if stage==0:z=-.6
    if stage==1:z=2.72+.42*sin(h*4.34)+.099*i
    if stage==2:z=6.69+.49*cos(h*4.8)-.14*i
    if stage==3:z=8.861+.113*cos(h*3.45)+.061*sin(h*7.1+i*2.7)
    arr.append([pt[0],pt[1],z])
  return A(arr)
 rings=[waterRing(i) for i in range(4)]
 for h in range(16):
  key='ice'+str(order[h])
  for k in range(3):
   i=h*3+k;j=corr(i,n)
   for l in range(3):
    a,b=rings[l:l+2]
    p=A([a[i],a[j],b[j],b[i]])
    divs=[0,.364,.628,1] if h in (11,14) else [0,.335,.665,1];xx0,xx1=divs[k:k+2]
    if h in (3,6,10,12):xx0,xx1=1-xx0,1-xx1
    def glaze(z):
     f=(9.04-z)/9.64
     amount=[.25,-.025,-.22,.145,-.03,-.015,.074,0,.25,-.04,.1,0,.18,0,-.002,0][h]
     return f+amount*(f*(1-f))
    co=A(list(zip([xx0,xx1,xx1,xx0],glaze(p[:,2]))))
    if k==1 and l==1 and h in [0,1,3,4,6,9,12,14]:
     # The pendant flute grows directly out of the curtain, by insetting
     # the middle panel then turning its lower end under.
     y=-1 if h<7 else 1
     r=p.copy()
     r[:2]=lerp(p[:2],p[[3,2]],.15+.26*(h%3)/2)
     r[2:]=lerp(p[2:],p[[1,0]],.138)
     r[:2,0]=lerp(r[:2,0],r[:2,0].mean(),.71)
     r[2:,0]=lerp(r[2:,0],r[2:,0].mean(),.12)
     r[:,1]+=y*A([.157,.157,.112,.112])
     r[:,1]=np.clip(r[:,1],-1.078,1.15)
     # Wrap the vertical paint onto the extruded surface without a cut
     # across its head. Broaden the glint on the pendant.
     d0,d1=(.158,.842) if xx1>xx0 else (.842,.158)
     rc=A(list(zip([d0,d1,d1,d0],glaze(r[:,2]))))
     for m in range(4):
      g=corr(m,4)
      face([p[m],p[g],r[g],r[m]],key,[co[m],co[g],rc[g],rc[m]])
     face(r,key,rc)
    else:face(p,key,co)
 light=0
 a=rings[-1]
 # Cover the flute heads. The shallow valleys still show under the hanging edge.
 def smooth(r,s):
  return lerp(r,(np.roll(r,1,axis=0)+np.roll(r,-1,axis=0))*.5,s)
 b=height(smooth(a[:,:2],.48)*[1.008,1.073],lerp(a[:,2],9.36,.33))
 c=height(smooth(b[:,:2],.66)*[.984,.921],9.259+.046*np.sin(np.arange(n)*1.2))
 d=height(smooth(c[:,:2],.79)*[.943,.755],9.37+rnd(-.026,.011,n))
 roll(a,b,1,.56);roll(b,c,.56,.153);roll(c,d,.153,0)
 # Pair each crest point to its opposite, keeping all triangles local.
 # The side midpoints are 22 and 46.
 for h in range(24):
  ix=[(46+h)%n,(47+h)%n,(45-h)%n,(46-h)%n]
  ids=list(dict.fromkeys(ix))
  face(d[ids],'cap',project(d[ids],'cap',.45))
 finish()

def peaks():
 new('peaks')
 # Surveyed summit bearings, altitudes and radii. The southwest and
 # southeast shoulders end at the original pass mouth.
 peaks=[(-54.31,65.35,344),(-44,108,332),(-22,146,345),(.85,76.52,342),(14,116,330),(23.66,105.89,362),(34,150,350),(56,130,335),(77,165,350),(98,124,335),(118,156,345),(138,112,330),(158,150,340),(186.41,100.68,364),(202,140,352),(222,118,330),(234,66.57,342)]
 left=-66.41
 ranges=[(0,384,740),(740,1213,1626),(1626,1914,2172)]
 previous=None
 for j,(theta,alt,dist) in enumerate(peaks):
  right=(theta+peaks[j+1][0])*.5 if j<len(peaks)-1 else 246.815
  l,r=left,right
  left=right
  vl=(min(alt,peaks[j-1][1])*(.51+.11*sin(j*2.8))) if j else -8.
  vr=(min(alt,peaks[j+1][1])*(.51+.11*sin((j+1)*2.8))) if j<len(peaks)-1 else -8.
  pick=[2,0,1,0,2,1,0,2,1,2,0,1,0,2,1,0,2][j]
  u0,um,u1=A(ranges[pick])/2172
  for h in range(-5,6):
   if h==-5 and j>0:continue
   m=abs(h)/5
   a=theta+(r-theta if h>0 else l-theta)*m
   side=vr if h>0 else vl
   y=lerp(alt,side,m**(.86+.29*sin(2.8*j+h*.37)))
   if h and abs(h)<5:y+=sin(5.19*j+4*h)*alt*.043
   if j in (0,len(peaks)-1):y=max(-7,y)
   s=dist+(22+10*cos(h*2+j))*m
   if abs(h)==5:s=372.
   cols=[]
   for row,f in enumerate([0,.292,.623,1.]):
    radius=lerp(s,432+18*sin(a*.36),f**1.5)-sin(f*pi)*(22+13*cos(h+j))
    if a<0 or a>180:radius=min(radius,345/max(.001,abs(sin(math.radians(a))))+max(0,1-f)*6)
    radius=min(radius,431/max(.01,cos(math.radians(a))))
    phi=math.radians(a+sin(f*pi)*.59*sin(a*.32))
    cols.append([radius*cos(phi),radius*sin(phi),lerp(y,-10,f)])
   cols=A(cols)
   u=lerp(um,u0 if h>=0 else u1,m)
   if previous is not None:
    for k in range(3):
     # Moving counter-clockwise around the rim, walk DOWN the slope first.
     patch([previous[k+1],cols[k+1],cols[k],previous[k]],'peaks',uold if h!=-4 else u1,u,[.292,.623,1][k],[0,.292,.623][k],flip=True)
   previous=cols;uold=u
 finish()

from atlas import transfers
def transfer(q,key,axis=0):
 name,angle,(l,t,r,b)=transfers[key]
 p=A(q)
 return [(clamp((x[axis]-l)/(r-l),.005,.995),clamp((-x[2]-t)/(b-t),.005,.995)) for x in p]
def far_wall(key,label,coords,front,back):
 new(key+'-far')
 n=len(coords)
 pairs=[]
 for x,z in coords:
  y=front
  if key=='gate' and abs(x)<1.1 and z>5:y=-.991
  if key.startswith('wall') and z>2.95:y=-.625
  pairs.append([[x,y,z],[x,back,z]])
 pts=A(pairs)
 # Leave both pier feet closed on the distant shell.
 ts=tessellate_polygon([[Vector((x,z,0)) for x,z in coords]])
 for tri in ts:
  for side in (0,1):
   p=pts[list(tri),side]
   idx=label
   if side==1 and key=='gate' and p[:,2].min()>4.95:idx='Lbevel'
   face(p,idx,transfer(p,idx),flip=side==1)
 for i in range(n):
  j=corr(i,n)
  x0,z0=coords[i];x1,z1=coords[j]
  q=pts[[i,i,j,j],[0,1,1,0]]
  if abs(x0-x1)>abs(z0-z1):
   if x1<x0:patch(q,'Lsnow')
   else:patch(q,'Lpost',.12,.92,.73,.39)
  else:
   side={'wall-long':'Ledge','wall-end':'Lside','gate':'Lpost'}[key]
   face(q,side,transfer(q,side,1))
 finish()

def far_rocks(key):
 global light
 new(key+'-far')
 label='La' if key.endswith('a') else 'Lb' if key.endswith('b') else 'Lfall'
 if key=='rock-a':
  base=A([[-1.34,-.56],[-.178,-1.50],[1.02,-1.05],[1.79,.21],[.86,1.45],[-.36,1.572],[-1.17,.51]])
  top=A([[-1.02,-.49],[-.354,-1.04],[.45,-.76],[.804,.10],[.39,.971],[-.435,1.13],[-1.03,.508]])
  rings=[height(base,-1),height(top,[2.41,2.6,2.55,2.41,2.56,2.58,2.43])]
 elif key=='rock-b':
  base=A([[-2.452,-.593],[-.798,-3.08],[1.466,-2.256],[2.494,.224],[.91,2.348],[-1.621,1.87]])
  waist=A([[-2.792,-.45],[-1.103,-2.045],[1.734,-1.911],[2.727,.103],[1.46,2.499],[-1.514,2.609]])
  notch=A([[-1.831,-.32],[.143,-1.719],[2.24,.364],[-.05,2.05]])
  top=A([[-2.225,-.462],[-.857,-2.61],[1.214,-1.771],[1.823,.137],[.796,1.787],[-1.333,1.61]])
  rings=[height(base,-1),height(waist,2.501),height(notch,2.818),height(top,[6.033,6.14,6.2,6.093,6.131,6.081])]
 else:
  # Six vertices per loop keep the mixed-material distance shell continuous.
  base=A([[-2.953,-.491],[-1.43,-1.068],[2.45,-.88],[2.996,.288],[1.584,1.15],[-2.81,.764]])
  rings=[height(base,-.6),height(base*.991,[8.84,8.72,8.855,8.824,8.76,8.81]),height(base*[.966,.887],[9.24,9.38,9.31,9.24,9.37,9.29])]
 light=int(key=='fall')
 lid(rings[0],label,.141,True)
 for h,(a,b) in enumerate(zip(rings,rings[1:])):
  if len(a)!=len(b):
   i=j=0
   while i<len(a) or j<len(b):
    if (i+.5)/len(a)<(j+.5)/len(b):
     q=A([a[i%len(a)],a[(i+1)%len(a)],b[j%len(b)]])
     i+=1
    else:
     q=A([a[i%len(a)],b[(j+1)%len(b)],b[j%len(b)]])
     j+=1
    face(q,label,transfer(q,label))
   continue
  if key=='fall' and h==1:light=0
  for i in range(len(a)):
   j=corr(i,len(a));q=A([a[i],a[j],b[j],b[i]])
   if key=='fall' and h==1:
    patch(q,'Lfall',.12,.85,.072,0)
   else:
    coords=transfer(q,label)
    if abs(coords[0][0]-coords[1][0])<.156:coords=[(x,c[1]) for x,c in zip([.291,.717,.717,.291],coords)]
    face(q,label,coords)
 lid(rings[-1],'Lsnow',.155)
 finish()

def distance_models():
 far_wall('wall-long','Lwall',[(-3.03,-1),(3.03,-1),(3.046,2.996),(2.947,3.49),(2.16,3.54),(1.177,3.35),(0,3.546),(-1.21,3.35),(-2.09,3.53),(-2.958,3.49),(-3.046,3.153)],-.525,.537)
 far_wall('wall-end','Lend',[(-1.61,-1),(1.61,-1),(1.654,4.14),(1.567,4.512),(.54,4.542),(-.46,4.748),(-1.491,4.698),(-1.645,4.49)],-.521,.54)
 far_wall('gate','Lgate',[(-3.326,-1),(-1.68,-1),(-1.68,3.851),(-1.31,4.637),(-.72,5.051),(.72,5.051),(1.31,4.637),(1.68,3.851),(1.68,-1),(3.326,-1),(3.326,5.1),(3.58,5.167),(3.6,5.612),(3.415,5.859),(0,5.9),(-3.415,5.859),(-3.6,5.612),(-3.58,5.167),(-3.326,5.1)],-.832,.846)
 for name in ('rock-a','rock-b','fall'):far_rocks(name)
from mathutils.bvhtree import BVHTree
def inspect():
 tree=BVHTree.FromPolygons(vs,[i[0] for i in fs],all_triangles=True,epsilon=0)
 bad=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(fs[i][0])&set(fs[j][0])]
 if bad:
  print('intersections',current,len(bad))
  for i,j in bad[:5]:
   print(i,j, [A([vs[k] for k in fs[id][0]]).round(2).tolist() for id in (i,j)])
  raise ValueError('Intersection in '+current)
 tree=BVHTree.FromPolygons(vs,[i[0] for i in fs],all_triangles=True,epsilon=.01)
 close=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(fs[i][0])&set(fs[j][0])]
 if close:print('proximity',current,len(close),close[:4])
def build():
 walls('wall-long',6.08,6,[-1,-.185,.556,1.24,1.88,2.53],[(-3.04,3.53),(-2.13,3.53),(-1.29,3.36),(0,3.55),(1.19,3.34),(2.14,3.53),(3.04,3.52)])
 walls('wall-low',5.055,5,[-1,-.22,.48],[(-2.55,1.65),(-1.8,1.64),(-.73,1.45),(.78,1.64),(1.85,1.45),(2.55,1.45)])
 walls('wall-end',3.27,3,[-1,-.1,.62,1.35,2.02,2.73,3.55],[(-1.65,4.73),(-.5,4.75),(.62,4.55),(1.65,4.54)])
 walls('pillar',1.205,1,[-1,-.25,.48,1.2,1.91,2.63,3.32],[(0,4.457)],1.20)
 gate()
 for name in "abc":rock(name)
 cairn()
 icicles()
 fall()
 peaks()
Path('tmp/limits.json').write_text(json.dumps(limits))
build()
outside('save')
jpg=Path('tmp/atlas.jpg').read_bytes()
for name,objs in models.items():export(name,objs,jpg)
distance_models()
outside('bake')
jpg=Path('tmp/atlas.jpg').read_bytes()
for name,objs in models.items():export(name,objs,jpg)
if 'proof' in args:exec(open('proof.py').read())


subprocess.run([python,'sheet.py'],check=True)
subprocess.run([python,'validate.py'],check=True)
