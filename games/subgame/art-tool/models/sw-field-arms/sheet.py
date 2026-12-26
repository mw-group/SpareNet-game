# Loaded in make.py so all views are made from the exported GLBs.
def held(k,p):
 clip={'pendulum':'maul-ready','coatstand':'pole-ready','umbrella':'maul-guard','casement':'maul-guard','pillow':'toss'}[k]
 obs,g=inst('hero',pose=clip)
 hand='gripL' if k in ('umbrella','casement') else 'gripR'
 T=g[hand].copy()
 if k=='pillow':
  # Hand holds the corner of the pillow during wind-up.
  T=T@np.array(Matrix.Translation((-.201,.003,.144))@Matrix.Rotation(.32,4,'X'))
 prop,_=inst(k,p,transform=T)
 return obs+prop
pieces=[('pendulum',''),('coatstand',''),('umbrella','open'),('umbrella','closed'),('casement','glass'),('casement','shards'),('pillow','')]
if '--study' in args:
 for n in range(2):
  clear()
  for i,(k,p) in enumerate(pieces[n*4:n*4+4]):
   for j,a in enumerate([-65,-25,38,115]):
    obs=held(k,p)
    box=place(obs,0,0,rot(a,6))
    s=min(2.40/box[0],2.3/box[2])
    place(obs,(j-1.5)*2.5,(1.5-i)*2.5,Matrix.Identity(4),s)
  render('pose'+str(n),1750,1750,10,3)
  py('-c',f"from PIL import Image;i=Image.open('tmp/pose{n}.png');b=Image.new('RGB',i.size,(175,172,166));b.paste(i,mask=i.getchannel('A'));b.save('tmp/pose{n}-check.jpg',quality=94)")
else:
 py('verify.py')
 # All dimensions in these plates refer to final pixels. Render at double density.
 from math import floor
 def show(k,p,ang,scale,x,y,person=False):
  objs=held(k,p) if person else inst(k,p)[0]
  angle=rot(*ang)
  b=place(objs,(x-width*.5)*.002,(height*.5-y)*.002,angle,scale*.002)
  return b[0]*scale,b[2]*scale
 def artplate(k):
  global width,height
  width=1600;height=570
  clear()
  def prop(x,y,angle,scale,part=''):
   return show(k,part,angle,scale,x,y)
  if k=='pendulum':
   prop(130,285,(0,0),302);prop(271,285,(83,6),302);prop(408,285,(155,7),302)
   # detail view separately masked in the sheet layout
   primary=(-24,21);part=''
  if k=='coatstand':
   prop(125,285,(16,0),221);prop(297,285,(83,0),221);prop(464,285,(202,0),221)
   primary=(-58,11);part=''
  if k=='umbrella':
   prop(261,286,(-12,11,-7),418,'open');prop(676,284,(136,12,38),354,'open')
   prop(946,278,(89,0,-39),516,'closed')
   primary=(51,13);part='open'
  if k=='casement':
   prop(207,285,(-5,3),522,'glass');prop(528,285,(123,12),480,'glass')
   prop(849,285,(-15,4),505,'shards')
   primary=(-24,6);part='glass'
  if k=='pillow':
   prop(289,285,(8,60,-4),870)
   prop(804,179,(14,-63,-2),643)
   prop(801,426,(8,9,4),669)
   primary=(28,7);part=''
  objs=held(k,part)
  box=place(objs,0,0,rot(*primary))
  zoom=min(474/box[0],510/box[2])
  place(objs,(1310-width*.5)*.002,0,Matrix.Identity(4),zoom*.002)
  render('large-'+k,width*2,height*2,width*.002,5)
  if k in ['pendulum','coatstand']:
   clear();width=474;height=570
   objs=inst(k)[0]
   # Upper end only. Find the middle in projected space.
   R=rot(-17,10,-10) if k=='pendulum' else rot(-12,43,-5)
   z=1.209 if k=='pendulum' else 1.468
   for o in objs:o.matrix_world=Matrix.Scale(2.03 if k=='pendulum' else 1.92,4)@R@Matrix.Translation((0,0,-z))
   render('inset-'+k,width*2,height*2,width*.002,6)
 def proof(k):
  global width,height
  clear();width=534;height=280
  def obj(x,a,p=''):
   show(k,p,a,105,x,140)
  if k=='pendulum':
   obj(60,(0,0));obj(149,(150,0));obj(230,(61,7))
   a=(-35,14);p='';x=405
  if k=='coatstand':
   obj(60,(-18,0));obj(130,(150,0));obj(195,(80,6))
   a=(-58,12);p='';x=390
  if k=='umbrella':
   obj(64,(0,0),'open');obj(178,(146,11),'open')
   obj(251,(90,0,-41),'closed')
   a=(-62,9);p='open';x=411
  if k=='casement':
   obj(55,(0,0),'glass');obj(144,(162,4),'glass');obj(227,(0,0),'shards')
   a=(37,10);p='glass';x=412
  if k=='pillow':
   obj(55,(0,77));obj(141,(0,-69));obj(225,(19,12))
   a=(-26,4);p='';x=405
  show('sword','',(0,0),105,260 if k=='coatstand' else 290,140)
  show(k,p,a,105,x,140,True)
  render('scale-'+k,1602,840,width*.002,4)
 def alternative(k):
  global width,height
  clear();width=534;height=225
  if k=='umbrella':
   p='closed';angles=[(90,0,-40),(-90,0,39),(50,5,-20)];a=(-61,5)
  else:
   p='shards';angles=[(-18,1),(167,4),(64,5)];a=(-23,6)
  for x,o in zip([56,142,222],angles):show(k,p,o,105,x,112)
  show('sword','',(0,0),105,278,112)
  show(k,p,a,105,413,112,True)
  render('alt-'+k,1602,675,width*.002,4)
 for k in makers:
  artplate(k);proof(k)
  if k in ('umbrella','casement'):alternative(k)
 py('layout.py')
