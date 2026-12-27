"""Print from GLB samples in sRGB. All motion panels are shot on a locked camera."""
from audit import *
from PIL import ImageFont,ImageDraw,Image
from functools import lru_cache
from pathlib import Path
from math import radians
from itertools import chain
from time import perf_counter
render=Renderer(export)
paper='#efede5';charcoal='#222923';sand='#dad7ca';warm='#b26847';light='#f7f5ef'
sage='#556258';olive='#bdc8ac'
@lru_cache(None)
def font(size,kind):
    return ImageFont.truetype({'serif':'Didot.ttc','sans':'Avenir.ttc','mono':'Menlo.ttc'}[kind],size)
def writing(canvas,x,y,s,size=16,color=charcoal,kind='sans',track=0,align='left'):
    draw=ImageDraw.Draw(canvas)
    f=font(size,kind)
    ww=[f.getlength(ch)+track for ch in s]
    if align=='right':x-=sum(ww)-track
    if align=='center':x-=(sum(ww)-track)*.5
    for ch,w in zip(s,ww):
        draw.text((round(x),y),ch,font=f,fill=color,anchor='ls')
        x+=w
def put(canvas,p,box,angle,tilt,scale=None,center=None,dist=None,black=False,aa=4):
    x,y,w,h=box
    im=render.show(p,(w,h),angle,tilt,scale,center,aa=aa,distance=dist)
    if black:canvas.paste('#030403',(x,y,x+w,y+h),im.getchannel('A'))
    else:canvas.paste(im,(x,y),im)
def fixed(ps,w,h,angle,tilt,dist=None):
    R=rx(tilt)@rz(angle)
    p=np.concatenate(ps)@R.T
    m=(p.min(0)+p.max(0))/2
    for _ in range(3):
        dp=p-m
        if dist:dp=dp*dist/(dist+dp[:,1,None])
        m[[0,2]]+=.5*(dp.max(0)+dp.min(0))[[0,2]]
    s=min((w-9)/np.ptp(dp[:,0]),(h-8)/np.ptp(dp[:,2]))
    return s,R.T@m
