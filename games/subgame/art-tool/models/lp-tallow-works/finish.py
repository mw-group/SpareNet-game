"""Compose the Blender emission passes at 1600 px and verify the shipped GLBs."""
from inspectset import *
from layout import *
def caption(draw,x,y,txt,size,rgb,tracking,align=0):
    font=ImageFont.truetype('Futura.ttc',size*2)
    advances=[font.getlength(c) for c in txt]
    x=x*2-align*(sum(advances)+(len(txt)-1)*2*tracking)
    for c,d in zip(txt,advances):
        draw.text((x,y*2),c,font=font,fill=rgb,anchor='lm')
        x+=d+2*tracking
def sheet():
    pos=json.load(open('tmp/positions.json'))
    w,h=width*2,height*2
    y,x=np.ogrid[:h,:w];x=x/2;y=y/2
    bg=np.zeros((h,w,3),'f')+[32,42,57]
    for k,(T,G) in enumerate([(72,555),(575,1095),(1130,1527)]):
        band=(y>=T)&(y<=G)
        light=np.maximum(0,np.sin(math.pi*(y-T)/(G-T)))**.82*band
        bg+=light[:,:,None]*[16,18,22]
    for tag,views in pos.items():
        for u,v,a,b in views:
            f=np.exp(-((x-u)/(a*.52))**2-((y-v+b*.34)/(b*.59))**2)
            bg+=f[:,:,None]*[9,12,13]
            shadow=np.exp(-((x-u)/(a*.49))**2-((y-v+1)/(a*.039))**2)
            bg*=1-.55*shadow[:,:,None]
    canvas=Image.fromarray(bg.clip(0,255).astype(np.uint8))
    layer=Image.open('tmp/turns.png').convert('RGBA')
    canvas.paste(layer,(0,0),layer)
    draw=ImageDraw.Draw(canvas)
    gold=(255,196,106); cool=(183,199,206)
    caption(draw,43,36,'TALLOW',25,gold,7)
    caption(draw,240,37,'CHANDLER’S WORKS',18,(244,223,185),3)
    caption(draw,1556,37,'SHARED 1024² ATLAS   /   UNLIT',14,cool,2,1)
    draw.line((1000,74,2400,74),fill=(143,119,89),width=2)
    for y in [70,568,1106]:
        draw.line((84,2*y,3116,2*y),fill=(104,108,111),width=2)
    for tag,L,R,T,G,_ in layout:
        y=538 if G<540 else 1076 if G<=1040 else 1509
        x=.5*(L+R)
        o=load('out/p-'+tag+'.glb')[0]
        count=sum(len(m[4]) for m in o)
        caption(draw,x-13,y,'p-'+tag,19,gold,1.75,1)
        draw.polygon([(x*2-5,y*2),(x*2,y*2-7),(x*2+5,y*2),(x*2,y*2+7)],fill=(167,129,77))
        caption(draw,x+16,y+1,f'{count:,} TRI',14,cool,1.45)
    canvas.resize((width,height),Image.Resampling.LANCZOS).save('out/sheet.png')
if __name__=='__main__':
    from verify import report
    sheet()
    report()
