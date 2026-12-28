# Rectangles (in texels, origin at lower left). Leave at least ten between sections.
rect={'face':(6,6,562,360),'nape':(580,6,283,360),'pombase':(875,6,143,18),'pom':(875,35,143,94),'tail':(875,141,143,126),'tongue':(875,279,88,52),'throat':(875,342,88,24),'tab':(974,279,44,87),
'vest':(6,378,645,263),'scarf':(6,653,645,101),'ear.R':(663,378,172,158),'ear.L':(847,378,171,158),'lip':(663,548,355,77),
'underside':(663,637,355,21),'thumb.L':(663,670,72,84),'thumb.R':(747,670,72,84),
'paw.R':(6,766,222,252),'paw.L':(240,766,222,252),'foot.R':(474,766,266,252),'foot.L':(752,766,266,252)}
for j in range(3):
 for i,su in enumerate(['.R','.L']):rect['digit%d'%j+su]=(831+j*66,670+i*48,55,36)
for k,(x,y,w,h) in rect.items():
 for l,(a,b,c,d) in rect.items():
  if l!=k:assert max(a-x-w,x-a-c,b-y-h,y-b-d)>=10,(k,l)
base=(zone=='pom')&(uv[:,:,1].mean(1)<1/7)
zone[base]='pombase'
uv[base,:,1]*=7
uv[zone=='pom',:,1]=(uv[zone=='pom',:,1]*7-1)/6
atlasuv=uv.copy()
for z,(a,b,w,h) in rect.items():atlasuv[zone==z]=(uv[zone==z]*[w,h]+[a,b])/1024
def clamp(x):return np.clip(x,0,1)
def ss(a,b,t):
 x=clamp((t-a)/(b-a));return x*x*(3-2*x)
def ga(x):return np.exp(-x*x)
def rnd(x,y):
 a=np.sin(x*127.1+y*311.7)*43758.5453123
 return (a-np.floor(a))*2-1
def nz(x,y):
 u=x%1;v=y%1;x=x-u;y=y-v
 u=u*u*(3-2*u);v=v*v*(3-2*v)
 return (rnd(x,y)*(1-u)+rnd(x+1,y)*u)*(1-v)+(rnd(x,y+1)*(1-u)+rnd(x+1,y+1)*u)*v
def col(a):return np.array([int(a[k:k+2],16) for k in (0,2,4)],float) if type(a)==str else np.asarray(a)
def mix(a,b,v):return col(a)+(col(b)-col(a))*clamp(np.asarray(v))[...,None]
def tint(a,v):return col(a)*np.asarray(v)[...,None]
def wrap(x):return (x+.5)%1-.5
def length(x,y):return np.hypot(x,y)
def stroke(x,y,a,b,w,blur=1.5):
 l=b[0]-a[0];h=b[1]-a[1]
 t=clamp(((x-a[0])*l+(y-a[1])*h)/(l*l+h*h))
 return ss(w+blur,w-blur,length(x-a[0]-t*l,y-a[1]-t*h))
def pile(x,y,flow=0):
 # Directional tufts with several scales of split brush hairs
 a=x+flow+6*nz(x/35,y/44)+3*nz(x/18,y/26)
 b=y+6*nz(x/22,y/32)
 v=nz(a/13,b/33)*14+nz(a/5.2,b/18)*10+nz(a/2.3,b/9)*6
 for i in range(2):
  l=b/32+.5*i;f=wrap(l);r=rnd(np.floor(l+.5),47+i)
  d=wrap((a+i*8)/18+.7*r+.17*np.sin(5*f+r*7))
  g=ss(.5,.11,abs(f))
  v+=g*(ga((d+.08)*5)*7-ga((d-.19)*9)*6)
 return v
def yarn(x,y):
 u=wrap(x);v=wrap(y-.94*abs(u)+.08*np.sin(6*u))
 return 1-.28*ga(v/.125)-.22*(abs(u)*2)**5+.12*np.cos(6.28*(v-.38))+.063*np.sin(19*v+9*abs(u))+.065*nz(x*3,y*5)
