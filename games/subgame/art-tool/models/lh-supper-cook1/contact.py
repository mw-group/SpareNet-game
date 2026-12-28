from PIL import Image
import sys
prefix,nx,ny=sys.argv[1:4]
nx,ny=int(nx),int(ny)
for i in range(nx*ny):
    a=Image.open('tmp/'+prefix+str(i)+'.png').convert('RGBA')
    w,h=a.size
    if i==0:
        dst=Image.new('RGB',(w*nx,h*ny),(221,231,233))
    dst.paste(a,(w*(i%nx),h*(i//nx)),a)
if len(sys.argv)>4: dst.thumbnail((int(sys.argv[4]),2000))
dst.save('tmp/'+prefix+'.png')
