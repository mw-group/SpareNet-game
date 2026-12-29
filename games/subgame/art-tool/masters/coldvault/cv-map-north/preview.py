from PIL import Image
import sys
w=int(sys.argv[1]) if len(sys.argv)>1 else 540
h=round(w*9/16)
a=Image.new('RGB',(w*2+12,h*6+28))
for i,k in enumerate([4,3,0,1,2,5,6,7,8,9,10,11]):
    im=Image.open('tmp/view%02d.png'%k)
    im.thumbnail((w,h));a.paste(im,(4+i%2*(w+4),4+i//2*(h+4)))
a.save('tmp/draft.jpg',quality=95)