def braid(x,y):
 a=x+.24*np.cos(pi*y);b=wrap(y)
 q=wrap(a-1.12*abs(b))
 return .99-.20*ga(q/.115)+.12*np.sin(6.28*q)-.17*ga((abs(b)-.49)/.072)+.05*np.cos(q*34)+.065*nz(9*x,11*y)
def stitch(c,x,y,r,shade='ffdda0',w=.18):
 d=length(x,np.maximum(abs(y)-.17,0))
 return mix(tint(c,1-.53*ga(d/(w*1.65))*r),shade,ss(w+.045,w-.045,d)*r)
def light(n,p):
 l=n@unit([-.43,-.48,.83])
 edge=ss(.44,.96,n@unit([-.6,.6,.64]))
 return clamp(.48+.43*l+.21*edge+.06*np.cos(p[:,2]*.02))
def paint(z,p,n,u,v,oc):
 x,y,h=p.T;X=abs(x);nx,ny,nh=n.T
 sx=np.sign(x)
 L=light(n,p)
 fuzz=rnd(np.round(u*2048),np.round(v*2048))
 # base coat, dark value shifts to plum with soft reflected rose from below
 def fur(a,b,boost=0):
  f=pile(a,b)
  k=clamp(L+boost)
  c=mix('482132','944123',k*1.25)
  c=mix(c,'e68a40',ss(.59,1.14,k)*.72)
  return c+tint([1,.79,.51],f*(.63+k*.79))+tint([12,6,12],ss(-.24,-.98,nh))
 def cream(a,b,boost=0):
  return mix('bb7060','ffdb91',L*.9+.22+boost)+tint([1,.94,.67],pile(a,b))
 if z in ['face','nape','underside']:
  a=(u-.5)*(1140 if z=='face' else 855)
  b=h
  # stroke direction follows low cheeks
  A=a+np.sign(a)*(.67*(h-904)*ga((h-878)/108))*ss(38,184,abs(a))
  c=fur(A,b,.045)
  if z!='underside':
   j=np.interp(v*528,hs,np.arange(len(hs)))
   d=(j-17)*.5
   # knit band in deep petrol, rolled edges and stranded mustard diamonds
   bx=(u*22 if z=='face' else u*10+22)*2
   by=(j-16.6)*2.45
   xu=wrap(bx/5.333)
   pat=np.abs(wrap((np.floor(bx*2)+.5)/10.666))*2+abs((np.floor(by*1.5)+.5)/4.46-1)
   deco=ss(.62,.55,pat)*ss(.10,.21,pat)+ss(.12,.05,abs(pat-.93))*ss(.24,.13,abs(d-.4))
   c=tint(c,1-.46*ga((d+.20)/.23)-.33*ga((d-1.33)/.31))
   band=mix(mix('0c3340','228789',L),mix('da7620','ffda68',L+.28),deco)
   band=tint(band,yarn(bx,by)*(.8+.21*ga((d-.54)/.4)))
   band+=tint([9,23,19],ga((d+.07)/.075)+ga((d-1.1)/.065))
   c=mix(c,band,ss(-.33,-.27,d)*ss(1.43,1.36,d))
  if z=='face':
   c=facepaint(c,p,n,L,A)
 elif z.startswith('ear'):
  c=fur(u*530,v*325,.085)
  d=length((X-278)/61,(h-1127)/64)
  inner=mix('a63d31','fc9970',.38+.29*(1127-h)/61+.3*L)+tint([1,.8,.65],pile(x,h)*.81)
  c=tint(c,1-.44*ga((d-1)/.12)*ss(-10,-43,y))
  c=mix(c,inner,ss(1.01,.95,d)*ss(-16,-43,y))
  a=np.arctan2(h-1127,X-278)
  c=stitch(c,(d-.87)*2.1,wrap(a*2.25),ss(-20,-42,y),'ffc17d',.09)
 elif z=='pombase':return tint('11515a',.7+.36*yarn(u*28,v*2))
 elif z in ['scarf','pom']:
  # Neutral values are reserved for multiplication by the game.
  if z=='scarf':
   t=v*2-.5
   a=braid(u*25,t)+.38*yarn(u*54,v*8.5)
   val=224+97*(a-1.20)-31*ga((v-.49)/.075)-24*ga(v/.115)+11*L
  else:
   
   val=220+30*L+pile(u*462,v*198)*1.21
  wool=tint([1,1,1],np.clip(val+fuzz*3,160,255))

  return wool
 elif z=='tab':
  c=mix('133642','268686',u*.5+v*.38)
  c=stitch(c,(abs(u-.5)-.385)*2.4,wrap(v*8),1,'ffc772',.071)
  c=star(c,(u-.5)*2,(v-.5)*2)
 elif z=='vest':
  c=vestpaint(x,y,h,u,v,L,fur,cream)
 elif z=='tail':
  c=fur(u*428,v*226,.11)
 elif z in ['lip','tongue','throat']:
  if z=='lip':
   c=cream(x,h)
   c=tint(c,1-.36*ss(.15,.44,v)-.18*ss(.3,.53,v))
   c=mix(c,'491b23',ss(.37,.48,v))
   c=mix(c,'260f20',ss(.42,.81,v))
  elif z=='tongue':
   oc=.86+.14*oc
   c=mix('a42546','ff8678',ss(.08,.68,v))+tint([21,27,21],ga((v-.71)/.17)*ga((X-11)/9))
  else:c=mix('461421','250f20',v)
 elif z.startswith('foot'):
  xx=X-155+.071*(y+64)
  c=fur(676*u,330*v,.015)
  c=tint(c,1-.31*ga((h-100)/18)*ss(-154,-81,y))
  c+=tint([26,18,9],ga((h-64)/42)*ss(-112,-190,y))
  # dark separations, round pads on the sole
  c=tint(c,1-ss(-105,-178,y)*.57*ga((abs(xx)-33)/8)*ss(1,28,h))
  sole=mix('502231','803d3a',ga(h/17))
  for a,b,w,r in [(0,-23,62,53),(-51,-113,21,32),(0,-137,26,34),(51,-113,21,32)]:
   d=length((xx-a)/w,(y-b)/r)
   sole=mix(sole,mix('a04a4a','f59673',ga(d)*.87),ss(1.05,.90,d))
  c=mix(c,sole,ss(6,1,h))
 else:
  paw=z.startswith('paw')
  c=fur(u*(431 if paw else 150),v*(337 if paw else 90),-.025 if paw else .025)
  if paw:
   c=tint(c,.64+.36*ss(0,.34,v))
   c=mix(c,'aa5950',.7*ss(1,.8,length(wrap(u)/.139,(v-.89)/.146)))
  else:
   c=tint(c,.88+.16*ss(0,.73,v))
   if z.startswith('digit'):
    mid=[.60,.125,.015][int(z[5])]
   else:mid=.40
   c=mix(c,'cb6b58',.61*ss(1,.78,length(wrap(u-mid)/.147,(v-.60)/.306)))
 if z in ['face','nape','vest','tail'] or z.startswith(('ear','paw','foot')):
  glint=ss(.38,.9,n@unit([-.73,.53,.55]))*ss(.16,.68,L)
  c+=tint([35,24,9],glint)
 return tint(c,oc)+tint([1,.94,.9],2.85*fuzz)
