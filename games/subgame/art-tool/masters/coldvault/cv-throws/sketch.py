from PIL import Image,ImageDraw
import math
im=Image.new('RGB',(1440,920),'#ddd9cd')
d=ImageDraw.Draw(im)
for j in range(3):
 for k in range(4):
  x=185+k*355;y=296+j*298
  def pt(a,b):return x+a,y-b
  def line(p,c,w):d.line([pt(a,b) for a,b in p],c,w,joint='curve')
  def box(a,b,c,e,f,r=4):d.rounded_rectangle([pt(a,e),pt(c,b)],r,f)
  def oval(a,b,w,h,f,t=None,sz=2):d.ellipse([pt(a-w,b+h),pt(a+w,b-h)],f,t,sz)
  g='#393f3f';m='#6a726e';s='#b0afa2';o='#b87230';l='#e5dbb8';b='#595038'
  oval(4,0,88,6,'#bcb9af')
  h=[145,169,166,260][k]
  if k==0:
   box(-32,0,32,17,g);oval(0,70,70,72,'#343b26')
   for a in [-52,-30,0,30,52]:
    line([(a*.55,11),(a,51),(a,75),(a*.8,103),(a*.6,118)],'#515735',13)
   box(-45,121,45,128,'#bf8f45');box(-31,133,31,h,g)
   box(-69,59,69,67,'#696849')
  if k==1:
   box(-58,1,58,h,'#808583',11);box(-58,104,58,142,l);box(-58,95,58,100,l)
   for a in [0,22,66,151,162]:
    box(-61,a,61,a+7,g);box(-61,a+3,61,a+6,s)
  if k==2:
   box(-54,1,54,h,m)
   for a in [0,144]:
    box(-59,a,59,a+23,g);box(-59,a+7,59,a+20,s);box(-56,a+2,56,a+6,o)
   for r in range(4):
    for u in [-45,-16,16,45]:oval(u,42+r*28,7 if abs(u)>20 else 10,11,'#181c1c',s)
  if k==3:
   box(-53,2,53,172,'#51331e',31);box(-24,146,24,213,'#493627');box(-29,197,29,208,b)
   line([(-6,202),(-9,228),(18,249),(21,268)],'#8d7351',31)
   line([(0,202),(6,229),(24,246),(28,264)],'#c2ac83',13)
   for a in [-56,-40,0,40,56]:
    line([(a*.8,3),(a,21),(a,139),(a*.8,160),(a*.45,180)],m,5)
   for a in [7,46,128,182,190]:
    w=59 if a<155 else 30
    box(-w,a,w,a+8,g);box(-w,a+4,w,a+7,'#9e8c6a')
   continue
  box(-30,h,30,h+15,b);box(-24,h+13,24,h+40,g)
  box(-24,h+16,24,h+21,m)
  t=[1,0,-1][j]
  line([(-28*t,h+37),(13*t,h+40),(64*t,h+1),(80*t,h-82)],g,11 if t else 31)
  line([(-28*t,h+41),(13*t,h+44),(67*t,h+4),(83*t,h-82)],s,3)
  oval(-17*t,h+28,7,7,s,g)
  if j!=2:
   oval(-32 if t else -52,h+4,35 if t else 12,32,None,g,6)
   oval(-32 if t else -52,h+4,35 if t else 12,32,None,s,3)
im.save('concept.png')
