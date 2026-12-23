import sys
k=sys.argv[1] if len(sys.argv)>1 else "study"
from PIL import Image
im=Image.open('tmp/'+k+'.png')
a=Image.new('RGB',im.size,'#d3c9bc');a.paste(im,mask=im.getchannel('A'));a.save('tmp/'+k+'-check.png')
