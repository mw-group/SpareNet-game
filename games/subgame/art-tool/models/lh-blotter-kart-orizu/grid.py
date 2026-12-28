from PIL import Image
import sys,glob
s=sys.argv[1]
paths=sorted(glob.glob('tmp/'+s+'[0-9].png'))
w,h=Image.open(paths[0]).size
cols=4
can=Image.new('RGB',(w*cols,h*((len(paths)+cols-1)//cols)),(224,221,211))
for i,p in enumerate(paths):
    im=Image.open(p); can.paste(im,(w*(i%cols),h*(i//cols)),im)
can.save('tmp/'+s+'.png')
