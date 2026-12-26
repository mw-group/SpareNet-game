"""Orthographic unlit contact sheet. Each pixel is sampled from the original atlas."""
from pictures import *
from functools import lru_cache
@lru_cache(None)
def font(sz):return ImageFont.load_default(size=sz)
def sheet(gl):
    ink=(24,34,43);panel=(32,45,55);line=(59,77,87);ivory=(246,240,220);muted=(158,181,188);gold=(241,180,104)
    W=1600;H=165;start=484
    art=Image.new('RGB',(W,start+24*H+45),ink)
    D=ImageDraw.Draw(art)
    def label(x,y,s,size,col=ivory,anchor='lm',bold=False):
        D.text((x,y),s,fill=col,font=font(size),anchor=anchor,stroke_width=int(bold),stroke_fill=col)
    def rule(y,c=line):D.line((24,y,W-24,y),fill=c)
    label(29,43,'GREAT SWORD',41,ivory,bold=True)
    label(384,45,'MOTION STUDY     /     20 ACTIONS     /     30 FPS',16,muted)
    st=[(steel@lean(30).T@yaw(90).T,faces,[],np.empty(0,'B'),colors)]
    art.paste(draw(304,47,st,camera(0),152,.57,0,base=ink,ss=4),(1266,17))
    label(1241,43,'1.86 m',17,gold,'rm')
    rule(82)
    f=gl.pose('great-ready',0)
    setup=things(f)
    for i,(a,name) in enumerate([(180,'FRONT'),(-90,'RIGHT'),(0,'BACK'),(-44,'REAR  3/4')]):
        cam=camera(a,3.5);x0=24+i*388;w=388;h=340
        lo,hi=bounds(setup,cam);sc=min(184,(w-27)/(hi[0]-lo[0]),(h-18)/(hi[1]-lo[1]))
        art.paste(draw(w,h,setup,cam,sc,(lo[0]+hi[0])*.5,(h*.5-10)/sc-hi[1],base=ink,ss=4),(x0,95))
        D.line((x0+17,430,x0+w-17,430),fill=line)
        label(x0+w//2,452,name,15,muted,'mm')
    row=0
    for j,n in enumerate(names):
        T=dur[n];ts=np.linspace(0,T,12)
        frames=[things(gl.pose('great-'+n,t)) for t in ts]
        for side in (['SIDE','BACK'] if j<4 else ['SIDE']):
            top=start+row*H;row+=1
            cam=camera(-90 if side=='SIDE' else 0,4.5 if side=='SIDE' else 6)
            D.rectangle((0,top,1599,top+H-1),fill=panel)
            D.rectangle((0,top,1599,top+33),fill=ink)
            rule(top)
            label(25,top+17,'%02d'%(j+1),15,gold)
            label(68,top+17,'great-'+n,19)
            label(287,top+17,side,14,muted)
            label(383,top+17,f'{T:.2f} s',15,muted)
            if n in hits:
                a,b=hits[n]
                info=f'HIT   {a:.2f} - {b:.2f} s' if a!=b else f'CONTACT   {a:.2f} s'
                label(1573,top+17,info,15,gold,'rm')
                left,right=522,1312
                D.line((left,top+17,right,top+17),line,2)
                D.line((left+(right-left)*a/T,top+17,left+(right-left)*b/T+3,top+17),gold,4)
            else:label(1573,top+17,'LOOP' if n!='toss' else 'RELEASE   0.30 s',15,muted,'rm')
            dims=[bounds(q,cam) for q in frames]
            w=130;h=124
            fits=[min((w-10)/(hi[0]-lo[0]),(h-8)/(hi[1]-lo[1])) for lo,hi in dims]
            for i,(shot,(lo,hi),fit0) in enumerate(zip(frames,dims,fits)):
                x=20+w*i
                # suppress changes in scale across an arc while keeping each point in shot
                s=min(min(fits)*1.44,fit0,69)
                mid=(lo[0]+hi[0])*.5
                cy=(h*.5-6)/s-hi[1]
                im=draw(w,h,shot,cam,s,mid,cy,base=panel,ss=5)
                art.paste(im,(x,top+35))
                if i:D.line((x,top+51,x,top+148),fill=(41,57,67))
                D.line((x+6,top+155,x+w-6,top+155),fill=line)
    label(25,art.height-22,'TWELVE EVEN SAMPLES PER STRIP',14,muted)
    label(1576,art.height-22,'PROXY WEAPON    /    PREVIEW ONLY',14,gold,'rm')
    art.save('out/sheet.png',compress_level=6)
if __name__=='__main__':sheet(File('out/sw-moves-great.glb'))
