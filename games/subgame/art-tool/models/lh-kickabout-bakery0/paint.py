"""Bake the turnaround and brushwork into the custom unwrapped loops.
All sampler coordinates are in the turnaround's pixels, colors in sRGB."""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import pi,sqrt,cos,sin
import sculpt as sc
from pathlib import Path

def load_src():
 global src
 im=bpy.data.images.load(str(Path('concept.png').absolute()))
 im.colorspace_settings.name='Non-Color'
 w,h=im.size
 a=np.empty(w*h*4,np.float32)
 im.pixels.foreach_get(a)
 bpy.data.images.remove(im)
 src=a.reshape((h,w,4))[::-1,:,:3].copy()*255
 # extend the paint into the grey margins
 good=(src[:,:,0]-src[:,:,2]>9)|(src[:,:,0]>241)|(src[:,:,1]<170)|(src[:,:,2]-src[:,:,1]>15)
 pad(src,good,40)

def pad(a,mask,n):
 for j in range(n):
  old=mask.copy()
  for axis,d in ((0,-1),(1,1),(0,1),(1,-1)):
   take=~mask & np.roll(old,d,axis=axis)
   if axis==0:take[0 if d>0 else -1,:]=False
   else:take[:,0 if d>0 else -1]=False
   y,x=np.where(take)
   a[y,x]=a[y-(d if axis==0 else 0),x-(d if axis==1 else 0)]
   mask[take]=True
  if (mask==old).all():break
def clamp(x,l=0,h=1):return np.clip(x,l,h)
def g(x,s):return np.exp(-np.square(x/s))
def sm(x,lo,hi):
 u=clamp((x-lo)/(hi-lo))
 return u*u*(3-2*u)
def lerp(a,b,t):return a+(b-a)*t
def col(a):return np.array(a,dtype=np.float32)
def mix(a,b,t):return a+(b-a)*t[:,None]
def scale(a,t):return a*t[:,None]
def add(a,b,t):return a+scale(col(b),t)
def art(x,y):
 x,y=np.broadcast_arrays(clamp(x-.5,0,1534.99),clamp(y-.5,0,1022.99))
 ix=x.astype(np.int32); iy=y.astype(np.int32)
 f=x-ix; h=y-iy
 return mix(mix(src[iy,ix],src[iy,ix+1],f),mix(src[iy+1,ix],src[iy+1,ix+1],f),h)
def grain(x,y):
 return np.sin(x*7.21+np.sin(y*2.44)+np.sin(x*2.64))*np.cos(y*7.12-x*4.91)+.6*np.cos(y*1.52+x*1.93)
def belt(k,h):
 return sm(k,-h,h)
def waist(x,d,t,light,fiber):
 ax=abs(x)
 back=art(1249-clamp(x,-101,101),clamp(t,606,700))
 base=col([100,47,28])+scale(col([15,8,5]),light-.48+.22*fiber)
 base=add(base,[-22,-12,-9],g(t-598,24))
 c=mix(base,back,sm(d,5,59)*sm(ax,105,67))
 return c

