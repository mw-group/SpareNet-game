import json
from PIL import Image,ImageDraw
names=json.load(open('tmp/poses.json'))
for ix in range(3):
 out=Image.new('RGB',(1344,2086),'#b3b3b3')
 d=ImageDraw.Draw(out)
 for i in range(14):
  k=ix*14+i;x=(i%2)*672;y=(i//2)*298
  for j in range(3):
   im=Image.open('tmp/pose%d_%d.png'%(k,j))
   out.paste(im,(x+j*224,y),im.getchannel('A'))
  d.text((x+14,y+280),names[k],fill='black')
 out.save('tmp/contact%d.jpg'%ix,quality=94)
