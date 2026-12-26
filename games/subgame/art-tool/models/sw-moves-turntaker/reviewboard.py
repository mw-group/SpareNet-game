from poses import *
from PIL import Image
for j in range(6):
 p=Image.new('L',(1560,3*498),44)
 for i,n in enumerate(list(clips)[j*3:j*3+3]):
    p.paste(Image.open('tmp/'+n+'.png').resize((1560,491)),(0,i*498))
 p.save('tmp/set%d.png'%j)
