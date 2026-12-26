from PIL import Image
import sys
views=sys.argv[1:] or ['view'+str(i) for i in range(4)]
im=Image.new('RGB',(410*len(views),790),(172,168,164))
for i,n in enumerate(views):
    a=Image.open('tmp/'+n+'.png').convert('RGBA').resize((410,790),Image.Resampling.LANCZOS)
    im.paste(a,(410*i,0),a)
im.save('tmp/compare.jpg',quality=97)