def inspection(clips):
    # Twelve exact, evenly spaced samples in each view at the same magnification per shot.
    w,h=256,189
    for name,ps in clips.items():
        im=Image.new('RGB',(6*w,6*h),paper)
        for i,(angle,tilt,dist,title) in enumerate([(0,0,None,'FRONT'),(90,0,None,'SIDE'),(-7,27,6.7,'HERO')]):
            s,c=fixed(ps,w,h-19,angle,tilt,dist)
            if dist:
                # Hero at y=-2.50. The camera looks down from over their shoulder.
                c=v(0,0,.50)
                pts=(np.concatenate(ps)-c)@(rx(tilt)@rz(angle)).T
                xy=pts[:,[0,2]]*dist/(dist+pts[:,1,None])
                s=min((w-8)/2/np.max(abs(xy[:,0])),(h-24)/2/np.max(abs(xy[:,1])))
            for j,p in enumerate(ps):
                x=(j%6)*w;y=(2*i+j//6)*h
                bg=['#d9d6ca','#e6e2d8','#c3c6b9'][i]
                im.paste(bg,(x+1,y+1,x+w,y+h))
                put(im,p,(x+2,y+3,w-4,h-22),angle,tilt,s,c,dist,aa=3)
                writing(im,x+8,y+h-6,(title+'   '+name if j==0 else '%02d'%(j+1)),12,sage,'mono',.5)
        im.save('tmp/frames-'+name+'.png')
def book(clips):
    W=1600;top=1170;section=465
    im=Image.new('RGB',(W,top+len(clips)*section+28),paper)
    draw=ImageDraw.Draw(im)
    def block(x,y,w,h,cl):im.paste(cl,(x,y,x+w,y+h))
    def label(*a,**k):writing(im,*a,**k)
    def plate(p,*a,**k):put(im,p,*a,**k)
    def tag(cx,y,s,color=charcoal):label(cx,y,s,15,color,'sans',2.1,'center')
    block(0,0,W,142,charcoal)
    label(38,43,'CHARACTER MOTION     /     11 CLIPS',15,olive,'sans',2.6)
    label(34,111,'The Unsettled',68,light,'serif',.6)
    label(1558,69,'SW    /    30 FPS',20,light,'mono',1.45,'right')
    label(1558,108,'2 798 TRIANGLES    ·    1 024²    ·    SILT',15,olive,'sans',1.64,'right')
    block(0,142,1212,416,'#d8d5ca')
    p=export.pose()[0]
    for x,w,angle,title in [(159,306,0,'FRONT'),(429,200,90,'SIDE'),(690,310,180,'BACK'),(1013,328,-39,'THREE QUARTERS')]:
        plate(p,(x-w//2,157,w,351),angle,0,193)
        tag(x,536,title)
    block(1212,142,388,416,sage)
    label(1244,188,'GAME VIEW',15,light,'sans',2.5)
    label(1562,188,'6 M',15,olive,'mono',1,'right')
    block(1244,206,316,1,'#9da58f')
    plate(sample('hugs',22)[0],(1227,212,358,152),-7,27,109,v(0,0,.53),6.7,aa=5)
    plate(sample('notice',0)[0],(1227,361,358,129),-7,27,109,v(0,0,.33),6.7,aa=5)
    tag(1405,531,'UNLIT',light)
    block(0,558,W,54,'#313b34')
    label(31,594,'HUGS     /     THE HELD WARNING',19,light,'sans',2.5)
    label(1564,593,'0.62 – 0.94 S     /     ABOVE THE HERO',16,olive,'sans',1.75,'right')
    block(0,612,W,241,'#f3f1e8')
    for x,w,p,cap in [(123,204,export.pose()[0],'STANDING'),(400,314,clips['notice'][0],'LIES'),(713,263,clips['hugs'][2],'SITTING'),(1070,392,sample('hugs',22)[0],'HUGS   /   WARNING'),(1433,255,sample('hugs',46)[0],'RECOVERY')]:
        plate(p,(x-w//2,620,w,184),-7,27,103,dist=6.7,black=True)
        tag(x,829,cap,warm if x==1070 else sage)
    block(0,853,W,301,'#c5c8bb')
    block(549,853,523,301,'#afb6a6')
    for x,w,t,angle,el,s,tagline in [(275,540,22,2,4,236,'0.73     /     HOLD'),(810,502,32.6,43,9,197,'1.09     /     HIT'),(1334,514,47,69,13,227,'1.57     /     EMPTY')]:
        plate(sample('hugs',t)[0],(x-w//2,861,w,244),angle,el,s,aa=4)
        tag(x,1132,tagline)
    block(0,1154,W,16,charcoal)
    spec=[
    (151,21,'LISTEN'),
    (-10,23,'HIT   1.00 – 1.20 S      /      STEP   0.50 M'),
    (48,18,'TWO BREATHS      /      RELEASE   2.30 S'),
    (-38,27,'STONE TO BREAST   1.60 S'),
    (75,26,'SLEEP      /      LOOP'),
    (4,12,'LIFT   0.35 M'),
    (-26,8,'IMPACT'),
    (47,21,'ELBOW SUPPORT'),
    (-39,23,'BLADE   0.60 – 1.05 S'),
    (-22,12,'RETURN TO SITTING'),
    (9,16,'CHEEK TO HAND')]
    for i,(name,ps) in enumerate(clips.items()):
        angle,el,note=spec[i]
        y=top+i*section;dur=actions[name][1]/30
        block(0,y,W,62,charcoal)
        label(30,y+41,'%02d'%(i+1),18,olive,'mono',1)
        label(84,y+43,name,34,light,'serif',.6)
        label(1313,y+39,note,15,olive,'sans',1.7,'right')
        block(1349,y+17,1,29,'#737f6d')
        label(1564,y+40,'%.2f S'%dur,20,light,'mono',1.2,'right')
        h=201
        s,c=fixed(ps,261,167,angle,el)
        for j,p in enumerate(ps):
            w=round((j%6+1)*W/6)-round((j%6)*W/6)
            x=round((j%6)*W/6);y0=y+62+h*(j//6)
            bg=('#e5e2d8' if (j+j//6)%2==0 else '#dcdacd')
            block(x,y0,w,h,bg)
            plate(p,(x+2,y0+4,w-4,167),angle,el,s,c)
            time=j*dur/11
            label(x+13,y0+186,'%.2f'%time,12,sage,'mono',.4)
            if name=='hugs' and 1<=time<=1.2:
                block(x+10,y0+194,w-20,4,warm)
            if name=='hugs' and .62<=time<=.94:
                block(x+10,y0+194,w-20,4,sage)
        block(0,y+62+h,W,1,'#cecbbf')
    block(0,im.height-29,W,29,charcoal)
    im.save('out/sheet.png')
    im.resize((800,im.height//2),Image.Resampling.LANCZOS).save('tmp/contact.jpg',quality=95)
def notes(stats):
    Path('out/notes.md').write_text("""# The Unsettled · eleven motions

2,798 triangles · 1 connected shell, 0 loose pieces · Silt · 1,024 × 1,024 JPEG. The original mesh, UVs, weights, texture and inverse binds match byte for byte. The node hierarchy and rest transforms match the source. Only the eleven new clips are present.

## Playback checks

I replayed all {samples} keyed times, including every frame at 30 fps, the half-frame end of `hurt` and additional samples around contact. All 22 bones have linear rotation tracks. Only the hips translate. The root stays at the origin.

| Clip | Samples | Lowest vertex, mm | Slip, mm | Elbow bend, ° | Knee bend, ° | Crossings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{rows}

Slip is the largest horizontal displacement bound over a continuous plant, measured on rigid foot vertices while the sole is within 10 mm of the ground. A dash means no sustained plant. Both heels in `hugs` plant from 0.40 to 0.94 s. I added 0.50 m of forward travel at constant speed from 0.80 to 1.10 s. Residual slip was {slipL:.3f} mm left and {slipR:.3f} mm right. The feet lift clear for the rest of the step.

Bend is measured from straight. Knee and elbow poles guide the two-link IK. No bend plane reversed. The largest turn between consecutive samples in upper-limb coordinates was {turn:.1f}°. I checked non-adjacent triangles after welding the UV seams. The {mid} additional midpoints between keys also had zero crossings and a lowest vertex of {midfloor:.1f} mm.

All prescribed joins matched exactly in the replay. The `settled` loop had a seam error of {seam:.2f} mm in position and {vel:.2f} mm/s in velocity.

## Timing

The `hugs` warning spans {span:.2f} m between the centres of the two end rims at 0.62 s and {endspan:.2f} m at 0.94 s. The only outgoing blow lands from 1.00 to 1.20 s. Peak speeds use the centre of each skinned spade with game travel added. Depth is from the moving root.

| Spade | Fastest interval, s | Speed, m/s | Depth, m |
| --- | ---: | ---: | ---: |
{peaks}

`die` ends {die:.3f} m above ground. `again` raises the hips 0.35 m and reaches {air:.3f} m of clearance. The game supplies the sword, hero and stone. The stone centre is approximately 0.294 m forward and 0.046 m up from the chest pivot in its unposed axes.

## Art review

I checked twelve evenly spaced views per motion from the front, side and over the hero, then revisited the cross in black. The revisions cleared the knee paths, steadied the foot release and brought the cheek down to the spade.

The smallest gesture is a compromise. There are no separate fingers on the accepted rig, so a single slow roll of the spade edge stands in for the sleeping finger. It is subtle at game distance.
""".format(**stats))
if __name__=='__main__':
    stats=audit()
    clips={name:panel(name) for name in actions}
    inspection(clips)
    book(clips)
    notes(stats)
