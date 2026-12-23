import sys,os
from PIL import Image
import proof,sculpt
def frame(names,w,ppm,tilt):
 dst=Image.new('RGB',(w,482),'#fff2de')
 x=22
 for n in names:
  s=sculpt.build(n)
  p=proof.draw(s,12,520,tilt=tilt,ss=2,scale=ppm)
  p=p.crop(p.getbbox())
  dst.paste(p,(x,450-p.height),p)
  x+=p.width+37
 dst.crop((0,0,min(x,w),dst.height)).save('tmp/30m.png')
if __name__=='__main__':frame(['oak','pine','birch','old','snag','bush'],1480,30.74,-6)
