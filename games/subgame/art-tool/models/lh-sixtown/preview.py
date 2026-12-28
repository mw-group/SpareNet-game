from PIL import Image
import sys
p='view' if len(sys.argv)<2 else sys.argv[1]
if p=='view':x,y,w,h=4,2,450,563
else:x,y,w,h=4,3,360,424
a=Image.new('RGB',(w*x,h*y),'#d9d5cb')
for i in range(x*y):
 b=Image.open(f'tmp/{p}{i}.png').resize((w,h),Image.Resampling.LANCZOS);a.paste(b,(i%x*w,i//x*h),b)
a.save(f'tmp/{p}.png')
