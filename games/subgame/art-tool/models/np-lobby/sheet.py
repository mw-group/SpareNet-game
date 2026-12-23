"""Arrange flat Workbench proofs without changing the rendered colours."""
import json
from PIL import Image,ImageDraw,ImageFont
import numpy as np
src=Image.open('tmp/folio.png').convert('RGBA')
pairs=json.load(open('tmp/rows.json'))
width,height=1600,2380
sheet=Image.new('RGB',(width,height),'#eee7d9')
d=ImageDraw.Draw(sheet)
ink='#41322c';muted='#87674b';gold='#ac7947';rule='#c9bda7'
def label(x,y,s,size,c=ink,track=0,anchor='l'):
    font=ImageFont.load_default(size)
    total=sum(font.getlength(i) for i in s)+track*(len(s)-1)
    if anchor=='c':x-=total/2
    if anchor=='r':x-=total
    for i in s:
        d.text((round(x),y),i,font=font,fill=c,anchor='lm')
        x+=font.getlength(i)+track
def ornament(x,y):
    for j in [-1,1]:
        d.line((x+j*10,y,x+j*54,y),gold,1)
        d.polygon([(x+j*56,y),(x+j*62,y-3),(x+j*68,y),(x+j*62,y+3)],gold)
    d.polygon([(x,y-7),(x+5,y),(x,y+7),(x-5,y)],gold)
label(41,51,'Lobby & lounge',42,ink,.4)
label(1559,55,'MOUNTAIN HOTEL    /    WINTER 1950s',17,muted,3,'r')
ornament(800,54)
for j,row in enumerate(pairs):
    top=101+j*323
    d.line((41,top,1559,top),rule,width=1)
    d.line((800,top+19,800,top+302),rule,width=1)
    for i,(key,*rest) in enumerate(row):
        off=41+778*i
        label(off+16,top+26,'%02d'%(1+j*2+i),16,gold,1.15)
        label(off+56,top+25,'np-'+key,23,ink,.65)
        for k in range(2):
            col=i*2+k
            cut=src.crop((col*758,j*530,(col+1)*758,(j+1)*530)).resize((379,265),Image.Resampling.LANCZOS)
            x=off+int(k*360);y=top+45
            bx,by,ex,ey=cut.getbbox()
            if key!='keys':
                u,v=np.meshgrid(np.arange(379),np.arange(265))
                w=(ex-bx)*(.21 if key in ['plant','lamp'] else .287)
                sh=np.exp(-((u-189)/w)**2-((v-ey+11)/9)**2)*.174
                bg=np.array(sheet.crop((x,y,x+379,y+265)))
                patch=Image.fromarray((bg*(1-sh[...,None]*[.79,.89,1])).astype('uint8'))
                sheet.paste(patch,(x,y))
            sheet.paste(cut,(x,y),cut)
d.line((41,height-18,1559,height-18),gold,width=1)
sheet.save('out/sheet.png')
sheet.resize((944,1404),Image.Resampling.LANCZOS).save('tmp/small.png')
a=Image.open('tmp/distance.png')
bg=Image.new('RGB',a.size,'#b6a591');bg.paste(a,mask=a.getchannel(3));bg.save('tmp/far.png')
