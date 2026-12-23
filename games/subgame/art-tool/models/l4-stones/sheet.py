"""Unlit review sheet. Renders the actual exported buffers, at the runtime texture resolution."""
from review import *
from math import sin,cos
paper=(251,244,230)
ink=(37,65,78)
red=(151,65,42)
ochre=(189,129,57)
rule=(207,184,149)
dim=(84,99,108)
S=2
rows=[('gate',542,None),('wall-long',420,None),('wall-end',462,'pillar'),('wall-low',316,'rock-c'),('fall',550,'icicles'),('rock-b',472,'cairn'),('rock-a',417,None),('peaks',351,None)]
W,H=1600,176+sum(h for _,h,_ in rows)
sheet=Image.new('RGB',(W*S,H*S),paper)
pen=ImageDraw.Draw(sheet)
def text(x,y,s,size,color=ink,bold=.0,anchor='lm',spacing=0):
 f=ImageFont.load_default(size=int(size*S))
 if spacing:
  for c in s:
   pen.text((int(x*S),int(y*S)),c,color,font=f,anchor=anchor,stroke_width=round(bold*S))
   x+=f.getlength(c)/S+spacing
 else:pen.text((int(x*S),int(y*S)),s,color,font=f,anchor=anchor,stroke_width=round(bold*S))
def line(a,b,c,d,color=rule,sz=1):
 pen.line((a*S,b*S,c*S,d*S),fill=color,width=int(sz*S))
def diamond(x,y,r):
 pen.polygon([(x*S,y*S-r*S),((x+r*.68)*S,y*S),(x*S,(y+r)*S),((x-r*.68)*S,y*S)],ochre)
def put(k,x,y,w,h,yaw,pitch):
 p,t,j,d=load(k);tex=gettex(j)
 if k=='peaks':
  # Inward views from the same point, unwrap the angular view to a panorama.
  theta=np.rad2deg(np.arctan2(p[:,:,1],p[:,:,0]))
  a=(theta-yaw+180)%360-180
  use=np.ptp(a,axis=1)<60
  v=p.copy()
  v[:,:,0]=-np.deg2rad(a)
  v[:,:,1]=np.linalg.norm(p[:,:,:2],axis=2)/1000
  v[:,:,2]=np.arctan2(p[:,:,2]-1.7,np.linalg.norm(p[:,:,:2],axis=2))
  im=draw(v[use],t[use],tex,w*S,h*S,box=(-.82,-.47,.82,0))
  # let the valley haze dissolve into the paper
  buf=np.array(im)
  buf[:,:,3]=(buf[:,:,3]*np.clip(np.linspace(7,0,h*S)[:,None],0,1)).astype(np.uint8)
  im=Image.fromarray(buf)
 else:
  floor=-3 if k=='icicles' else .0001
  im=draw(p,t,tex,w*S,h*S,yaw,pitch,floor,.96)
  if k!='icicles':
   # A soft contact on the sheet, outside of the colour silhouette only.
   # The last visible pixel in each column of the model gives the ground
   # trace, including the gap under the portal and the pitch of the long walls.
   occupied=np.asarray(im)[:,:,3]>127
   low=im.height-1-occupied[::-1].argmax(0)
   keep=occupied.any(0)&(low>low[occupied.any(0)].max()-.27*im.height)
   dx=np.arange(im.width)[keep];dy=low[keep]
   buf=np.zeros(occupied.shape,dtype=np.uint8)
   sigma=min(8*S,h*S*.021)
   for off in range(-int(sigma*1.35),int(sigma*.95)+1):
    buf[np.clip(dy+off,0,im.height-1),dx]=95
   shadow=Image.fromarray(buf).filter(ImageFilter.GaussianBlur(sigma))
   sheet.paste((93,64,59),(x*S,y*S,(x+w)*S,(y+h)*S),shadow)
 sheet.paste(im,(x*S,y*S),im)
def title(x,y,key,idx):
 text(x,y,str(idx).zfill(2),21,red,.35)
 text(x+48,y,'m4-'+key,27,ink,.48)
def pair(k,x,y,w,h,angles,stack=False):
 for i,(yaw,el) in enumerate(angles):
  if stack:put(k,x,y+i*(h//2),w,h//2,yaw,el)
  else:put(k,x+i*(w//2),y,w//2,h,yaw,el)
text(47,49,'High Pass',56,ink,1.)
line(327,29,327,71,rule,1)
text(355,55,'STONE AND ICE',23,red,.4,spacing=2.3)
text(1545,38,'LAND   04     /     VALLEY POST',21,ink,.4,'rm')
text(1545,73,'Unlit   /   shared 1024 px atlas viewed at 512 px',21,dim,.0,'rm')
y=112;idx=1
for k,h,secondary in rows:
 line(49,y,1551,y)
 line(49,y,123,y,red,3)
 title(52,y+35,k,idx);idx+=1
 area=h-72
 if k=='peaks':
  put(k,49,y+57,736,area,84,0)
  put(k,815,y+57,736,area,179,0)
  text(1546,y+36,'Interior views toward the north and west',20,dim,0,'rm')
 elif k=='wall-low':
  line(928,y+24,928,y+h-25)
  title(961,y+35,secondary,idx);idx+=1
  pair(k,41,y+57,870,area,[(18,14),(201,11)])
  pair(secondary,943,y+57,611,area,[(-21,10),(216,15)])
 else:
  angles={'gate':[(14,8),(206,12)],'wall-long':[(22,10),(202,14)],'wall-end':[(22,8),(210,13)],'rock-b':[(18,10),(222,16)],'rock-a':[(-22,12),(209,14)],'fall':[(16,7),(209,12)]}[k]
  bound=1192
  if secondary:
   bound={'wall-end':768,'rock-b':790,'fall':780}[k]
   line(bound+300,y+23,bound+300,y+h-25)
   title(bound+325,y+35,secondary,idx);idx+=1
   pair(secondary,bound+315,y+56,1242-bound,area,[(22,10),(199,12)] if secondary!='icicles' else [(11,1),(201,7)],secondary=='icicles')
  pair(k,37,y+54,bound-53,area,angles)
  line(bound,y+25,bound,y+h-25)
  farw=(290 if secondary else 356)
  text(bound+farw/2,y+35,'m4-'+k+'-far',22,dim,.27,'mm')
  pair(k+'-far',bound+6,y+58,farw-12,area,angles,True)
 y+=h
line(49,y,1551,y)
text(51,y+30,'HIGH PASS     /     ENVIRONMENT',16,red,.25,spacing=1.1)
text(1548,y+30,'12 models    +    6 distance meshes',18,dim,0,'rm')
sheet=sheet.resize((W,H),Image.Resampling.LANCZOS)
sheet.save('out/sheet.png')
sheet.resize((900,round(H*900/W)),Image.Resampling.LANCZOS).save('tmp/review.png')