def star(c,x,y):
 c=tint(c,1+.05*np.sin(65*y))
 for i in range(6):
  a=i*pi/3;u=x*cos(a)-y*sin(a);v=x*sin(a)+y*cos(a)
  m=stroke(u,v,(0,0),(0,.68),.032,.023)
  for s in [-1,1]:m+=stroke(u,v,(0,.34),(.17*s,.52),.025,.018)
  c=mix(c,'ffcf70',m)
 return c
def facepaint(c,p,n,L,A):
 x,y,h=p.T;X=abs(x)
 d=length(x/119,(h-840)/104)
 soft=nz(x/7,h/9)
 c=tint(c,1-.34*ga((d-1)/.11))
 c+=tint([20,8,3],ga((h-848)/63)*ga((X-238)/75))
 patch=mix('ca8360','ffe2a3',clamp((h-746)/145)*.89+.16)+tint([1,.75,.65],pile(A,h)*.87)
 patch=tint(patch,1-.35*ga((h-874)/29)*ga(x/55)-.16*ga((d-.95)/.072))
 c=mix(c,patch,ss(1.032,.961,d+.023*soft))
 an=np.arctan2(h-843,X)
 c=stitch(c,(d-.922)*3.35,wrap(an*4.8),.78*ss(68,91,X),'aa592f',.078)
 # warm cheeks and tiny embroidered freckles
 c=mix(c,'f36956',.55*ga((X-193)/58)*ga((h-875)/36))
 for a,b,w in [(158,873,3.6),(182,885,3.2),(205,875,4),(174,862,3.2),(192,858,2.7)]:
  c=mix(c,'ffaf76',.86*stroke(X,h,(a,b),(a+9,b-4),w))
 # orbital shading
 u=(X-129)/55
 top=929-7*u-13*u*u+2*np.sign(x);bot=891+17*u*u-5*u
 c=tint(c,1-.49*ga((X-123)/58)*ga((h-925)/39))
 c+=tint([38,23,10],ga((h-top-17)/16)*ga(u/.99)*ss(988,965,h))
 c=tint(c,1-.26*ga((h-top-32)/4)*ss(1.2,.78,abs(u)))
 c+=tint([42,22,9],ga((h-bot+7)/6)*ss(1.12,.62,abs(u)))
 # sclera, dark amber iris with crescent reflected light
 iris=length((X-120)/35,(h-916)/35)
 eye=mix('ffedba','b96743',ss(bot,top,h)*.72)
 base=mix('361320','ad501e',ss(919,890,h))
 base=mix(base,'ffc345',ga((iris-.76)/.1)*ss(908,890,h)*.72)
 base=mix(base,'2d1118',ss(.82,.95,iris))
 base=mix(base,'210e16',ss(.68,.56,iris))
 eye=mix(eye,base,ss(1.04,.93,iris))
 eye=mix(eye,'fffce1',ss(7.7,5.2,length(x-np.sign(x)*120+10,h-915)))
 eye=mix(eye,'ffca80',ss(3.7,1.5,length(x-np.sign(x)*120-8,h-906)))
 c=mix(c,'3a131a',ss(bot-5,bot-2,h)*ss(top+2,top-1,h)*ss(1.18,.965,abs(u)))
 c=mix(c,eye,ss(bot-1,bot+2,h)*ss(top+1,top-1,h)*ss(1.12,1,abs(u)))
 line=top+4*ss(.73,1.19,u)
 c=mix(c,'210e17',ss(8.2,4.6,abs(h-line))*ss(1.26,.94,u)*ss(-1.08,-.97,u))
 # softly tapered expressive brows
 a=(X-57)/126
 b=1012+17*np.sin(pi*(a+.04))-27*a+np.sign(x)*2
 w=6+11*ss(1,.2,a)
 e=length((h-b)/w,(a-clamp(a))/.108)
 c=tint(c,1-.57*ga((h-b+11)/17)*ss(1.1,.81,a)*ss(-.13,.04,a))
 c=mix(c,mix('351316','642d19',ss(b-4,b+12,h)) + tint([5,4,2],nz(X/15,h/3)),ss(1.13,.89,e))
 # seam beneath nose
 c=mix(c,'63271e',ss(3.2,1.1,abs(x))*ss(876,859,h)*ss(837,844,h))
 # leather nose
 a=(h-888)/31
 r=length(x/(47+14*np.clip(a,-1,1)),a)
 c=tint(c,1-.43*ga((r-1)/.16))
 nose=mix('2e1116','58231b',ss(-.4,.62,a))
 nose+=tint([78,56,37],.69*ga((a-.6)/.23)*ga((x+13)/27))
 nose=mix(nose,'1e0b12',ss(1.05,.51,length((X-23)/9,(h-880-.62*(X-23))/7)))
 nose+=tint([38,24,16],ga((r-.94)/.052)*ss(.2,.82,a))
 nose=tint(nose,1-.34*ga(x/2.4)*ss(.32,-.4,a))
 return mix(c,nose,ss(1.04,.968,r))
