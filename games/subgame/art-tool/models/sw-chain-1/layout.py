"""Mount the unlit renders and add typeset captions."""
from PIL import Image,ImageDraw,ImageFont
import sys,os,json
def mount(path,background='#e4dfd3'):
    a=Image.open('tmp/'+path+'.png').convert('RGBA')
    b=Image.new('RGB',a.size,background);b.paste(a,mask=a.getchannel('A'))
    return b
def compare(im,file):
    right=Image.new('RGB',(460,2000),'#e5dfd5')
    y=0
    for ref in ['chain','chain-2','ink-a','style-ink','iron']:
        p=Image.open('refs/'+ref+'.jpg')
        p.thumbnail((460,680))
        right.paste(p,(0,y));y+=p.height+5
    w,h=im.size
    cmp=Image.new('RGB',(w+460,max(h,min(1050,y))),'#e6dfd5')
    cmp.paste(im);cmp.paste(right,(w,0))
    cmp.save('tmp/'+file+'.jpg',quality=92)
if sys.argv[1]=='proof': compare(mount('proof'),'compare')

if sys.argv[1]=='stage':
    stack=Image.new('RGB',(1600,1800))
    for i,n in enumerate(['room','tower']):
        stack.paste(mount(n,'#f5eee4'),(0,i*900))
    compare(stack,'scene-review')

if sys.argv[1]=='sheet':
    plan=json.load(open('tmp/plan.json'))
    cat=Image.open('tmp/catalogue.png').convert('RGBA')
    total=cat.height+1810
    page=Image.new('RGB',(1600,total),'#e5dfd2')
    draw=ImageDraw.Draw(page)
    for y,n in [(0,'room'),(905,'tower')]:
        page.paste(mount(n,'#f5eee4'),(0,y))
    for y in (900,1805):draw.rectangle((0,y,1600,y+4),fill='#3a3531')
    off=1810
    ycut=plan[4][0]
    draw.rectangle((0,off+ycut,1600,total),fill='#d9d1c4')
    draw.line((0,off+ycut,1600,off+ycut),fill='#9f9484',width=2)
    page.paste(cat,(0,off),cat.getchannel('A'))
    for y,height,names,scale in plan:
        font=ImageFont.truetype('Courier New Bold.ttf',21 if scale==1 else 18)
        bw=(1600-44)/len(names)
        for i,n in enumerate(names):
            title='sw-'+n+('-far' if scale!=1 else '')
            x=22+bw*(i+.5)
            baseline=off+y+height-(31 if scale==1 else 25)
            hw=draw.textlength(title,font)/2+18
            draw.line((x-bw*.45,baseline,x-hw,baseline),fill='#9f9484',width=1)
            draw.line((x+hw,baseline,x+bw*.45,baseline),fill='#9f9484',width=1)
            draw.text((x,baseline),title,fill='#433a31',font=font,anchor='mm')
    page.save('out/sheet.png')
    compare(page.crop((0,1810,1600,1810+ycut)),'near-review')
    compare(page.crop((0,1810+ycut,1600,total)),'far-review')
    compare(mount('distance'),'distance-review')

