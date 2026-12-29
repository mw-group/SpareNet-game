from PIL import Image,ImageDraw
import json
acts=json.load(open('tmp/actions.json'))
for t in [3,7]:
 canvas=Image.new('RGB',(7*200,6*264),'#88817B')
 for i,a in enumerate(acts):
  p=Image.open('tmp/act%02d-%d.png'%(i,t)).convert('RGBA').resize((200,253),Image.Resampling.LANCZOS)
  x=i%7*200;y=i//7*264
  canvas.paste(p,(x,y),p)
  ImageDraw.Draw(canvas).text((x+4,y+243),a,fill='white')
 canvas.save('tmp/proof%d.jpg'%t,quality=92)
