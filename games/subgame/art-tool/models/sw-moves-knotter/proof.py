from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,math
from choreography import lengths
meta=json.loads(Path('tmp/layout.json').read_text())
contact=Image.open('tmp/contact.png').convert('RGBA')
tile=meta['tile'];views=meta['views']
def crop(j):
    px,y,z,r,col,w=views[j];x=col*tile;y=r*tile
    a=contact.crop((x,y,x+tile*w,y+tile*w))
    return a.crop(a.getbbox())
def put(j,out,x,y,scale,sil=False):
    a=crop(j)
    box=round(a.width*scale/views[j][0]),round(a.height*scale/views[j][0])
    a=a.resize(box,Image.Resampling.LANCZOS)
    out.paste((0,0,0) if sil else a.convert('RGB'),(round(x-box[0]*.5),round(y-box[1]*.5)),a.getchannel('A'))
def text(out,x,y,t,s=15,c='#334043',anchor='lm'):
    draw=ImageDraw.Draw(out)
    draw.text((x,y),t,font=ImageFont.load_default(size=s),fill=c,anchor=anchor)
def strip(n):
    name=list(lengths)[n];L=lengths[name]
    out=Image.new('RGB',(12*200,3*235+38),'#e1e1dd')
    for r in range(3):
        ids=[n*36+r*12+i for i in range(12)]
        scale=min(min(194/crop(i).width,215/crop(i).height)*views[i][0] for i in ids)
        zmax=max(views[j][2] for j in ids);zmin=min(views[j][1] for j in ids)
        scale=min(210/(zmax-zmin),scale)
        for x,j in enumerate(ids):
            put(j,out,100+x*200,r*235+122-(views[j][2]+views[j][1]-zmax-zmin)*scale/2,scale)
            text(out,100+x*200,723,'%.2f'%(x*L/330),16,anchor='mm')
    text(out,8,15,name,18)
    out.save('tmp/'+name+'.png')
    out.resize((1440,445),Image.Resampling.LANCZOS).save('tmp/'+name+'s.png')
if __name__=='__main__':
    for n in range(9):strip(n)
    a=Image.new('RGB',(1500,300),'#dddbd2')
    for j in range(6):put(324+j,a,125+j*250,150,119,True)
    a.save('tmp/black.png')
