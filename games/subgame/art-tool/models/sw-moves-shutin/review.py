import sys
from PIL import Image
tag=sys.argv[1]
for a in ('front','side','hero','warn'):
    image=Image.open('tmp/'+tag+a+'.png').convert('RGBA')
    canvas=Image.new('RGB',image.size,'#cec8ba')
    canvas.paste((0,0,0) if a=='warn' else image,(0,0,*image.size),image.getchannel('A'))
    if a!='warn':
        canvas.resize((1200,1427),Image.Resampling.LANCZOS).save('tmp/'+tag+a+'-s.png')
    else:canvas.save('tmp/'+tag+a+'-s.png')
