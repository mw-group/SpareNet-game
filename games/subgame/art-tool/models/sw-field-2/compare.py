from PIL import Image
import sys
p=Image.open(sys.argv[1] if len(sys.argv)>1 else 'tmp/proof.png')
if len(sys.argv)>2:
    y,Y=map(int,sys.argv[2:4])
    p=p.crop((0,y,p.width,Y))
r=Image.new('RGB',(p.width+320,max(p.height,880)),(229,222,208))
r.paste(p)
for n,y in [('field',0),('ink-a',180),('sheet',360)]:
    ref=Image.open('refs/'+n+'.jpg')
    ref.thumbnail((320,884))
    r.paste(ref,(p.width,y))
r.save('tmp/compare.png')
