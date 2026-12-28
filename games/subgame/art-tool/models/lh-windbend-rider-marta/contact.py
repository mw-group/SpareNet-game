from PIL import Image
import sys
pre=sys.argv[1];n=int(sys.argv[2]);m=int(sys.argv[3]);width=int(sys.argv[4])
imgs=[Image.open(f'{pre}{i}.png').convert('RGBA') for i in range(n*m)]
w,h=imgs[0].size
out=Image.new("RGB",(w*n,h*m),'#d4dce5')
for i,im in enumerate(imgs):out.paste(im,(i%n*w,i//n*h),im)
out.resize((width,round(width*h*m/(w*n))),Image.Resampling.LANCZOS).save(pre+'.png')
