"""Typography and measurement marks over the transparent Workbench print."""
from PIL import Image,ImageFont,ImageDraw
import json,os
from motions import info
from functools import lru_cache
@lru_cache(None)
def font(name,size):
    return ImageFont.truetype({'bold':'Avenir Next.ttc','body':'Arial.ttf','mono':'Menlo.ttc','display':'DIN Alternate Bold.ttf'}[name],size*2)
def draw_sheet():
    data=json.load(open('tmp/layout.json'))
    base='#151e29';ink='#f0ece3';grey='#a4b4bf';brass='#ebb66e';rule='#3d4e5b';dark='#1c2733';sea='#84bbb7'
    w,h=data['width'],data['height']
    bg=Image.new('RGBA',(w*2,h*2),base)
    g=ImageDraw.Draw(bg)
    def txt(x,y,t,sz=15,color=grey,face='mono',anchor='lm'):
        g.text((round(2*x),round(2*y)),t,fill=color,font=font(face,sz),anchor=anchor)
    def ln(x,y,a,b,col=rule,size=1):
        g.line((round(2*x),round(2*y),round(2*a),round(2*b)),col,width=max(1,round(size*2)))
    def rect(x,y,a,b,c):
        g.rectangle(tuple(round(2*u) for u in (x,y,a,b)),fill=c)
    def spot(x,y,c,r):
        g.ellipse(tuple(round(2*u) for u in (x-r,y-r,x+r,y+r)),fill=c)
    # Masthead with a ten-centimetre scale
    txt(45,69,'THE RULE',66,ink,'display')
    ln(347,41,347,98,rule)
    txt(376,54,'ONE-HANDED STAFF',19,brass,'bold')
    txt(377,86,'SIX ATTACKS   /   30 FPS   /   ROOT FIXED',15)
    txt(1264,26,'2.60 m',16,brass,'mono','mm')
    ln(973,95,1555,95)
    for i in range(27):
        x=973+582*i/26
        ln(x,95,x,95+(13 if i%5==1 else 6),brass if i==6 else grey)
    ln(48,132,1552,132)
    rect(48,147,1552,467,dark)
    for x in (318,828,1104):ln(x,160,x,454,'#30404e')
    for x,end,label in [(48,318,'FRONT'),(318,828,'PROFILE'),(828,1104,'BACK'),(1104,1552,'REAR  3/4')]:
        ln(x+16,420,end-16,420,rule)
        txt((x+end)/2,445,label,14,grey,'mono','mm')
    txt(69,169,'01  /  GUARD',13,sea)
    for count,p in enumerate(data['panels']):
        name=p['name'];n=name[5:]
        length,a,b,step,start,end,contact=info[n]
        top,y,h2=p['top'],p['y'],p['h']
        bottom=top+2*h2
        ln(48,y,1552,y,rule)
        txt(48,y+32,f'{count+1:02}',22,brass,'display')
        txt(99,y+32,name,31,ink,'bold')
        txt(489,y+34,f'{length:0.2f} s',18,grey,'mono','rm')
        txt(520,y+34,'PROFILE   /   12 SAMPLES',15,grey)
        txt(975,y+34,f'HIT   {a:.2f} – {b:.2f} s',16,brass)
        if step:
            txt(1551,y+34,f'STEP   {step:.1f} m    {start:.2f} – {end:.2f} s',16,sea,'mono','rm')
        else:txt(1551,y+34,'NO STEP',16,sea,'mono','rm')
        rect(48,top,496,bottom,'#233240')
        u,v,s=p['feature']
        ln(65,v,479,v,'#4b6170')
        txt(65,top+19,'CONTACT',14,brass)
        txt(478,top+19,f'{contact:.2f} s',15,ink,'mono','rm')
        x0,y0=p['point']
        txt(65,bottom-17,'TIP  /  FORWARD',13,grey)
        txt(478,bottom-17,f'{x0:.2f} m',16,ink,'mono','rm')
        for j,(x1,y1,sc) in enumerate(p['grid']):
            x=520+172*(j%6);y2=top+h2*(j//6)
            t=p['times'][j]
            hit=a<=t<=b
            rect(x,y2,x+169,y2+h2-3,'#363539' if hit else dark)
            ln(x+7,y1,x+162,y1,'#465868')
            if hit:ln(x,y2,x+169,y2,brass,2)
            txt(x+9,y2+13,f'{j+1:02}',11,brass if hit else '#8297a7')
            txt(x+158,y1+9,f'{t:.2f}',11,brass if hit else grey,'mono','rm')
        # Overhead, paired with the sequence above in the same order
        for j,(x1,y1,sc) in enumerate(p['plan']):
            x=48+j*125.33
            rect(x,bottom+20,x+123,bottom+80,'#202c37')
            ln(x+7,y1,x+116,y1,'#465563',.5)
        ln(48,bottom+10,1552,bottom+10,'#293b49')
    ln(48,h-74,1552,h-74)
    txt(48,h-39,'PROFILE   01–06  /  07–12',15,grey)
    txt(547,h-39,'LOWER STRIP   OVERHEAD  01–12',15,grey)
    txt(1552,h-39,'AMBER   ACTIVE HIT WINDOW',15,brass,'mono','rm')
    plate=Image.open('tmp/plate.png').convert('RGBA')
    bg.alpha_composite(plate)
    for p in data['panels']:
        u,v,s=p['feature'];x,y=p['point']
        u+=x*s;v+=y*s
        g.ellipse(((u-7)*2,(v-7)*2,(u+7)*2,(v+7)*2),outline=brass,width=2)
        spot(u,v,brass,2.5)
    bg.convert('RGB').resize((w,h),Image.Resampling.LANCZOS).save('out/sheet.png')
if __name__=='__main__':draw_sheet()
