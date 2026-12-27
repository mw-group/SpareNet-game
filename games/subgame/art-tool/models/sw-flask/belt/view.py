import sys; from PIL import Image
for n in sys.argv[1]:
    r=[Image.open('%s-%d.png'%(n,v)).convert('RGB') for v in range(3)]; o=Image.new('RGB',(r[0].width,sum(q.height for q in r))); y=0
    for q in r: o.paste(q,(0,y)); y+=q.height
    o.thumbnail((2000,2000)); o.save('../../../build/january/v-%s.jpg'%n,quality=85)
