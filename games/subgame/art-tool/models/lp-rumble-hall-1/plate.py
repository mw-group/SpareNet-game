"""Lay out the Blender photographs. No scene lighting or overlays on the model."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np,math
def panel(name,w,h,light=False):
 raw=Image.open('tmp/'+name+'.png').convert('RGBA')
 y,x=np.mgrid[:h,:w].astype('f');y/=h;x=x/w-.5
 t=np.exp(-3.0*x*x-7.2*(y-.48)**2)
 a,b=([21,32,63],[79,113,151]) if light else ([17,26,57],[60,80,124])
 rgb=np.array(a)+t[...,None]*(np.array(b)-np.array(a))
 bg=Image.fromarray(rgb.astype('uint8'))
 photo=raw.resize((w,h),Image.Resampling.LANCZOS)
 bg.paste(photo,(0,0),photo.getchannel('A'))
 return bg
sheet=Image.new('RGB',(1600,1680),'#101b34')
def title():
 w,h=3200,136
 c=Image.new('RGB',(w,h),'#142043')
 d=ImageDraw.Draw(c)
 font=ImageFont.load_default(size=76)
 d.text((w/2,63),'hall1',fill='#ffedc6',font=font,anchor='mm',stroke_width=1)
 for k in [-1,1]:
  for z in (-1,1):d.line((1600+211*k,67+z*6,1600+579*k,67+z*6),fill='#9c7247',width=2)
  def star(x,y,rad):
   pts=[]
   for i in range(16):
    a=i*math.pi/8
    r=rad*(.22 if i%2 else .52 if i%4 else 1)
    pts.append((x+r*math.cos(a),y+r*1.12*math.sin(a)))
   d.polygon(pts,fill='#ffcb68')
  star(1600+k*155,67,36);star(1600+611*k,67,12)
 d.line((0,h-4,w,h-4),fill='#d5a056',width=4)
 return c.resize((1600,68),Image.Resampling.LANCZOS)
sheet.paste(title(),(0,0))
sheet.paste(panel('hero',1600,880,True),(0,68))
sheet.paste(panel('carousel',470,328),(0,956))
sheet.paste(panel('home',608,328,True),(478,956))
sheet.paste(panel('marquee',506,328),(1094,956))
sheet.paste(panel('starboard',1600,388,True),(0,1292))
sheet.save('out/sheet.png',compress_level=7)