def shade(part,u,v,x,d,t,nx,ny,nz,ao):
 side=-1 if '-' in part else 1
 ax=np.abs(x)
 light=clamp(.36+.64*nz-.14*nx-.23*ny)
 fiber=grain(x+.7*d,t*.8-.13*d)
 # Top of the head to the jaw
 if part=='hat':
  a=(u-.5)*2*pi
  p=v*204
  # Follow the inclined brim. Use the painting above overhang, a
  # wrapped ivory linen strip with piping below it.
  X=x/1.09
  tt=t-5
  front=art(288+X,clamp(tt,20,142+.235*X+.0017*X*X))
  back=art(1248-X,clamp(tt,19,144+.215*X+.0017*X*X))
  sidepaint=art(781+d,clamp(tt-.22*X,19,147+.002*d*d))
  color=mix(mix(front,back,sm(d,-45,45)),sidepaint,sm(abs(np.sin(a)),.63,.97))
  color=mix(color,col([255,245,227]),sm(83-p,0,57)*.85)
  color=mix(color,col([254,239,221]),sm(color[:,2]-color[:,0],-20,-5)*sm(p,112,40))
  folds=(np.cos(8*a+1.6+p*.014)+.42*np.cos(3*a+.9))
  color=add(color,[9,14,14],.52*folds*sm(p,18,115))
  color=add(color,[13,22,25],nz-.24)
  band=col([254,226,198])+scale(col([9,17,18]),np.cos(a*2-.5)*.5-.3*np.sin(a))
  band=add(band,[-80,-95,-87],g(p-151-1.2*folds,11)*.93)
  band=add(band,[7,15,19],.7*np.cos(7*a+.2)+.3*np.sin(13*a-.12*p)+.65*folds)
  band=add(band,[-41,-58,-56],g(p-176,1.3)+g(p-204,2.1))
  band=add(band,[20,26,30],g(p-180,2)+g(p-197,2.8))
  band=add(band,[-19,-22,-20],g(p-194,1.1)*(.55+.45*np.cos(a*121)))
  color=mix(color,band,sm(p,134,154))
  color=mix(color,col([255,244,223]),sm(color[:,2]-color[:,0],-16,-4)*sm(p,130,72)*sm(nz,.2,.42))
  # Folded lobes and their warm bounced shadow over the crown
  lobes=np.cos(8*a+.48+.010*p+.32*np.sin(3*a+.2)+.15*np.sin(p*.034))
  valleys=g(lobes+1,.47)
  color=add(color,[-21,-32,-34],(valleys+.18*(1-lobes))*sm(p,16,65)*sm(p,156,106))
  color=add(color,[5,10,14],(lobes+.06)*sm(p,0,39)*sm(p,131,72))
  color=add(color,[-16,-23,-26],sm(p,160,138)*sm(p,115,151))
  color=add(color,[-14,-24,-27],g(p-11,20))
  color=add(color,[4,4,3],fiber)
 elif part.startswith('ear'):
  q=(u-.5)*2; r=(v-.5)*2
  rr=np.sqrt(q*q+r*r)
  # Outer cheek -> concha
  amount=np.maximum(.6,rr)
  ex=191-q*14/amount
  ey=298+r*24/amount
  ear=art(ex,ey)
  base=col([231,120,73])+scale(col([25,27,16]),nz-ny*.42)
  base=add(base,[-62,-38,-25],sm(rr,.63,1))
  base=add(base,[12,4,3],g(rr-.59,.12))
  color=mix(ear,base,sm(rr,.44,.65))
  hair=art(clamp(780+d*.8,738,820),clamp(t-35,223,252))
  amt=sm(rr,.64,.95)*sm(t,290+39*sm(d,-37,4),280+39*sm(d,-37,4))
  color=mix(color,hair*.75,amt)
  color=mix(color,col([197,99,58]),sm(rr,.77,.93)*sm(t,312,322))
 elif part in ('head','nose'):
  X=x/1.09
  sx=abs(X)
  # front and three-quarter planes
  xx=287.5+X
  limit=74-9*sm(t,277,302)-32*sm(t,314,368)
  px=lerp(xx,clamp(xx,287-limit,287+limit),sm(t,257,287))
  if part=='nose':
   # keep the top of the bridge clear of the eyes
   px=lerp(287.5+X*.4,px,sm(t,271,282))
  front=art(px,clamp(t,161,374))
  # Sample nape and temple independently, trim hair to a shaped sideburn
  hx=clamp(-X,-83,83)
  ht=clamp(t+8,232-.19*hx,333-.006*hx*hx)
  hairback=art(1249+hx,ht)
  hd=clamp(788+d*.80,734,850)
  ht=clamp(234+.76*(t-225),221+.12*(hd-751),np.interp(hd,[730,754,772,794,823,850],[249,258,253,268,319,302]))
  hairside=art(hd,ht)
  hairside=mix(hairside,hairback,sm(hairside[:,0],152,197))
  hair=mix(hairside,hairback,sm(d,12,72))
  # wave breaks over the hat edge
  front=mix(front,hair,sm(front[:,1],95,154)*sm(t,209,199))
  skin=col([239,137,82])+scale(col([31,27,19]),nz-ny*.35-.1)
  skin=add(skin,[-37,-30,-20],sm(d,-42,52))
  skin=add(skin,[-18,-16,-21],sm(t,334,363))
  skin=add(skin,[11,-13,-5],g(t-307,21))
  low=285+44*sm(d,-21,25)+21*sm(d,7,77)+4*np.sin(d*.15)-4*np.cos(X*.15)
  sidep=mix(skin,hair,sm(t,low+1.5,low-1.5))
  sidep=add(sidep,[-38,-21,-16],g(t-low-1,6))
  mask=sm(d,-84,-63)*sm(sx,57,69)
  mask=lerp(mask,sm(d,-69,-30),sm(t,284,316))
  mask=np.maximum(mask,sm(d,-5,11))
  color=mix(front,sidep,mask)
  color=add(color,[-20,-14,-11],g(d+24,17)*g(t-303,25)*sm(sx,56,71))
  color=mix(color,col([175,78,44]),sm(t,355,380)*sm(d,-90,-51))
  color=add(color,[-20,-14,-12],g(v,.081) if part=='head' else g(t-301,4)*.17)
  color=add(color,[8,7,6],light-.58)
 elif part=='neck':
  color=col([178,83,46])+scale(col([24,19,15]),light)
 elif part=='body':
  k=v*260
  # Bib, waist and bow use broad tangent planes. Keep attachments aligned
  # across the moving shoulders and around the sides of the coat.
  collar=np.interp(k,[0,13,29,37,52,73],[370,379,392,404,418,432])
  tt=lerp(collar,t,sm(k,35,102))
  sideangle=np.abs(u-.5)*20
  tx=lerp(x,(u-.5)*20*27.5,sm(k,133,195))
  tx=lerp(tx,x,sm(sideangle,3,4.15))
  tx=clamp(tx,-113,113)
  front=art(288+tx,tt)
  # shadow red neckerchief around collar
  red=art(1248+clamp(x,-48,48),np.interp(k,[0,14,23,35,45],[366,370,380,390,397]))
  back=art(1249-clamp(x,-105,105),lerp(np.interp(k,[0,13,29,37,52,73],[365,372,381,389,395,412]),t,sm(k,40,113)))
  top=mix(red,front,sm(-d,12,51))
  top=mix(top,back,sm(d,18,63))
  color=mix(front,back,sm(d,-28,25))
  purple=col([140,56,158])+scale(col([17,11,20]),np.sin(t*.06+x*.034)+.20*fiber)
  purple=add(purple,[38,24,39],light-.42)
  # avoid picking up the sleeves in the shoulder
  color=mix(color,purple,sm(ax,81,107)*sm(t,564,524)*sm(t,381,407))
  color=mix(top,color,sm(k,35,57))
  color=mix(color,red,sm(sideangle,2.6,4.8)*sm(sideangle,8.4,6.7)*sm(k,49,32))
  # sash and side seam
  sash=art(1351+clamp(d*.23,-10,7),clamp(t,567,605))
  sideband=mix(purple,sash,sm(t,561,566)*sm(t,600,591))
  cloth=art(1348+clamp(d*.15,-10,4),clamp(t,607,664))
  sideband=mix(sideband,cloth,sm(t,591,600))
  color=mix(color,sideband,sm(sideangle,3.965,4.035)*sm(sideangle,6.6,5.6)*sm(k,168,190))
  # Soft pooling of fabric over the ties
  crease=t-552+.09*(ax-24)-.002*(ax-59)**2
  hemshadow=sm(d,-3,37)*sm(ax,5,43)
  color=add(color,[-25,-15,-22],(g(crease,5)+.5*g(crease+29,9))*hemshadow)
  color=add(color,[17,7,14],g(crease+11,8)*hemshadow)
  # richer violet
  violet=sm(color[:,2]-color[:,1],23,60)
  color=add(color,[-11,4,24],violet)
  color=add(color,[15,13,18],(light-.44)*sm(k,36,74))
  color=mix(color,waist(x,d,t,light,fiber),sm(k,227,246)*sm(sideangle,3.98,4.05))
  color=add(color,[-34,-20,-14],g(sideangle-6.06,.10)*sm(k,221,240))
  color=add(color,[9,5,5],g(sideangle-6.17,.10)*sm(k,221,240))
 elif part.startswith('leg'):
  k=v*374
  a=12*u-2
  # pant folds and side seam
  y=np.interp(k,[0,51,85,122,149,170,186,198],[640,693,740,790,803,819,837,846])
  rear=art(1249-clamp(x,-101,101),clamp(lerp(t,y,sm(t,683,737)),640,846))
  rear=mix(rear,col([91,42,24]),sm(t,680,710)*sm(y,788,740)*sm(ax,38,7))
  sidec=art(clamp(758+d*.72,708,803),clamp(y,640,841))
  plain=col([104,49,27])+scale(col([15,8,5]),light-.48+.22*fiber)
  sidec=mix(sidec,plain,sm(sidec[:,0],124,182))
  sidec=mix(sidec,plain,sm(y,737,694))
  sidec=mix(sidec,plain,sm(-d,33,64))
  color=mix(sidec,rear,sm(d,1,46))
  color=mix(color,plain,sm(y,700,622)*sm(d,2,46)*sm(ax,62,107))
  color=mix(color,waist(x,d,t,light,fiber),sm(k,54,8))
  color=add(color,[-37,-24,-14],g(a-6.06,.075)+g(a-6.06,.20)*.5)
  color=add(color,[26,11,8],g(a-5.95,.07)+g(a-6.18,.084))
  color=add(color,[16,10,8],(light-.55)*sm(k,2,32))
  color=scale(color,1-.38*sm(ax,48,3)*sm(k,160,49)*sm(k,45,67))
  # split apron, with hem and four rows of topstitch
  linen=art(288+side*clamp(a*28.4,0,114),np.interp(k,[0,51,85,122,129],[640,699,743,789,793])-.00035*(a*28.4)**2)
  linen=add(linen,[-47,-50,-39],g(a,.17)*sm(k,9,65)+g(a-4,.093))
  linen=add(linen,[11,16,17],g(a-.22,.11)+g(a-3.8,.13))
  linen=add(linen,[-33,-45,-44],g(a-.15,.022)*sm(k,8,37)*(.65+.35*np.cos(k*1.4)))
  linen=add(linen,[-38,-46,-38],g(k-127,2.9))
  hem=sm(k,129,126)
  border=sm(a,-.04,.025)*sm(a,4.04,3.96)
  color=add(color,[-45,-20,-13],(g(a-4.02,.4)+g(a+.04,.37))*hem*sm(k,0,17)+g(k-129,7)*border)
  # canvas edge under the fold
  turnunder=sm(a,4.22,4.1)*sm(a,3.8,4.015)*hem*sm(k,1,29)
  color=mix(color,col([174,108,70])+scale(col([24,19,17]),light+.23*fiber),turnunder)
  color=mix(color,linen,border*hem)
  # foot
  front=art(228+clamp((ax-56)*.86,-45,45),clamp(t,847,993))
  outer=art(clamp(761+d*.92,639,808),clamp(t,846,993))
  back=art(1186+clamp((ax-56)*.86,-42,42),clamp(t,847,993))
  shoe=mix(front,back,sm(d,-33,20))
  shoe=mix(shoe,outer,sm(abs(ax-56),23,44))
  welt=art(clamp(760+d*.91,643,805),np.interp(k,[347,354,367,374],[974,978,989,994]))
  turn=art(226+clamp((ax-56)*.83,-40,40),np.interp(k,[198,208,231,243],[845,854,878,889]))
  turn=add(turn,[18,16,9],nz-.1)
  turn=add(turn,[-39,-28,-19],g(k-235,1.2)*(.72+.28*np.sin(a*32)))
  turn=add(turn,[23,19,10],g(k-237,1.4))
  shoe=add(shoe,[-55,-32,-19],g(k-247,6))
  shoe=add(shoe,[42,27,18],g(d+102,33)*g(t-945,15)*g(ax-48,26))
  welt=mix(welt,col([58,30,26]),sm(k,359,371)*.74)
  welt=add(welt,[-33,-20,-13],g(k-367,5)*sm(np.sin(a*13),-.3,.4))
  welt=add(welt,[23,15,7],g(k-356,1.4))
  shoe=mix(shoe,turn,sm(k,251,241))
  shoe=mix(shoe,welt,sm(k,347,353))
  color=mix(color,shoe,sm(k,197,201))
 elif part.startswith('sole'):
  rib=np.cos((d-abs(ax-56)*.47)*.41)
  color=col([55,27,27])+scale(col([18,10,6]),rib)
 elif part.startswith('arm'):
  k=v*283
  a=(u*12+5)*pi/6
  f=np.cos(a)
  fold=k+6*np.sin(a*2+k*.025)
  color=col([139,52,159])+scale(col([35,22,39]),f+.21*fiber)
  color=add(color,[37,20,39],light-.5)
  color=add(color,[18,11,23],g(fold-44,11)+g(fold-72,7))
  color=add(color,[-34,-19,-33],g(fold-60,11)*.59+g(k-100,8))
  shoulder=ax-101-.17*(t-402)-.09*d
  color=mix(color,col([138,53,161])+scale(col([34,18,36]),light-.45+.15*fiber),sm(k,38,0)*.72)
  edge=g(k-8,23)
  color=add(color,[-33,-19,-34],g(shoulder,1.5)*edge)
  color=add(color,[30,18,29],g(shoulder-3,2.2)*edge)
  # stretched folds and softer shoulder seams
  pleat=k-73+12*np.cos(a+.45)+5*np.sin(a*2)
  color=add(color,[-22,-16,-23],g(pleat,3.6)*sm(f,.61,-.6))
  color=add(color,[19,14,19],g(pleat-6,4)*sm(f,.44,-.65))
  color=add(color,[-14,-7,-11],sm(f,-.4,-1)*sm(k,40,105))
  cuff=col([200,127,219])+scale(col([24,26,23]),f+.17*fiber)
  cuff=add(cuff,[24,16,24],g(k-117,8)+g(k-139,4))
  cuff=add(cuff,[-68,-62,-65],g(k-153,9)+.61*g(k-104,4)+.17*g(k-132+np.cos(a*3)*4,2))
  cuff=add(cuff,[18,11,20],g(k-115,4)*np.cos(a*4+.12*k))
  cuff=add(cuff,[-21,-16,-20],g(k-140,1)*(.67+.33*np.sin(47*a)))
  color=mix(color,cuff,sm(k,101,105))
  skin=col([242,142,87])+scale(col([26,39,41]),f+.18*fiber-.23*sm(k,172,186))
  skin=add(skin,[-53,-54,-42],g(k-152,7)+.64*g(k-189,6))
  color=mix(color,skin,sm(k,151,155))
  cuff=col([247,211,176])+scale(col([19,28,33]),f+.15*fiber)
  cuff=add(cuff,[14,18,22],g(k-203,6)+g(k-216,4))
  cuff=add(cuff,[-53,-58,-56],g(k-188,6)+g(k-224,5))
  cuff=add(cuff,[-26,-27,-24],g(k-215,1)*(.66+.32*np.cos(a*64)))
  color=mix(color,cuff,sm(k,187,190))
  red=gloves(light,nz,fiber)
  seam=15*np.sin(2*a+.43)
  red=add(red,[-46,-34,-21],g(seam,1.5)*(.8+.2*np.cos(k*1.35))+g(k-268+2*f,1)*.6+g(k-225,7))
  red=add(red,[29,17,13],g(seam-2,1.3)+g(k-232,3))
  quilt=(np.cos((k-230)*.28+a*12)+np.cos((k-230)*.28-a*12))*.5
  red=add(red,[13,6,4],quilt)
  red=add(red,[-14,-9,-6],g(quilt+1,.22)+g(k-280,2))
  red=add(red,[23,11,7],g(k-275,2.5))
  color=mix(color,red,sm(k,222,226))
 else:
  red=gloves(light,nz,fiber)
  rad=np.hypot((u-.5)*2,(v-.5)*2)
  color=add(red,[-26,-16,-10],g(rad-.92,.175))
  color=add(color,[33,16,8],g(rad-.53,.22))
  if part.startswith('finger'):
   color=add(color,[-34,-16,-12],g(u-.5,.08)*sm(rad,.18,.76))
  color=add(color,[-29,-13,-11],g(rad-.56,.045)*(.7+.3*np.cos(27*np.arctan2(v-.5,u-.5))))
 # contact shadows, hue shifted in the half-tones
 color=color*(1-clamp(ao*.97-.005,0,.77)[:,None]*col([.59,.71,.74]))
 return clamp(color,1,255)

