from glob import glob
from PIL import Image,ImageDraw
paths=sorted(glob('tmp/test-*.png'))
for j in [0,1]:
 p=Image.new('RGB',(1550,1900),(123,119,113));d=ImageDraw.Draw(p)
 for i,path in enumerate(paths[j*25:j*25+25]):
  a=Image.open(path);x=i%5*310;y=i//5*380
  p.paste(a,(x,y),a);d.text((x+8,y+6),path[9:-4],fill='white',font_size=16)
 p.save('tmp/motion%s.jpg'%j,quality=92)
