"""Contact print of the actual exported file. python3 -B sheet.py"""
from show import *
from PIL import ImageFilter
import csv
def sheet(aa=3):
 page=Image.new('RGB',(1600,3484),paper(204))
 def rect(x,y,w,h,tone):page.paste(tone,(x,y,x+w,y+h))
 def label(s,x,y,col=INK,size=15):text(page,s,x,y,size,col,2.1)
 def band(y,title,right):
  rect(0,y,1600,49,DARK);text(page,title,32,y+25,17,WHITE,2.7,'left');text(page,right,1568,y+25,14,WHITE,2.2,'right')
 rect(0,0,1600,73,DARK)
 text(page,'THE CASTER',32,37,32,WHITE,4,'left')
 text(page,'FOUNDRY    /    OILCLOTH     •     9 LB',1568,38,16,WHITE,3,'right')
 S.pose()
 for j,(a,l) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(-37,'THREE QUARTERS')]):
  x=200+400*j
  im=S.view(400,804,a,3,1.94,aa=aa)
  place(page,im,x,77,True);label(l,x,889)
 top=917
 for j,(a,tone) in enumerate([(0,157),(-86,139),(180,152)]):
  x=[0,534,1067][j];w=534 if j==0 else 533
  rect(x,top,w,409,paper(tone))
  im=S.view(w,409,a,4,.47,(0,1.604,.018),aa=aa)
  place(page,im,x+w//2,top)
 top=1326
 band(top,'FROM THE GAME CAMERA','RAGS    /    CASTER    /    PLATES        •        5 M    /    20°')
 views=[]
 for model in [S.hero,S.robe,plate]:
  S.scene=meshdata([(model,j) for j in range(4)],S.stand)
  views.append(S.view(174,319,180,20,5*27/46,(0,.94,0),distance=5,aa=aa))
 for j,(bg,fg) in enumerate([((129,128,124),WHITE),((0,0,0),WHITE),(paper(237),INK)]):
  x0=round(j*1600/3);w=round((j+1)*1600/3)-x0;y=top+49
  rect(x0,y,w,540,bg)
  for i,im in enumerate(views):
   x=x0+round((i+.5)*w/3)
   place(page,im,x,y-13)
   label(['RAGS','CASTER','PLATES'][i],x,y+277,fg,13)
   sil=Image.new('RGBA',im.size,(0,0,0,0));sil.putalpha(im.getchannel('A'))
   if j==1:
    # A single paper keyline lets the black shape show on the black swatch.
    key=Image.new('RGBA',im.size,(221,218,211,0));key.putalpha(im.getchannel('A').filter(ImageFilter.MaxFilter(5)))
    place(page,key,x,y+256)
   place(page,sil,x,y+256)
 top=1915;band(top,'IN MOTION','SW-HUMAN    /    ORIGINAL CLIPS')
 rect(0,top+49,1600,708,paper(179))
 poses=[('ready',1,-33,6),('run',2,155,12),('roll',3,72,10),('climb',3,144,11),('heavy',2,-63,6),('guard',4,-28,6),('maul-heavy',3,40,8),('sit-down',7,-128,9)]
 for j,(key,i,ang,el) in enumerate(poses):
  x,y=200+400*(j%4),top+49+354*(j//4)
  pose(key,i);im=S.view(393,308,ang,el,margin=1.11,aa=aa)
  place(page,im,x,y+4);label(key.upper().replace('-',' '),x,y+323)
 top=2672;band(top,'ONE PIECE AT A TIME','HERO    /    CASTER')
 tags=['HEAD','BODY','ARMS','LEGS']
 rect(0,top+49,1600,412,paper(209))
 for j,a in enumerate([15,156,-20,35]):
  x=200+400*j;S.pose(swap=j)
  place(page,S.view(394,372,a,3,1.962,aa=aa),x,top+50,True)
  label('HERO    +    '+tags[j],x,top+435)
 top=3133;rect(0,top,1600,351,paper(106))
 for j,a in enumerate([-28,-23,40,147]):
  x=200+400*j;S.pose(solo=j)
  place(page,S.view(373,296,a,6,margin=1.14,aa=aa),x,top+6)
  label('CASTER-'+tags[j],x,top+320,WHITE)
 page.save('out/sheet.png')
if __name__=='__main__':sheet(2 if 'proof' in sys.argv else 3)
