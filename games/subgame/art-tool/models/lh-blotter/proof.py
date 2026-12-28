import sys
from PIL import Image
p=sys.argv[1];n=int(sys.argv[2]);w=int(sys.argv[3]);k=int(sys.argv[4])
b=Image.new('RGB',(w*k,w*((n+k-1)//k)),(227,222,209))
for i in range(n):
 a=Image.open('tmp/'+p+str(i)+'.png').convert('RGBA').resize((w,w),Image.Resampling.LANCZOS)
 b.paste(a,(w*(i%k),w*(i//k)),a)
b.save('tmp/'+p+'.png')
