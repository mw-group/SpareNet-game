from PIL import Image
for fn in ['turn','distance']:
 a=Image.open('tmp/'+fn+'.png')
 im=Image.new('RGB',a.size,'#fff6e6')
 im.paste(a,mask=a.getchannel('A'))
 if fn=='turn':
    im.crop((0,0,a.width,978)).save('tmp/upper.png')
    im.crop((0,978,a.width,a.height)).save('tmp/lower.png')
 else:im.save('tmp/small.png')
