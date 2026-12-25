from PIL import Image
import sys
for i in range(10):
 p=sys.argv[1]+'0'+str(i)
 img=Image.open('tmp/'+p+'.png')
 img.resize((1440,466),Image.Resampling.LANCZOS).save('tmp/m'+p+'.png')