def vestpaint(x,y,h,u,v,L,fur,cream):
 i=abs(u*24-12);j=v*12
 a=(u-.5)*1536;b=v*488
 c=fur(a,b,-.033)
 d=length(x/173,(h-334)/170)
 c=mix(c,cream(a,b,-.08),ss(1.107,.936,d+.043*nz(x/8,h/13))*ss(0,-60,y))
 # slightly rounded hem, overcast edge, wool herringbone
 X=(i-2.83)*60;Y=(j-4.84)*31
 r=length(np.minimum(0,X-31),np.minimum(0,Y-31))
 edge=31-r
 c=tint(c,1-.52*ga((edge+2)/13))
 tweed=mix('653036','bf6c2e',.21+.84*L)
 chevron=wrap(b/20+abs(wrap(a/38))*1.8)
 tweed=tint(tweed,.97+.125*np.sin(chevron*6.28)+.081*np.cos(a*1.6)+.073*np.sin(1.8*b)+.10*nz(a/3,b/3))
 tweed=tint(tweed,1-.49*ga((j-11.74)/.91)-.45*ga((i-6.83)/2.65)*ga((j-9.3)/2.3))
 # rolled honey binding
 tweed=tint(tweed,1-.46*ga((edge-15)/6))
 tweed=mix(tweed,mix('733421','efaa56',ga((edge-7)/5)),ss(15,11,edge))
 tweed=stitch(tweed,(edge-22)/19,wrap((X-Y)/20),.9,'ffd089',.082)
 def mend(cx,cy,w,h,rot,color,mask):
  nonlocal tweed
  l=(i-cx)*61;m=(j-cy)*34
  xx=l*cos(rot)+m*sin(rot);yy=m*cos(rot)-l*sin(rot)
  d=length(np.maximum(0,abs(xx)-w+10),np.maximum(0,abs(yy)-h+10))-10
  fabric=tint(color,.58+.65*L+.09*np.cos(xx*1.56)+.1*np.cos(yy*1.39)+.056*nz(xx/2,yy/2))
  fabric=tint(fabric,1+.21*ga((d+5)/3))
  tweed=tint(tweed,1-.62*ga((d-1)/7)*mask)
  tweed=mix(tweed,fabric,ss(1,-1,d)*mask)
  along=np.where(abs(xx)-w<abs(yy)-h,xx,yy)
  tweed=stitch(tweed,wrap((along+.2*d)/21),d/24,mask,'ffe2a2',.107)
 mend(4.24,6.65,38,37,-.23,'277882',x>0)
 mend(4.12,9.23,36,33,.22,'ef652a',x>0)
 mend(9.9,6.8,49,36,.16,'c04a25',x<0)
 # polished boxwood buttons and crosses of dark thread
 for j0 in [6.34,8.43,10.52]:
  dx=(i-3.8)*54;dy=(j-j0)*33
  d=length(dx,dy);mask=(x<0)
  tweed=tint(tweed,1-.69*ga(length(dx-4,dy+7)/30)*mask)
  button=mix('a74a18','ffbc42',ss(-23,15,dy))
  button=tint(button,1-.44*ga((d-16)/2.3)+.21*ga((d-20)/3)-.33*ss(22,26,d))
  button=mix(button,'fff096',ga((d-20)/2)*ss(8,21,dy))
  button=mix(button,'4d1c1e',ss(4,2.5,length(abs(dx)-6,abs(dy)-6)))
  button=mix(button,'793621',ss(3,1,abs(abs(dx)-abs(dy)))*ss(10,7,d))
  tweed=mix(tweed,button,ss(26,24,d)*mask)
 # Turned armhole tape
 arm=length(np.maximum(0,abs(i-7)*56-75),np.maximum(0,abs(j-9)*33-30))-38
 tweed=tint(tweed,1-.35*ga((arm-9)/14))
 tweed=mix(tweed,mix('53252a','e59a52',ga((arm-6)/5)),ss(15,10,arm))
 tweed=stitch(tweed,(arm-17)/20,wrap((i*54+j*33)/19),.76,'ffcc83',.069)
 c=mix(c,tweed,ss(-2,2,edge))
 return tint(c,1-.32*ss(528,592,h))
