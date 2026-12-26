"""Contact sheet. All six pieces are read from out/, not the pattern files."""
from exhibit import *
import time
def sheet():
    W,H=1600,3914
    out=Image.new('RGB',(W,H),PAPER)
    draw=ImageDraw.Draw(out)
    fine=(163,150,134)
    soft=(103,83,64)
    dark=(51,43,37)
    @lru_cache(None)
    def font(size,family):
        try:return ImageFont.truetype(family+'.ttf',size)
        except OSError:return ImageFont.load_default(size=size)
    def label(x,y,msg,size=20,col=dark,align='mm',family='Arial',track=0):
        face=font(size,family)
        if track:
            width=sum(draw.textlength(c,font=face) for c in msg)+track*(len(msg)-1)
            if align[0]=='m':x-=width/2
            if align[0]=='r':x-=width
            for c in msg:
                draw.text((round(x),y),c,font=face,fill=col,anchor='lm')
                x+=draw.textlength(c,font=face)+track
        else:draw.text((x,y),msg,font=face,fill=col,anchor=align)
    def line(y,x0=32,x1=1568):
        draw.line((x0,y,x1,y),fill=fine)
    def tab(y,title,left,right):
        draw.rectangle((0,y,1600,y+55),fill=(218,209,195))
        label(36,y+27,title,18,dark,'lm',track=3)
        label(1023,y+27,left,16,soft,'rm',track=2)
        label(1558,y+27,right,16,soft,'rm',track=2)
    def panel(items,rect,cam,tgt,**kw):
        x,y,w,h=rect
        out.paste(view(items,(w,h),cam,tgt,**kw),(x,y))
    label(36,47,"THE WEIGHING GATE",17,soft,'lm',track=3)
    label(800,45,"Stone slate eaves",45,dark,family='Georgia')
    label(1563,47,"8 m  ×  5 m     /     28°",18,soft,'rm',track=1)
    line(92)
    t=time.monotonic()
    built=shed()
    old=shed(board=True)
    eye=(6.64,-12.86,1.66)
    target=(0,1.29,3.06)
    panel(built,(12,104,1046,651),eye,target,margin=.976)
    label(534,763,'From the yard     /     1.8 m figure     /     0.2 m sag at centre',20,track=1)
    draw.line((1064,118,1064,778),fill=fine)
    panel(old,(1070,99,522,310),eye,target,margin=.952)
    label(1331,413,'Original board',19,track=1)
    line(442,1090,1568)
    aim=V([0,2.2,2.63])
    panel(built,(1077,450,508,291),aim+25*unit(V([-9,-16,18])),aim,margin=.956)
    label(1331,763,'High ground     /     25 m',19,track=1)
    line(797)
    print('Yard and high ground',round(time.monotonic()-t,1),flush=True)
    panel(built,(14,811,792,477),(-2.31,-.56,1.1),(-3.23,.19,3.23),focus=413)
    panel(shed(outline=True),(818,811,767,477),(-2.35,-11.768,1.25),(0,1.45,3.1),ink=True,background=(255,255,255),margin=.923)
    label(410,1317,'Beneath the eave',20,track=1)
    label(1200,1317,'Yard silhouette     /     12 m',20,track=1)
    line(1345)
    panel(built,(0,1362,1600,424),(-.45,-3.25,5.66),(.08,-.24,3.37),focus=1075)
    label(800,1815,'Split edges and exposed battens     /     A and B joined at the centre post',19,track=1)
    # From directly beneath, the shape of the yard edge is unobscured by the frame.
    pair=[change(asset('edge-'+letter),lambda p:pitch(p+[dx,0,0])) for letter,dx in [('a',-2),('b',2)]]
    panel(pair,(0,1840,1600,212),(0,-.014,0),(0,0,3.55),ortho=True,ink=True,background=(255,255,255),margin=.952)
    print('Eave details',round(time.monotonic()-t,1),flush=True)
    tab(2074,'INDIVIDUAL PARTS','NEAR','FAR')
    for j,id in enumerate(['edge-a','edge-b']):
        y=2130+j*490
        for far in (False,True):
            short=id+('-far' if far else '')
            obj=asset(short)
            x,w=(1069,520) if far else (10,1045)
            mid=x+w//2
            label(mid,y+32,'sw-roof-'+short,22 if not far else 20,track=1)
            line(y+35,x+23,mid-145)
            line(y+35,mid+145,x+w-23)
            panel([obj],(x,y+49,w,215),(.215,-3.6,4.28),(0,-.17,0),ortho=True,margin=.956)
            panel([obj],(x,y+267,w,210),(-.41,-4.56,-2.76),(0,-.17,0),ortho=True,margin=.965)
        line(y+488)
    draw.line((1065,2130,1065,3590),fill=fine)
    print('Individual eaves',round(time.monotonic()-t,1),flush=True)
    for far in (False,True):
        short='hang'+('-far' if far else '')
        obj=asset(short)
        x,w=(1070,519) if far else (12,1046)
        mid=x+w//2
        label(mid,3149,'sw-roof-'+short,21,track=1)
        line(3151,x+22,mid-144)
        line(3151,mid+144,x+w-22)
        for i,loc in enumerate([(.34,-3.9,.49),(-1.7,4.4,-2.33)]):
            panel([obj],(x+i*(w//2),3179,w//2,382),loc,(0,0,-.59),margin=.97 if not far else .858)
    line(3585)
    label(47,3678,'45 m',33,dark,'lm','Georgia')
    label(48,3722,'LOD COMPARISON',15,soft,'lm',track=2)
    tgt=V([0,1.72,3.19])
    for i,house in enumerate((built,shed(far=True))):
        x=389+617*i
        panel(house,(x,3595,480,209),tgt+45*unit(V([4,-16,1.82])),tgt,focus=1125,ss=2)
        label(x+240,3820,['Near','Far'][i],18,track=1)
    line(3850)
    label(37,3880,"GATE.JPG    /    1024 × 1024",16,soft,'lm',track=2)
    label(1563,3880,"UNLIT    /    6 GLB FILES",16,soft,'rm',track=2)
    out.save('out/sheet.png')
    print('Finished sheet',round(time.monotonic()-t,1),flush=True)
if __name__=='__main__':sheet()
