from PIL import Image
from timing import samples
from os.path import exists
import sys
i=sys.argv[1]
img=Image.new('RGB',(1280,1440),'#8d877d')
for j,(a,st) in enumerate(samples.items()):
 for c,fi in enumerate(st):
  p='tmp/fp_'+i+'_'+a+'_%02d.png'%fi
  if exists(p):
   z=Image.open(p).convert('RGBA').resize((320,180))
   img.paste(z,(320*c,180*j),z)
img.save('tmp/preview'+i+'.jpg',quality=91)
