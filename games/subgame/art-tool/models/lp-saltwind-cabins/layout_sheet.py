"""Assemble the flat Blender renders on the studio proof."""
import numpy as np
from PIL import Image, ImageFont, ImageDraw
def page():
    S=2
    H=536
    paper=Image.new('RGB',(1600*S,(H*3)*S),'#f3f4ec')
    draw=ImageDraw.Draw(paper)
    for i,(slug,c,c2) in enumerate([('clover','#15614a','#f6b632'),('pepper','#433442','#df3b30'),('walnut','#1e5262','#3496aa')]):
        off=H*i
        base='tmp/in-'+slug+'-'
        # subtle cool sky through every opening of the pilot's view
        w,h=700,488
        x0=876;y0=off+24
        y=np.linspace(0,1,h*S)
        rgb=np.stack([np.interp(y,[0,.47,.7,1],(t,m,b,f)) for t,m,b,f in zip((163,202,214),(219,232,228),(236,237,220),(171,196,192))],-1).astype('uint8')
        bg=Image.fromarray(rgb[:,None]).resize((w*S,h*S))
        fg=Image.open(base+'interior.png').convert('RGBA').resize(bg.size,Image.Resampling.LANCZOS)
        bg.paste(fg,(0,0),fg)
        paper.paste(bg,(x0*S,y0*S))
        span=Image.open(base+'span.png').convert('RGBA')
        span=span.crop(span.getbbox())
        span.thumbnail((819*S,400*S),Image.Resampling.LANCZOS)
        x=(872*S-span.width)//2
        y=(off+287)*S-span.height//2
        paper.paste(span,(x,y),span)
        font=ImageFont.load_default(size=S*37)
        label='in-'+slug
        draw.text((104*S,(off+50)*S),label,font=font,fill='#253d40',anchor='lm',stroke_width=1)
        for j,col in [(0,c),(1,c2)]:
            draw.polygon([(S*(43+20*j+dx),S*(off+35+dy)) for dx,dy in [(11,0),(25,0),(13,28),(-1,28)]],fill=col)
        if i>0:
            draw.line((30*S,off*S,1576*S,off*S),fill='#bccac3',width=S)
    paper=paper.resize((1600,H*3),Image.Resampling.LANCZOS)
    paper.save('out/sheet.png')
if __name__=='__main__':page()
