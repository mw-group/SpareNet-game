"""Run with python3 sheet.py. Contact sheet and measurements only use exported GLBs."""
from proof import *
from check import audit,metrics,names
import setting
ink=(51,44,39); muted=(145,129,112)
back=(232,225,211);farback=(218,210,196)
def rule(x,y,w,col,th=1):
    draw.rectangle([x,y,x+w-1,y+th-1],fill=col)
def title(x,y,w,label,size=21):
    f=ImageFont.load_default(size=size)
    width=sum(f.getlength(c)+1.55 for c in label)
    xx=x+(w-width)*.5
    rule(x+32,y,int(xx-x-50),muted)
    rule(int(xx+width)+18,y,int(xx-x-50),muted)
    for c in label:
        draw.text((round(xx),y-2),c,anchor='lm',font=f,fill=ink,stroke_width=0)
        xx+=f.getlength(c)+1.55
def panel(k,x,y,w,h,angles,far=False,gap=0):
    name=names[k]+('-far' if far else '')
    bg=farback if far else back
    tileheight=h-(60 if far else 68)
    span=w//2
    scene=load(name)
    for i,(a,b) in enumerate(angles):
        im=render(scene,span-gap,tileheight,a,b,bg=bg,ss=3,pad=.901)
        sheet.paste(im,(x+i*span+gap//2,y+8))
    title(x,y+h-34,w,name,19 if far else 22)
def document():
    global sheet,draw
    sheet=Image.new('RGB',(1600,4082),back)
    draw=ImageDraw.Draw(sheet)
    for j,func in enumerate([setting.outside,setting.tower]):
        stage,camera=func()
        sheet.paste(render(stage,1600,900,bg=setting.paper,cam=camera,ss=2),(0,905*j))
        rule(0,900+905*j,1600,ink,5)
    start=1810
    panel(0,0,start,800,705,[(34,16),(-127,21)])
    panel(3,800,start,800,302,[(36,16),(-129,22)])
    panel(4,800,start+302,800,403,[(23,23),(-135,28)])
    panel(1,0,start+705,800,523,[(-32,21),(121,15)])
    panel(2,800,start+705,800,523,[(31,19),(-120,22)])
    start+=1228
    draw.rectangle((0,start,1599,4081),fill=farback)
    rule(0,start,1600,(83,73,64),3)
    panel(0,0,start+3,800,589,[(34,16),(-127,21)],True,38)
    panel(3,800,start+3,800,258,[(36,16),(-129,22)],True,34)
    panel(4,800,start+261,800,331,[(23,23),(-135,28)],True,34)
    panel(1,0,start+592,800,452,[(-32,21),(121,15)],True,30)
    panel(2,800,start+592,800,452,[(31,19),(-120,22)],True,30)
    sheet.save('out/sheet.png')
    sheet.resize((960,2449),Image.Resampling.LANCZOS).save('tmp/layout.png')
def distance():
    contact=Image.new('RGB',(1600,490),back)
    for i,k in enumerate(names):
        for n in (k,k+'-far'):load(n)
        mid=np.array([p for p,t in load(k)])
        mid=(mid.max((0,1))+mid.min((0,1)))*.5
        for j,(a,b) in enumerate([(0,0),(35,14),(90,0)]):
            for l,n in enumerate((k,k+'-far')):
                eye=mid+45*view(a,b)[2]
                camera=(eye,mid,1663/150)
                im=render(load(n),150,150,bg=back,ss=4,cam=camera)
                contact.paste(im,(i*320+l*150+10,150*j))
    contact.save('tmp/45m.png')
if __name__=='__main__':
    for k in names:
        assert audit(k)==audit(k+'-far')
    document()
    distance()
    from report import notes
    notes()