def ambient():
 N=normals(xyz);bvh=BVHTree.FromPolygons(xyz,tr,all_triangles=True)
 dr=np.array([[cos(i*2.4)*sin(math.acos(i/40)),sin(i*2.4)*sin(math.acos(i/40)),i/40] for i in range(-39,40)])
 oc=[]
 for p,n in zip(xyz,N):
  dirs=dr[(dr@n)>.13]
  dist=np.array([bvh.ray_cast(p+n*.002,d,.20)[3] or .2 for d in dirs])
  oc.append(1-.68*np.mean((1-clamp(dist/.2))**1.55))
 return avg(np.asarray(oc)[:,None])[:,0]
def bake():
 N=normals(xyz)
 N=normalized(.43*avg(N)+.57*N)
 occ=ambient()
 result=np.zeros((1024,1024,4),np.float32)
 for z,(a,b,w,h) in rect.items():
  # Interpolate smooth surface fields in each chart
  chart=np.zeros((h,w,8));sel=zone==z
  props=np.c_[xyz*1000,N,occ,np.ones(len(xyz))]
  for tri,coord in zip(tr[sel],uv[sel]*[w,h]):
   x0,y0=coord.min(0).astype(int);x1,y1=np.ceil(coord.max(0)).astype(int)
   y1=min(y1,h);x1=min(x1,w)
   j,i=np.mgrid[y0:y1,x0:x1]
   bc=np.stack([i+.5,j+.5,np.ones_like(j)],-1)@np.linalg.inv(np.c_[coord,np.ones(3)])
   ok=bc.min(-1)>=-1e-7
   chart[j[ok],i[ok]]=bc[ok]@props[tri]
  yy,xx=np.where(chart[:,:,7]>.5)
  d=chart[yy,xx]
  vals=paint(z,d[:,:3],normalized(d[:,3:6]),(xx+.5)/w,(yy+.5)/h,d[:,6])
  result[b+yy,a+xx,:3]=clamp(vals/255)
  result[b+yy,a+xx,3]=1
 print('atlas occupancy',result[:,:,3].mean())
 for i in range(8):
  holes=result[:,:,3]==0
  for axis,s in [(0,-1),(1,-1),(1,1),(0,1)]:
   p=np.roll(result,s,axis=axis)
   ok=holes&(p[:,:,3]>0);result[ok]=p[ok]
 result[:,:,3]=1
 img=bpy.data.images.new('cocoa',1024,1024,alpha=False,float_buffer=True)
 img.colorspace_settings.name='Non-Color'
 img.pixels.foreach_set(result.ravel())
 sc=bpy.context.scene
 sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=98
 sc.render.image_settings.color_mode='RGB'
 sc.view_settings.view_transform='Raw'
 img.save_render(os.path.abspath('tmp/coat.jpg'),scene=sc)
bake()
