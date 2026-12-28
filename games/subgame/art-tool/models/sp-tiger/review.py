from PIL import Image
import sys
def grid(prefix,n,w,cols,file):
 out=Image.new('RGB',(w*cols,w*((n+cols-1)//cols)),(255,236,216))
 for i in range(n):
  im=Image.open('tmp/'+prefix+str(i)+'.png').convert('RGBA').resize((w,w),Image.Resampling.LANCZOS)
  out.paste(im,(i%cols*w,i//cols*w),im)
 out.save('tmp/'+file+'.png')
if len(sys.argv)==1:
 grid('p',5,394,5,'rot');grid('a',6,360,3,'poses')
else:grid(sys.argv[1],*map(int,sys.argv[2:5]),sys.argv[5])
