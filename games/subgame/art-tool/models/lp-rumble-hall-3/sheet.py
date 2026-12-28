"""Lay out unlit renders at 1.5x before downsampling."""
from PIL import Image,ImageFont,ImageDraw
import numpy as np, math
from pathlib import Path
w=2400
def view(name,tone):
 src=Image.open('tmp/'+name+'.png').convert('RGBA')
 w,h=src.size
 if tone=='sky':
  stops=[(0,(86,162,179)),(.22,(131,195,200)),(.51,(235,232,200)),(.62,(196,207,184)),(.80,(152,162,146)),(1,(154,161,144))]
 elif tone=='paper':
  stops=[(0,(208,227,214)),(1,(248,240,220))]
 else:
  stops=[(0,(122,188,198)),(.4,(232,231,209)),(1,(170,181,151))]
 strip=np.stack([np.interp(np.linspace(0,1,h),[s[0] for s in stops],[s[1][ch] for s in stops]) for ch in range(3)],axis=-1)
 bg=Image.fromarray(strip.astype('uint8')[:,None,:]).resize((w,h))
 bg.paste(src,(0,0),src)
 return bg
hero=view('hero','sky');rack=view('rack','warm');gate=view('gate','warm');vista=view('vista','paper')
sheet=Image.new('RGB',(2400,1350+792+828+24),(255,246,223))
sheet.paste(hero,(0,0))
sheet.paste(vista,(0,1362))
sheet.paste(rack,(0,2202))
sheet.paste(gate,(1200,2202))
d=ImageDraw.Draw(sheet)
d.rectangle((1194,2202,1206,sheet.height),fill='#fff6df')
def star(x,y,r):
 pts=[(x+math.cos(k*math.pi/8)*r*f,y+math.sin(k*math.pi/8)*r*f) for k,f in enumerate([1,.23,.57,.23]*4)]
 d.polygon(pts,fill='#ffedb9')
star(98,104,43)
d.text((164,50),'hall3',font=ImageFont.load_default(90),fill='#fff6db',stroke_width=1)
sheet.resize((1600,1996),Image.Resampling.LANCZOS).save('out/sheet.png')
sheet.resize((1000,1248),Image.Resampling.LANCZOS).save('tmp/print.png')
