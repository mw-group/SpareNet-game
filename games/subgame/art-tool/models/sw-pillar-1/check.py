from PIL import Image
import sys
f=sys.argv[1] if len(sys.argv)>1 else 'proof'
a=Image.open('tmp/'+f+'.png').convert('RGBA')
w=int(sys.argv[2]) if len(sys.argv)>2 else a.width
h=round(w*a.height/a.width)
a=a.resize((w,h),Image.Resampling.LANCZOS)
p=Image.new('RGB',(w+456,h),'#ddd6c7')
p.paste(a,(0,0),a)
y=0
for fn in ['pillar','ink-a','style-ink','pillar-2','sheet']:
    b=Image.open('refs/'+fn+'.jpg')
    b=b.resize((456,round(b.height*456/b.width)),Image.Resampling.LANCZOS)
    p.paste(b,(w,y));y+=b.height
p.save('tmp/compare.jpg',quality=93)