def gloves(light,nz,fiber):
 return col([193,36,30])+scale(col([60,30,23]),light+.27*nz-.41+.09*fiber)

def occlude(me,count=80):
 tree=BVHTree.FromPolygons([v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
 rayset=[Vector((cos(i*2.399963)*sqrt(1-z*z),sin(i*2.399963)*sqrt(1-z*z),z)) for i,z in enumerate(np.linspace(-1,1,count*2))]
 ao=[]
 for v in me.vertices:
  n=v.normal
  o=v.co+n*.005
  occ=0
  for dr in rayset:
   w=n.dot(dr)
   if w>.0:
    r=tree.ray_cast(o,dr,.21)[3]
    if r!=None:occ+=w*(1-r/.21)**2
  ao.append(occ*2/count)
 return np.array(ao)
def bake(me,SS=1):
 load_src()
 w=1024*SS
 target=np.zeros((w*w,3),np.float32)
 me.calc_loop_triangles()
 uvs=np.array([(a.uv[0]*w,(1-a.uv[1])*w) for a in me.uv_layers[0].data])
 attrs=np.column_stack([sc.V,np.array([tuple(v.normal) for v in me.vertices]),occlude(me)])
 regions={}
 for tr in me.loop_triangles:
  uv=uvs[list(tr.loops)]
  p=attrs[list(tr.vertices)]
  x,y=np.maximum(np.floor(uv.min(axis=0)).astype(int),0)
  X,Y=np.minimum(np.ceil(uv.max(axis=0)).astype(int),w)
  j,i=np.mgrid[y:Y,x:X]
  a,b,c=uv
  mat=np.linalg.inv(np.column_stack([b-a,c-a]))
  h,k=mat@np.stack([i.flatten()+.5-a[0],j.flatten()+.5-a[1]])
  inside=(h>=-1e-6)&(k>=-1e-6)&(h+k<=1.000001)
  k=k[inside];h=h[inside]
  coords=np.stack([1-h-k,h,k],axis=1)@p
  group=sc.parts[tr.polygon_index]
  regions.setdefault(group,[]).append(((j*w+i).ravel()[inside],coords))
 for group,cells in regions.items():
  l,r,a,b=sc.atlas[group]
  for m in range(0,len(cells),50):
   ids,vals=zip(*cells[m:m+50])
   ids=np.concatenate(ids)
   vals=np.vstack(vals)
   u=((ids%w+.5)/SS-l)/(r-l)
   v=((ids//w+.5)/SS-a)/(b-a)
   target[ids]=shade(group,u,v,*vals.T)
 arr=target.reshape((w,w,3))
 mask=arr[:,:,0]>0
 print('coverage',mask.mean())
 if SS>1:
  arr=arr.reshape((1024,SS,1024,SS,3)).sum(axis=(1,3))
  counts=mask.reshape((1024,SS,1024,SS)).sum(axis=(1,3))
  arr/=np.maximum(counts[:,:,None],1)
  mask=counts>0
 pad(arr,mask,16)
 # jpeg with no color management conversion
 im=bpy.data.images.new('Boulanger',1024,1024,alpha=False)
 im.colorspace_settings.name='Non-Color'
 rgba=np.ones((1024,1024,4),np.float32)
 rgba[:,:,:3]=arr[::-1]/255
 im.pixels.foreach_set(rgba.ravel())
 im.filepath_raw=str(Path('tmp/wax.jpg').absolute())
 im.file_format='JPEG'
 bpy.context.scene.render.image_settings.quality=98
 im.save(quality=98)
 bpy.data.images.remove(im)
