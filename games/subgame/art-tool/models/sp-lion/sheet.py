from PIL import Image,ImageFont,ImageDraw
import numpy as np
import math
rng=np.random.default_rng(89)
S=2
W=1600;H=1660
y,x=np.mgrid[:H,:W]
bg=np.zeros((H,W,3))+[255,239,217]
for row,b in enumerate([594,1100,1586]):
    f=np.exp(-((y-b)/166)**2)
    bg+=(f[:,:,None]*[-8,-21,-6])
    f=np.exp(-((y-b)/59)**2)
    bg+=(f[:,:,None]*[-6,-10,4])
    for col in range(4):
        xc=230+380*col
        if row==0:xc+=[20,-26,-20,-12][col]
        if row==1:xc+=[0,-7,10,-14][col]
        if row==2:xc+=[-15,22,0,25][col]
        jump=1 if row==0 or (row,col) in [(1,0),(2,3)] else .53
        bg-=np.exp(-((y-b)/18)**2-((x-xc)/128)**2)[:,:,None]*[47*jump,60*jump,32*jump]
        bg-=np.exp(-((y-b)/8)**2-((x-xc)/92)**2)[:,:,None]*[30*jump,40*jump,21*jump]
bg+=rng.normal(0,1.5,(H,W,1))
board=Image.fromarray(np.clip(bg,0,255).astype('uint8')).resize((W*S,H*S),Image.Resampling.BICUBIC)
d=ImageDraw.Draw(board)
ochre='#df772a'; spruce='#104957';plum='#74566a';tomato='#ca3933'
def line(points,color,thick=1):d.line([(round(x*2),round(y*2)) for x,y in points],fill=color,width=round(thick*2))
def label(x,y,text,size,color,anchor='mm',stroke=.28):
    font=ImageFont.load_default(size*2)
    d.text((2*x,2*y),text,fill=color,font=font,stroke_width=round(stroke*2),stroke_fill=color,anchor=anchor)
def star(x,y,r,c):
    line([(x,y-r),(x,y+r)],c,1.2);line([(x-r*.64,y),(x+r*.64,y)],c,1.2)
    d.ellipse([x*2-3,y*2-3,x*2+3,y*2+3],fill=c)
def snowflake(x,y,r,c):
    for i in range(6):
        t=math.pi*i/3+math.pi/6
        def pt(a,b=0):return (x+r*(a*math.cos(t)-b*math.sin(t)),y+r*(a*math.sin(t)+b*math.cos(t)))
        line([pt(0),pt(1)],c,2.9);line([pt(.85,-.2),pt(.59),pt(.85,.2)],c,2.9)
for i in range(245):
    a=float(rng.uniform(10,W-10));b=float(rng.uniform(104,H-90))
    if min(abs(b-yy) for yy in (637,1140,1626))<13:continue
    if i%5==0:star(a,b,rng.uniform(4,12),'#fffdfa')
    else:
        r=float(rng.uniform(2,6));d.ellipse((a*2-r,b*2-r,a*2+r,b*2+r),fill='#fffdfa')
snowflake(60,53,27,tomato)
label(106,53,'Snowball Fight',54,spruce,'lm',1.25)
label(1552,40,'SUNRUFF    /    LION',31,spruce,'rm',1)
label(1552,75,'21 MOTIONS      /      30 FPS      /      UNLIT',16,plum,'rm',.45)
for j,labels in enumerate([['FRONT','SIDE','BACK','THREE-QUARTER'],['knead','throw','fall-back','fall-front'],['dizzy','run','glad','sad']]):
    b=[594,1100,1586][j]
    h=[990,824,824][j]
    w=[800,786,786][j]
    src=Image.open('tmp/'+('studio' if j==0 else 'playback')+'.png').convert('RGBA')
    for k,title in enumerate(labels):
        yc=h*max(0,j-1)
        a=src.crop((w*k,yc,w*(k+1),yc+h))
        bounds=a.getbbox()
        if (bounds[2]-bounds[0])>725:
            a=a.resize((720,int(a.height*720/a.width)),Image.Resampling.LANCZOS)
            bounds=a.getbbox()
        ww=a.width
        baseline=b-3
        jump=[[0,0,0,0],[0,8,20,29],[0,14,23,0]][j][k]
        board.paste(a,(k*760+60+(800-ww)//2,2*(baseline-jump)-bounds[3]),a)
        if not j:label(230+380*k,b+39,title,18,plum,stroke=.52)
        else:label(230+380*k,b+32,title,27,spruce,stroke=.64)
    if j<2:
        for i in range(39,1560,17):line([(i,b+75),(i+9,b+75)],'#d8b9a7',1.8)
board.resize((W,H),Image.Resampling.LANCZOS).save('out/sheet.png')
