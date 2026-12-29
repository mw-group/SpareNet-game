"""High relief masters for the hydraulic works. 1 sample per 1.953125 mm.
Each repeating high is a regular displaced surface in texel coordinates.
Orthographic transfer to the shared 4 m low UV square. No source resizing.
Storage is the Z coordinate of each vertex, X,Y implicit in its grid index.
"""
import bpy,numpy as np,os,math
N=2048
y,x=np.mgrid[0:N,0:N].astype('f')
def clip(a):return np.clip(a,0,1)
def shift(a,x,y):return np.roll(a,(y,x),axis=(0,1))
def field(period):
 # periodic cubic noise, independent at every octave
 a=rng.normal(size=(N//period,N//period)).astype('f')
 for ax in (0,1):
  n=a.shape[ax]
  u=np.arange(N,dtype='f')/period
  w=u%1;w=w*w*(3-2*w);w=w[None,:] if ax else w[:,None]
  a=np.take(a,u.astype('i'),ax)*(1-w)+np.take(a,(u.astype('i')+1)%n,ax)*w
 return a
def src(name):
 im=bpy.data.images.load(os.path.abspath('art/hd/'+name+'.png'),check_existing=False)
 im.colorspace_settings.name='Non-Color'
 w,h=im.size
 p=np.empty((h,w,4),'f');im.pixels.foreach_get(p.ravel());bpy.data.images.remove(im)
 assert min(w,h)>=1152,(name,w,h)
 return p[::-1,:,:3].copy()
def save(p,a):
 im=bpy.data.images.new('Bake',N,N,alpha=False)
 im.colorspace_settings.name='Non-Color'
 b=np.ones((N,N,4),'f');b[:,:,:3]=clip(a[::-1])
 im.pixels.foreach_set(b.ravel());im.filepath_raw=os.path.abspath('tmp/hd/'+p+'.jpg')
 im.file_format='JPEG';im.save(quality=95)
 bpy.data.images.remove(im)
def quilt(names,horizontal=False):
 # seam path breaks around flakes, four independent native-resolution cuts
 rgb=np.zeros((N,N,3),'f');sumw=np.zeros((N,N),'f')
 cuts=[src(z) for z in names]
 for j in range(4):
  a=cuts[j%len(cuts)]
  # Match independently scanned patches before laying them up. Preserve
  # chroma detail, normalize only tile-wide gain and mean.
  mu=a.mean((0,1),dtype='d').astype('f')
  sp=max(.047,float(np.std(a.mean(2))))
  if len(cuts)>1 and names[0]!=names[1]:
   target=.072 if names[0] not in ('rock','wall') else .088
   a=(a-mu)*min(1.45,target/sp)+.5
  if not horizontal:a=np.rot90(a,[0,1,3,2][j])
  elif j>=2:a=np.rot90(a,2)
  i0,i1=(j%2)*1024,(j//2)*1024
  yy,xx=np.ogrid[-64:1088,-64:1088]
  v,u=(yy+i1)%N,(xx+i0)%N
  d=np.minimum(np.minimum(yy+64,1087-yy),np.minimum(xx+64,1087-xx)).astype('f')
  w=clip(d/95)**2;w*=np.exp(.34*grit[v,u]+.6*patina[v,u])
  i,k=(rng.integers(0,s-1151) for s in a.shape[:2])
  rgb[v,u]+=w[:,:,None]*a[i:i+1152,k:k+1152];sumw[v,u]+=w
 return rgb/sumw[:,:,None]
def tint(names,col,contrast=1.,keep=1.,horizontal=False):
 a=quilt(names,horizontal)
 mean=a.mean((0,1),dtype='d').astype('f')
 lum=a.mean(2,keepdims=True)-mean.mean()
 return clip((lum*(1-keep)+(a-mean)*keep)*contrast+np.float32(col)+.016*patina[:,:,None])
def edge(x,p):return abs((x+p*.5)%p-p*.5)
def smooth(x):
 t=clip(x);return t*t*(3-2*t)
def hexagon(a,b):return np.maximum(abs(a),np.abs(a)*.5+np.abs(b)*.8660254)
def stamp(mat,dist,depth,color,edgew=2):
 mix=smooth(.5-dist/edgew)
 mat[:]+=mix[...,None]*(np.asarray(color,dtype='f')-mat)
 return mix*depth
def bolts(cx,cy,rad):
 # inset old washers, extruded bevelled hexagonal studs
 r=np.hypot(cx,cy);bh=hexagon(cx,cy)-rad*.61
 shade=clip(1.45-r/(rad*1.45))
 v=-1.1*shade+2.6*smooth(.5+(rad-r)/2.4)+4.5*smooth(.5-bh/2.8)
 return v,shade,smooth(.5-bh/2.)
def bake(name,a,z,rough,metal):
 # Bake high slope, signed normal divergence, horizon occlusion on a torus.
 # A high sample lies directly above every low texel centre.
 z=z.astype('f')
 np.save('tmp/hd/'+name+'_high.npy',z)
 dx=(shift(z,-1,0)-shift(z,1,0))*.5
 dy=(shift(z,0,-1)-shift(z,0,1))*.5
 inv=1/np.sqrt(1+dx*dx+dy*dy)
 n=np.stack([-dx*inv,dy*inv,inv],axis=2)
 curv=(shift(n[:,:,0],-1,0)-shift(n[:,:,0],1,0)+shift(n[:,:,1],0,1)-shift(n[:,:,1],0,-1))*.25
 np.save('tmp/hd/'+name+'_curve.npy',curv.astype('e'))
 ao=np.zeros_like(z)
 for i,j in [(1,0),(0,1),(-1,0),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
  horizon=0.
  for r in (1,3,7,15,32):
   horizon=np.maximum(horizon,(shift(z,i*r,j*r)-z)/(r*math.hypot(i,j)))
  ao+=horizon/np.sqrt(1+horizon**2)
 ao=clip(1-.125*ao)
 col=a*(.48+.52*ao[:,:,None])+(.15*curv+.085*clip(curv*2)*metal)[:,:,None]
 orm=np.stack([ao,clip(rough-.1*curv+.03*fine),clip(metal+z*0)],2)
 save(name,col);save(name+'_normal',n*.5+.5);save(name+'_orm',orm)
 print('Transferred',name,'AO',round(float(ao.mean()),3),'slope',round(float(n[:,:,0].std()),3),flush=True)
def ground(name,a,scale,base=.8):
 lum=a.mean(2);noise=lum-lum.mean()
 high=lum-(shift(lum,2,0)+shift(lum,-2,0)+shift(lum,0,2)+shift(lum,0,-2))*.25
 z=scale*(noise*.75+high*.4+.032*grit+.025*patina)+.042*fine
 metal=0
 rough=base-noise*.33+patina*.026
 if name in ('wall','cast','tile','metal'):
  # Formwork rebates, chipped floor seams, relieved panel edges
  spacing={'wall':(1024,512),'cast':(1024,512),'metal':(512,512),'tile':(512,512)}[name]
  sx,sy=spacing
  ux=edge(x,sx);uy=edge(y,sy)
  d=np.minimum(ux,uy)
  d=d+(.13 if name=='metal' else .66)*(grit+.3*fine)
  groove=smooth((3.9-d)/3)
  gutter=clip(1-d/9)
  intensity=dict(wall=.45,cast=.5,tile=.92,metal=1)[name]
  a*=1-(.45*groove+.18*gutter)[:,:,None]*intensity
  z-=(3.4*groove+1.4*gutter)*intensity
  if name in ('wall','cast'):
   f=np.hypot(ux-47,uy-56)+.45*grit
   m=1 if name=='cast' else .65
   z+=m*(smooth(9-f)*-4.+smooth(13-f)*.48)
   a*=1-(.47*m*smooth((12-f)/6))[:,:,None]
  if name=='tile':
   a*=1-.111*smooth((patina+grit*.15-.38)*4)[:,:,None]
   stain=smooth((field(128)+.28*field(32)+.27*grit-1.22)*2)
   a*=1-.193*stain[:,:,None]
   rough-=.21*stain
  if name=='metal':
   h,sh,t=bolts(ux-22,edge(y-128,256),10)
   z+=h
   a+=t[:,:,None]*.145-sh[:,:,None]*.05
   metal=.24+.62*t+.32*clip((noise-.14)*4)
   rough-=.114*t
   # seam corrosion and edge burnish
   pat=smooth((23+9*grit+8*patina-d)/14)
   seam=pat*clip(.45+patina*.35+.38*fine)
   a+=seam[:,:,None]*np.float32([.19,.035,-.017])
   z-=.34*seam
   a+=.137*smooth(3-abs(d-6))[:,:,None]
 if name=='steel':
  metal=.79+.1*grit-.12*patina
 if name=='rock':
  z+=noise*8+patina*1.2
 if name=='wall':
  z-=.67*clip(.68-6*(a[:,:,0]-a[:,:,1]-.073))
 if name=='asphalt':
  oil=clip((field(256)+patina*.7+.24*grit-1.05)*.86)
  a*=1-.29*oil[:,:,None];rough-=.25*oil
 bake(name,a,z,rough,metal)
def strips(service=False):
 # Horizontal 256-texel stock with 16px gutters. Masks operate in high coordinates.
 a=np.zeros((N,N,3),'f');z=np.zeros((N,N),'f')
 rough=np.full_like(z,.56);metal=np.full_like(z,.24)
 def band(i,color):
  s=slice(256*i,256*i+256)
  a[s]=color[s] if isinstance(color,np.ndarray) and len(color)==N else color
  return s
 blue=tint(['metal','iron'],(.229,.27,.30),.84)
 ochre=tint(['yellow','yellow'],(.897,.584,.136),.88)
 red=tint(['wall','wall2'],(.542,.188,.116),.76)
 ivory=tint(['white','cast'],(.79,.72,.577),.82)
 bare=tint(['iron','metal'],(.42,.396,.352),.96)
 dark=blue*.32
 w=y%256;d=np.minimum(w,255-w)
 flakes=clip((grit*.64+fine*.48+patina*.72-1.14)*2.6)
 rust=bare*(.86,.53,.32)
 def flake(g):return g*(1-flakes[:,:,None])+rust*flakes[:,:,None]
 if not service:
  band(0,flake(np.where(((x-.78*w)%256 <124)[:,:,None],ochre,dark)))
  band(1,flake(ochre));band(2,blue);band(6,red);band(7,ivory)
  s=band(3,bare*.72)
  slot=np.hypot(clip(edge(x,64)-7)*0+np.maximum(0,edge(x,64)-7),np.maximum(0,53-d))-11
  z[s]=stamp(a[s],slot[s],-12,dark[s]*.32,5)
  for i in (2,6):
   s=slice(256*i,256*i+256)
   lip=clip((26-d)/5);m=smooth((d-32)/4)*smooth((41-d)/3)
   z[s]+=(-lip*3+m*1.6)[s]
   h,sh,t=bolts(edge(x+16,256),d-58,12.5)
   z[s]+=h[s];a[s]+=t[s,:,None]*.117-sh[s,:,None]*.067
   metal[s]+=.61*t[s]
  s=band(4,dark*.64)
  net=np.minimum(edge(x+w,64),edge(x-w,64))
  z[s]=stamp(a[s],net[s]-4,7,bare[s],3)
  metal[s]=.67
  s=band(5,(ivory*(1.14,1.15,1.19)+.044*patina[:,:,None]))
  wire=np.minimum(edge(x+w,16),edge(x-w,16))
  a[s]*=1-.29*smooth(1.2-wire[s,:,None])
  z[s]=stamp(a[s],np.minimum(edge(x[s],256),edge(w[s]-128,512))-5,5,blue[s]*.7)
  rough[s]=.34
 else:
  # service colours, black return rubber, warm gunmetal, cast vents, checkered plate, safety glazing
  band(0,flake(ochre));band(1,red);band(2,blue*.86);band(3,dark*.75)
  s=band(4,bare*(1.21,.92,.58));metal[s]=.76
  s=band(5,blue*.52);rough[s]=.84
  s=band(6,bare*.86);metal[s]=.76
  u=(x+w)%64-32;v=(x-w)%64-32
  tread=np.maximum(clip(1-(u/21)**2-(v/5)**2),clip(1-((32-abs(u))/5)**2-((32-abs(v))/21)**2))
  z[s]+=2.65*tread[s];a[s]+=.126*tread[s,:,None]
  s=band(7,ivory*(.55,.74,.71));rough[s]=.28
  wire=np.minimum(edge(x+w,16),edge(x-w,16))
  a[s]*=1-.49*smooth(1.2-wire[s,:,None])
  metal[3*256:4*256]=0
 # Scuffed edge paint and rubbed flange stock
 if not service:
  for i in (1,2,6):
   s=slice(256*i,256*i+256)
   w=clip((39+8*patina+6*fine+5*grit-d)/19)
   a[s]=a[s]*(1-w[s,:,None]*.66)+rust[s]*w[s,:,None]*.66
   a[s]+=.155*smooth(3-abs(d[s]-29))[:,:,None]
 a=clip(a)
 lum=a.mean(2)
 diff=lum-.25*(shift(lum,2,0)+shift(lum,-2,0)+shift(lum,0,2)+shift(lum,0,-2))
 z+=.98*diff+.067*grit+.024*fine-.26*flakes
 rough+=.12*flakes-.28*diff
 # extend all channels across the trim gutter
 for e in (z,a,rough,metal):
  for start in range(0,N,256):
   e[start:start+16]=e[start+16];e[start+240:start+256]=e[start+239]
 bake('service' if service else 'trim',a,z,rough,metal)
def foundry():
 global rng,patina,grit,fine
 rng=np.random.default_rng(5751)
 grit=field(4);patina=field(64)*.46+field(256)*.61+field(16)*.31
 fine=field(1)
 for n,inputs,col,k,scale,rough in [
  ('cast',['cast','tile'],(.548,.521,.473),.95,2.78,.833),
  ('wall',['wall','wall2'],(.533,.226,.162),.85,1.82,.71),
  ('tile',['tile','cast'],(.492,.458,.407),.87,2.17,.659),
  ('metal',['metal','iron'],(.238,.29,.337),.89,1.18,.545),
  ('rock',['rock','rock2'],(.68,.367,.247),.95,4.57,.86),
  ('sand',['sand','sand'],(.663,.511,.374),.96,3.,.91),
  ('asphalt',['asphalt','asphalt'],(.416,.394,.374),.96,2.82,.81),
  ('steel',['iron','metal'],(.327,.326,.32),.82,1.02,.47)]:
  a=tint(inputs,col,k,.93,n in ('rock','wall'))
  if n in ('cast','tile'):
   # Mix alternate continuous cuts at each site to avoid checkerboard values.
   c=tint([n],col,.64,.89,True)
   a=.29*a+.71*c
  if n in ('metal','steel'):
   c=tint([inputs[0]],col,.83,.94)
   a=.31*a+.69*c
  if n in ('sand','asphalt','cast','tile'):
   other={'sand':'asphalt','asphalt':'tile','cast':'asphalt','tile':'asphalt'}[n]
   b=tint([other],col,1.,.55)
   mix=clip(.1+patina*.145+grit*.04)[:,:,None]
   a=a*(1-mix)+b*mix
  ground(n,a,scale,rough)
 strips();strips(True)
