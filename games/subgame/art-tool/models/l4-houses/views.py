from publish import *
S=Image.new('RGB',(1520,1736),bg)
for j,name in enumerate(NAMES):
 mesh=exported(name)
 for k,a in enumerate([0,90,180,270,30,-128]):
  S.paste(paintview(name,a,[1,1,1,1,10,18][k],248,244,aa=1,mesh=mesh),(k*252,j*248))
S.save('tmp/turns.png')
S=Image.new('RGB',(1540,640),bg)
# sixty metres at 1080 vertical pixels, 60 degree vertical angle.
for j,name in enumerate(NAMES[:5]):
 for i,a in enumerate([16,120]):
  for k in [0,1]:
   mesh=exported(name+('-far' if k else ''))
   p,n,u,f,_=mesh
   mid=0 if name!='cabin' else -1.68
   if name.startswith('house'):mid=3.9
   if name=='station':mid=7.65
   if name=='mast':mid=4.5
   w=[300,370,380,190,300][j]
   s=1080/(2*60*np.tan(np.pi/6))
   X=w/s/4;Y=152/s
   v=raster(mesh,atlas,a,-3,(w//2,304),bg,(-X,mid-Y,X,mid+Y),aa=2,ground=name!='cabin')
   S.paste(v,([0,300,670,1050,1240][j]+k*w//2,8+i*312))
S.save('tmp/60m.png')
