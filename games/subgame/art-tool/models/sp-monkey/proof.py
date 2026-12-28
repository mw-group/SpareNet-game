from PIL import Image
import sys
name=sys.argv[1];c,r=map(int,sys.argv[2:4])
a=Image.open('tmp/'+name+'0.png');w,h=a.size
s=Image.new('RGB',(c*w,r*h),'#ffefd9')
for i in range(c*r):
    a=Image.open(f'tmp/{name}{i}.png')
    s.paste(a,(i%c*w,i//c*h),a.getchannel('A'))
s.save('tmp/'+name+'-grid.png')
