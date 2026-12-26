import json,os,sys
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,'refs')
from score import lengths
frame=json.load(open('tmp/frames.json'))
atlas=Image.open('tmp/proofs.png').convert('RGBA')
def tile(n):
    x,y,w,h=frame[n];return atlas.crop((x,y,x+w,y+h))
def montage():
    for j,n in enumerate(list(lengths)[::2]):
        page=Image.new('L',(2544,1056),133);d=ImageDraw.Draw(page)
        for u,mv in enumerate(list(lengths)[j*2:j*2+2]):
            for r,a in enumerate(('front','side','game')):
                for i in range(12):
                    im=tile(mv+'_'+a+str(i));x=i*212;y=(3*u+r)*176
                    d.rectangle([x,y,x+210,y+174],fill=123+(i%2)*8+12*u)
                    page.paste(im,(x,y),im)
                    if i==0:d.text((x+1,y+2),mv+'  '+a,236)
        page.resize((1812,752),Image.Resampling.LANCZOS).save('tmp/review%d.png'%j)
    page=Image.new('L',(1596,1100),176)
    x=0
    for n in ['front','side','back','angle','opposite','rear','full']:
        im=tile(n);page.paste(im,(x,0),im);x+=im.width
    for n,x in [('close',0),('sweep',508),('full',1154)]:
        im=tile(n);page.paste(im,(x,450),im)
    for i in range(6):
        im=tile('tell'+str(i));page.paste(6,(i*266,920,i*266+266,1082),im)
    page.save('tmp/study.png')
if __name__=='__main__':montage()
