from PIL import Image
import sys
ls=[Image.open(i).convert('RGBA') for i in sys.argv[2:]]
w,h=ls[0].size
im=Image.new('RGB',(sum(q.width for q in ls),h),(233,232,214))
x=0
for q in ls: im.paste(q,(x,0),q);x+=q.width
im.thumbnail((1900,1000));im.save(sys.argv[1])
