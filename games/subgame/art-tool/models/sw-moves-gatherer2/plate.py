"""Unlit presentation plate, built from the decoded game file."""
from proof import *
width=1600
slate=(37,40,39);fog=(214,208,197);pale=(238,233,222);clay=(176,69,42);silver=(117,112,100)
def shadow(im,x,y,r):
 U,V=np.meshgrid(np.arange(-r*2,r*2),np.arange(-r*.4,r*.4))
 a=np.exp(-1.45*((U/r)**2+(V/(r*.165))**2))
 mask=Image.fromarray((np.clip(a,0,1)*91).astype('uint8'))
 xy=(round(x-mask.width/2),round(y-mask.height/2));im.paste(ink,xy+tuple(p+q for p,q in zip(xy,mask.size)),mask)
def silhouettes():
 row=Image.new('RGB',(1600,222),(211,205,192))
 samples=[('grasp',59,0),('glance',17,-25),('gather',30,22),('gather',81,-28),('open',52,46),('tied',0,-25),('die',180,74)]
 label(row,27,21,'HELD POSES',14,'heavy',ink)
 label(row,1573,21,'SILHOUETTES     /     07',13,'mono',ink,'rm')
 for j,(n,t,a) in enumerate(samples):
  x=23+j*222;P=skin(A[n][t])
  cam=compose([P],218,140,a,3,pad=.052)
  paste(row,P,x,43,218,140,cam,3,True)
  label(row,x+109,200,'%s   %03d'%(n,t),14,'mono',ink,'mm')
 return row
def printsheet():
 dy=188;top=785
 im=Image.new('RGB',(width,top+dy*11+222),pale)
 rect(im,0,0,1600,104,slate)
 label(im,30,54,'The Rope-Gatherer',62,'display',pale)
 label(im,1568,37,'MOTION STUDIES     /     II',18,'bold',pale,'rm')
 label(im,1568,70,'11 ACTIONS    ·    30 FPS    ·    3.70 M',15,'mono',fog,'rm')
 main=skin(A['grasp'][0])
 for x,w,a,name in [(8,380,0,'FRONT'),(395,274,90,'LEFT'),(676,380,180,'BACK'),(1064,342,-38,'THREE QUARTERS')]:
  R=rot(Z,a)@rot(X,-3)
  Q=main@R;u=.5*(Q[:,0].min()+Q[:,0].max())
  mid=R@v(u,0,2.13)
  shadow(im,x+w*.5-u*66,104+159+2.13*66,94)
  paste(im,main,x,104,w,318,dict(angle=a,el=3,span=w/66,mid=mid),4)
  label(im,x+w/2,441,name,14,'bold',ink,'mm')
 rect(im,1418,104,182,358,(218,212,199))
 label(im,1509,142,'IN GAME',15,'heavy',ink,'mm')
 label(im,1509,169,'UNLIT',13,'mono',brick,'mm')
 shadow(im,1509,315,28)
 paste(im,main,1428,185,162,164,dict(angle=0,el=0,span=7.2,mid=v(0,0,2.27),dist=12.),4)
 label(im,1509,395,'12 M',16,'mono',ink,'mm')
 label(im,1509,418,'EYE  1.8 M',12,'mono',ink,'mm')
 # A continuous register of details from the three quietest moments.
 for j,(n,t,a,e,center,span) in enumerate([
  ('glance',18,-19,13,point(A['glance'][18],'eye')+.054*X,2.02),
  ('tied',0,186,26,v(0,3.05,.36),3.34),
  ('die',158,126,3,v(.11,2.45,.60),3.66)]):
  x=[0,534,1068][j];w=532
  rect(im,x,462,w,261,(149,142,130))
  paste(im,skin(A[n][t]),x,462,w,261,dict(angle=a,el=e,span=span,mid=center),3)
 rect(im,0,723,1600,62,slate)
 label(im,27,754,'Action sheet',32,'display',pale)
 label(im,1573,754,'12 EVEN SAMPLES PER ACTION     /     LINEAR KEYS',15,'mono',pale,'rm')
 angles=[(-10,4),(-32,6),(12,7),(26,2),(-16,4),(-33,5),(-56,4),(-20,6),(160,17),(-32,7),(112,6)]
 captions=['Reach','Look up','Three hauls','Recoil','Guarded recoil','Fall','Sword thrust','Return','Six knots','Breath','Release']
 for j,(n,L) in enumerate(clips.items()):
  y=top+j*dy
  rect(im,0,y,1600,dy,[pale,(224,218,205)][j%2])
  rect(im,25,y+15,32,24,clay)
  label(im,41,y+27,'%02d'%(j+1),14,'mono',chalk,'mm')
  label(im,70,y+27,n,29,'display',ink)
  label(im,1572,y+27,('%s     /     %5.2f S     /     %03d F'%(captions[j].upper(),L/30,L)),14,'mono',ink,'rm')
  Ps=snake(n)
  cam=compose(Ps,129,133,*angles[j],pad=.036)
  for i,P in enumerate(Ps):
   x=21+130*i
   paste(im,P,x,y+46,129,133,cam,3)
  rect(im,0,y+dy-1,1600,1,(182,174,161))
 im.paste(silhouettes(),(0,top+dy*11))
 im.save('out/sheet.png')
 im.resize((1000,round(im.height/1.6)),Image.Resampling.LANCZOS).save('tmp/plate.png')
if __name__=='__main__':printsheet()
