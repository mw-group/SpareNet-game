"""Lettering and timing scales for the Blender-rendered proof."""
from motion import duration,hits,steps,np
from layout import *
from PIL import Image,ImageDraw,ImageFont
def sheet():
    graphite=(21,30,39); pale=(238,236,222);muted=(161,181,194);gold=(251,184,117)
    page=Image.new('RGB',(W*2,H*2),graphite)
    d=ImageDraw.Draw(page)
    def label(p,s,size,col=pale,anchor='lm',bold=0):
        d.text((int(2*p[0]),int(2*p[1])),s,font=ImageFont.load_default(size*2),fill=col,anchor=anchor,stroke_width=bold)
    def box(x,y,w,h,color):
        d.rectangle((int(x*2),int(y*2),int((x+w)*2)-1,int((y+h)*2)-1),fill=color)
    def dash(a,b,y,c):
        box(a,y,b-a,1,c)
    label((34,48),'Scale beam',46,pale,bold=1)
    label((341,51),'P O L E A R M',15,gold)
    label((515,51),'09  ACTIONS     /     30  FPS',15,muted)
    label((1176,51),'2.30 m',17,pale,'rm')
    box(32,98,1536,373,(38,52,64))
    for x,w,a,e,name in hero:
        label((x+w/2,454),name,14,muted,'mm')
        if x>32:box(x,120,.5,326,(63,78,89))
    dash(32,1568,432,(73,90,100))
    for i,(n,T) in enumerate(duration.items()):
        a,b=hits[n];y=top+i*block
        label((34,y+16),f'{i+1:02}',16,gold)
        label((76,y+15),'pole-'+n,23,pale,bold=1)
        label((306,y+16),f'{T:.2f} s',17,muted)
        if n in steps:
            t0,t1,l=steps[n]
            label((1164,y+16),f'STEP    {abs(l):.2f} m   '+('BACK' if l<0 else 'FORWARD'),14,muted,'rm')
        lab='CONTACT  /  HOLD' if n in ('kill','backstab') else 'HIT'
        label((1388,y+16),lab,14,gold,'rm')
        label((1565,y+16),f'{a:.2f}  -  {b:.2f} s',17,pale,'rm')
        box(32,y+35,1536,146,(37,50,61))
        for j,t in enumerate(np.linspace(0,T,12)):
            x=32+j*128
            if j%2:box(x,y+35,128,146,(41,55,66))
            active=a-1e-7<=t<=b+1e-7
            if active:box(x,y+35,128,146,(57,62,65))
            label((x+64,y+167),f'{t:.2f}',13,gold if active else muted,'mm')
        dash(32,1568,y+151,(68,82,91))
        # Continuous time with each sample aligned to the centre of its frame.
        dash(96,1504,y+36,(79,95,105))
        box(96+1408*a/T,y+35,1408*(b-a)/T,3,gold)
        for j in range(12):box(95.5+j*128,y+35,1,5,muted)
    render=Image.open('tmp/frames.png').convert('RGBA')
    assert page.size==render.size
    page.paste(render,mask=render.getchannel('A'))
    page.resize((W,H),Image.Resampling.LANCZOS).save('out/sheet.png')
    page.resize((960,1337),Image.Resampling.LANCZOS).save('tmp/reduced.png')
if __name__=='__main__':sheet()
