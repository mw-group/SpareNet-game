"""Assemble the unlit plates and the action timing sheet after make.py."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from stage import lengths
from pathlib import Path
from functools import lru_cache
paper=(237,234,225);ash=(221,219,208);ink=(34,34,33);muted=(107,103,96)
stone=(56,62,63);line=(164,158,146);cream=(245,243,236);rust=(170,68,41);peach=(249,157,108)
S=2
@lru_cache(None)
def font(sz):return ImageFont.load_default(size=int(sz*S))
def sheet():
    top=1014
    row=220
    im=Image.new('RGB',(1600*S,(top+10*row+49)*S),paper)
    d=ImageDraw.Draw(im)
    def rect(x,y,w,h,clr):
        d.rectangle((round(x*S),round(y*S),round((x+w)*S)-1,round((y+h)*S)-1),fill=clr)
    def txt(x,y,s,sz=16,col=ink,space=1.,anchor=0,bold=0):
        f=font(sz)
        w=[f.getlength(c)+space*S for c in s]
        x=x*S-anchor*(sum(w)-space*S)
        for c,l in zip(s,w):
            d.text((round(x),round(y*S)),c,font=f,fill=col,anchor='ls',stroke_width=bold)
            x+=l
    def put(a,x,y,w=None,h=None):
        m=Image.fromarray(a)
        if w:m=m.resize((int(w*S),int(h*S)),Image.Resampling.LANCZOS)
        im.paste(m,(int(x*S),int(y*S)))
    def boss(x,y):
        for r in [24,20,4]:
            d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),outline=paper,width=2)
        for i in range(12):
            x1,y1=np.array([np.sin(i*np.pi/6),np.cos(i*np.pi/6)])*S
            d.line((x*S+x1*20,y*S+y1*20,x*S+x1*15,y*S+y1*15),fill=paper,width=3)
    rect(0,0,1600,90,ink)
    boss(53,45)
    txt(103,59,'THE LEANER',39,cream,3.6,0,1)
    rect(461,29,1,32,muted)
    txt(489,51,'MOTION STUDIES',17,peach,3)
    txt(1566,51,'10 ACTIONS     /     25 JOINTS     /     30 FPS     /     UNLIT',15,cream,1.35,1)
    a=np.load('tmp/plates.npz')
    rect(0,90,1600,525,ash)
    x=0
    for j,(title,w) in enumerate([('FRONT',346),('RIGHT',278),('BACK',350),('THREE QUARTERS',332)]):
        put(a['v'+str(j)],x,94)
        txt(x+w/2,594,title,14,ink,2.8,.5)
        x+=w
    rect(1306,90,294,525,stone)
    txt(1453,128,'GAME VIEW',14,cream,2.6,.5)
    put(a['game'],1318,138)
    txt(1453,377,'OVER THE HERO',13,cream,1.65,.5)
    rect(1340,400,226,1,(98,104,104))
    put(a['far'],1318,406)
    txt(1453,594,'10 m',14,cream,1.7,.5)
    rect(0,615,1600,44,ink)
    txt(28,644,'HELD WARNINGS',16,cream,2.6)
    txt(1571,644,'FRONT   /   PROFILE',14,cream,2.1,1)
    rect(0,659,1600,355,cream)
    for j,(name,tm) in enumerate([('lean','0.55 - 1.00 s'),('press','0.22 - 0.48 s'),('turn','0.28 - 0.55 s')]):
        cx=(j+.5)*1600/3
        if j:rect(cx-1600/6,684,1,302,line)
        for i in range(2):
            arr=a['warnings'][654*i:654*(i+1),j*588:(j+1)*588]
            put(arr,cx-254+254*i,671,254,282.5)
        txt(cx-12,988,name.upper(),17,ink,2.1,1,1)
        rect(cx,971,1,21,line)
        txt(cx+15,988,tm,16,rust,1.1)
    hits={'press':(.7,.9),'turn':(.62,.8),'lean':(1.1,2.7)}
    desc={'notice':'RESET BOTH FEET','lean':'9.0 m RUN','slump':'FROM LEAN  /  1.60 s','press':'0.8 m STEP','turn':'BACK SWEEP','hurt':'RECOIL','open':'KNEEL','killed':'FROM OPEN  /  THRUST 0.60 s','rise':'FROM KILLED','die':'TWO PUSHES'}
    for i,(name,n) in enumerate(lengths.items()):
        y=top+i*row
        rect(0,y,1600,39,ink)
        txt(26,y+26,f'{i+1:02}',15,peach,1.55)
        txt(75,y+27,name,21,cream,1.6,0,1)
        txt(212,y+26,desc[name],13,(213,210,199),1.65)
        if name in hits:
            l,r=hits[name]
            txt(1355,y+26,f'HIT   {l:.2f} - {r:.2f} s',14,peach,1.3,1)
        txt(1573,y+26,f'{n/30:.2f} s',16,cream,1.4,1)
        b=np.load('tmp/'+name+'.npz')['select']
        put(b,8,y+41,1584,164)
        def x(t):return 74+1452*t/(n/30)
        rect(74,y+208,1452,1,line)
        for k in range(12):rect(73+132*k,y+206,2,5,muted)
        if name in hits:
            rect(x(l),y+206,x(r)-x(l),5,rust)
            for t in [l,r]:rect(x(t),y+203,2,11,rust)
    rect(0,top+row*10,1600,49,ink)
    txt(28,top+row*10+30,'12 EVEN SAMPLES PER ACTION',14,cream,1.5)
    txt(1570,top+row*10+30,'2 988 TRIANGLES     /     1 024 x 1 024     /     1.80 m',14,cream,1.35,1)
    im=im.resize((1600,im.height//S),Image.Resampling.LANCZOS)
    im.save('out/sheet.png',compress_level=8)
    im.resize((1000,round(im.height*1000/1600)),Image.Resampling.LANCZOS).save('tmp/sheet.jpg',quality=94)
if __name__=='__main__':sheet()
