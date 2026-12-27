"""Run python3 -B sheet.py after node blender.mjs make.py. Render the GLB itself."""
from raster import *
from motions import lengths
from player import output
from functools import lru_cache
pl=File(output)
W=1600
paper='#f2eee3';ink='#142427';dim='#53605e';light='#b1c4c0';gold='#efc581';rust='#9e492e'
night='#1c2c2f'; panels=('#4d6064','#506367')
pic=Image.new('RGB',(W,4600),paper)
def box(x,y,w,h,c):
    pic.paste(c,tuple(map(round,(x,y,x+w,y+h))))
@lru_cache(None)
def font(sz):return ImageFont.load_default(size=sz)
def label(x,y,msg,sz=15,c=ink,gap=1.,align='left',bold=False):
    scale=4
    f=font(sz*scale);l=[f.getlength(a)+gap*scale for a in msg]
    w=int((sum(l)-gap*scale)/scale+8)
    m=Image.new('L',(w*scale,sz*scale*2));dr=ImageDraw.Draw(m);a=4*scale
    for t,k in zip(l,msg):
        dr.text((round(a),int(sz*scale*1.33)),k,255,f,anchor='ls',stroke_width=max(1,sz//14) if bold else 0)
        a+=t
    m=m.resize((w,sz*2),Image.Resampling.LANCZOS)
    x-=(w/2 if align=='center' else w-4 if align=='right' else 4)
    pic.paste(c,(round(x),round(y-sz)),m)
def frames(n,t):
    return pl.sample(n,np.array(t)/30)[0]
def fig(v,x,y,w,h,s=0,a=0,e=0,ctr=(0,0,1.25),d=0,black=False,shift=(0,0),ss=3):
    p=render(pl,v,w,h,s,a,e,ctr,d,ss=ss,black=black,shift=shift)
    paste(pic,p,x,y)
def header():
    box(0,0,W,110,night)
    label(34,54,'The Hung-Out',52,paper,-.3,bold=True)
    label(1566,37,'MOTION SET     /     01 - 09',17,gold,2.8,'right',True)
    label(1566,73,'30 FPS      /      20 BONES      /      UNLIT',14,light,2,'right')
    y=110;h=402
    box(0,y,1010,h,'#46585d');box(1010,y,590,h,'#34464a')
    v=frames('notice',[0,18])[0]
    fig(frames('notice',[18])[0],0,y,464,h,836,12,-7,(0,0,2.288))
    box(465,y,1,h,'#647579')
    fig(frames('drop',[21])[0],487,y+7,500,h-62,0,26,-12)
    label(736,y+h-28,'DROP    /    FULL SAIL',14,paper,1.9,'center')
    for x,w,a,name in [(1023,158,0,'FRONT'),(1181,98,90,'SIDE'),(1279,149,180,'BACK'),(1428,162,45,'3/4')]:
        fig(v,x,y+10,w,342,134,a,0,(0,0,1.29))
        label(x+w*.5,y+h-28,name,14,paper,1.8,'center')
    return y+h
def silhouettes(y):
    h=378
    label(32,y+37,'Warnings',30,ink,.4,bold=True)
    label(33,y+81,'6 m camera',17,dim,.75)
    label(33,y+108,'Above the shoulder',17,dim,.75)
    box(33,y+148,188,1,'#bbb7aa')
    label(33,y+184,'Line height',15,dim,.75)
    label(33,y+219,'2.30 m',26,ink,.7)
    label(33,y+290,'HELD POSES',13,dim,2.5)
    for i,(n,t,x) in enumerate((('notice',0,458),('drop',20,917),('slap',13,1370))):
        yline=round(y+(h-49)/2+123*project(np.array([[0.,0.,2.30]]),7,14,(0,0,1.28),6)[0,1])
        box(x-180,yline,360,1,'#d6d2c8')
        fig(frames(n,[t])[0],x-218,y,436,h-49,123,7,14,(0,0,1.28),6,True)
        label(x,y+h-28,['hangs','drop','slap'][i],18,rust,1,'center',True)
    return y+h
# Duration, camera track and crop chosen per strip. All 12 exposures include
# both endpoints. The close views keep the eye and hand beats legible.
rows=[
('notice',146,34,-6,(0,0,2.247),272,'Face turn','25 degrees'),
('drop',175,-9,8,(0,0,1.25),0,'HIT   0.90 - 1.05 s','Hold   0.55 - 0.80 s'),
('drop-hold',230,16,9,(0,-.19,1.768),0,'Squeeze   0.55 s','drop   1.00 - 1.70 s'),
('slap',234,-12,-5,(0,0,1.27),0,'HIT   0.65 - 0.78 s','Hold   0.32 - 0.54 s'),
('hurt',238,-54,1,(0,0,1.27),0,'Upward ripple',''),
('open',246,20,-4,(.22,0,1.25),0,'One peg',''),
('killed',244,-53,6,(.2,0,1.22),0,'Thrust   0.60 s','Release   1.05 s'),
('rise',238,22,5,(.18,0,1.25),0,'Return to hangs',''),
('die',178,-32,47,(.1,-.08,1.07),0,'On the ground   3.40 s','')]
def strips(y):
    for i,(n,h,a,e,mid,scale,cue,other) in enumerate(rows):
        duration=lengths[n]/30
        box(0,y,W,51,night)
        label(24,y+24,'%02d'%(i+1),16,gold,2,bold=True)
        label(82,y+23,n,25,paper,.65,bold=True)
        label(288,y+24,'%.2f s'%duration,17,light,1.2)
        label(1570,y+24,cue,17,gold if n in ('drop','slap') else paper,.9,'right')
        if other:label(1250,y+24,other,16,light,.65,'right')
        y+=51
        ts=np.linspace(0,lengths[n],12)
        V=frames(n,ts)
        P=project(V,a,e,mid)
        mn=P[:,:,:2].min((0,1));mx=P[:,:,:2].max((0,1))
        if n=='drop-hold':mn[1]=-.74;mx[1]=.74
        if n=='die':
            track=P[:,:,0].mean(1)*.82
            limits=P[:,:,0]-track[:,None]
            mn[0]=limits.min()
            mx[0]=limits.max()
        if scale:
            sh=(0,0)
        else:
            scale=min(123/(mx[0]-mn[0]),(h-15)/(mx[1]-mn[1]))
            sh=-scale*(mx+mn)/2
        for k,v in enumerate(V):
            x=round(k*W/12);w=round((k+1)*W/12)-x
            box(x,y,w,h,panels[k%2])
            fig(v,x,y,w,h,scale,a,e,mid,shift=sh-[track[k]*scale,0] if n=='die' else sh,ss=4)
        y+=h
    return y
def details(y):
    h=300;w=320
    box(0,y,W,63,paper)
    label(26,y+30,'Contact',25,ink,.4,bold=True)
    label(1570,y+32,'SAMPLED AT THE STRIKE AND RELEASE',14,dim,1.9,'right')
    y+=63
    for i,(n,t,a,e,tag) in enumerate([('drop',27.25,36,12,'Descent'),('drop-hold',16.5,28,18,'Wrap'),
            ('slap',21.4,61,21,'Lash'),('killed',18,52,0,'Thrust'),('die',110,165,64,'Fold')]):
        v=frames(n,[t])[0]
        x=w*i;box(x,y,w,h,panels[i%2])
        if i in (1,2,3):
            center,scale=[None,((0,-.2,1.78),177),((-.03,-.29,1.85),188),((.34,0,1.79),165)][i]
            fig(v,x,y,w,h,scale,a,e,center)
        else:fig(v,x+8,y+8,w-16,h-16,0,a,e)
        box(x,y+h,w,46,night)
        label(x+14,y+h+22,tag,16,paper,1)
        label(x+w-14,y+h+22,'%.3f s'%(t/30),14,gold,1,'right')
    y+=h+46
    box(0,y,W,7,rust)
    return y+7
if __name__=='__main__':
    from report import write
    write()
    h=details(strips(silhouettes(header())))
    pic=pic.crop((0,0,W,h))
    pic.save('out/sheet.png')
    print(pic.size)
    pic.resize((940,round(h*940/1600)),Image.Resampling.LANCZOS).save('tmp/sheet-check.png')
