"""Unlit GLB frames in a contact sheet, plus the three large inspection sets."""
from render import *
from runtime import *
from functools import lru_cache
ink='#202d2c'
teal='#13645e'
rust='#a03920'
gold='#e2af60'
paper='#f4f1e8'
tint='#e8e6dc'
faint='#c6c5b9'
smoke='#555f5c'
@lru_cache(None)
def font(pt):return ImageFont.load_default(pt)
def textline(d,x,y,s,size,col=ink,anchor='lm',weight=0):
    d.text((x,y),s,fill=col,anchor=anchor,font=font(size),stroke_width=weight,stroke_fill=col)
def header(d,y,s,n):
    d.rectangle((0,y,1600,y+46),fill=ink)
    textline(d,34,y+23,s,19,paper,weight=0)
    textline(d,1566,y+23,n,15,gold,'rm')
def series(n,angle,wh,frames=None,aa=3,turn=False):
    if frames is None:frames=np.linspace(0,clips[n],12)
    w,h=wh
    clips3=list(player(n,frames))
    angles=[angle]*len(frames)
    if turn:
        if n=='weigh':angles=[180]*len(frames)
        if n=='notice':angles=[-180+60*sum(ramp(a,b,t) for a,b in [(15,27),(27,39),(39,51)]) for t in frames]
    # A common lens and a common framing for the entire strip. Fit against
    # projected bounds, preserving planted contacts across all twelve images.
    if isinstance(angle,tuple):
        c=(0,-.48,2.18 if n!='bellyfall' else 3.24)
    else:c=(0,-.5,0)
    def bounds(p,a):
        q=proj(p,w,h,angle=a,centre=c,span=h)
        xy=q[:,:2]-v(w/2,h/2)
        return np.array([xy.min(0),xy.max(0)])
    b=np.array([bounds(p,a) for (p,m),a in zip(clips3,angles)])
    lo=b[:,0].min(0);hi=b[:,1].max(0)
    scale=min((w-8)/(hi[0]-lo[0]),(h-7)/(hi[1]-lo[1]))
    off=-scale*(hi+lo)/2
    if type(angle)!=tuple:off[1]=h/2-4-scale*hi[1]
    out=[]
    for (p,m),a in zip(clips3,angles):
        ww,hh=int(w+2*abs(off[0])+6),int(h+2*abs(off[1])+6)
        tile=render(p,m,ww,hh,aa,angle=a,centre=c,span=hh/scale)
        x=round((ww-w)/2-off[0]);y=round((hh-h)/2-off[1])
        out.append(tile.crop((x,y,x+w,y+h)))
    return out
def make_sheet():
    y0=804;rh=165
    im=Image.new('RGB',(1600,y0+rh*15+12),paper)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,1600,108),fill=ink)
    # Pendant motif from the chest.
    d.line((40,42,75,35,110,42),fill=gold,width=4)
    d.line((75,20,75,36),fill=gold,width=3)
    d.ellipse((71,31,79,39),fill=gold)
    for x in [44,106]:
        d.line((x-15,68,x,41,x+15,68),fill=gold,width=2)
        d.chord((x-18,56,x+18,80),0,180,fill=gold)
    textline(d,144,54,'Swallower of Weights',52,paper,weight=1)
    textline(d,1562,37,'01    /    HEAVY',23,gold,'rm')
    textline(d,1562,74,'15 MOTIONS     /     30 FPS     /     4.20 m',17,paper,'rm')
    item=[('FRONT','idle',0,0,342),('PROFILE','idle',0,90,267),('BACK','idle',0,180,324),
          ('THREE QUARTERS','weigh',15,-32,339),('GAME VIEW','idle',0,(.52,-6.7,2.75),244)]
    x=33
    for i,(label,n,t,a,w) in enumerate(item):
        if i==4:
            d.rectangle((x+9,147,x+w,423),fill='#dde4de')
            tile=series(n,a,(w-25,237),[t],4)[0]
            paste(im,tile,x+16,167)
        else:
            p,m=next(player(n,[t]))
            tile=render(p,m,w,317,4,angle=a,centre=(0,-.55,2.14),span=4.68)
            paste(im,tile,x,118)
            d.line((x+6,422,x+w-8,422),fill=faint,width=1)
        textline(d,x+w//2,448,label,16,smoke,'mm')
        x+=w+5
    header(d,474,'Held warnings','FRONT     /     HEAVY')
    for i,(n,(start,end)) in enumerate(warn.items()):
        tile=series(n,0,(240,183),[(start+end)/2],4)[0]
        x=32+i*256
        im.paste((0,0,0),(x+8,534,x+248,717),tile.getchannel('A'))
        textline(d,x+128,736,n,20,ink,'mm')
    header(d,758,'Motion strips','12 EVEN SAMPLES     /     EACH STRIP USES A FIXED SCALE')
    # Show the fall side-on, where its arc and loose legs can be read together.
    angles={'weigh':-14,'notice':0,'bellyfall':67,'armsweep':0,'armback':0,
           'stamp':0,'spew':-26,'gulp':12,'hurt':-24,'shed':-29,'eat':-17,
           'open':0,'killed':-29,'rise':29,'retch':-12}
    for i,(n,end) in enumerate(clips.items()):
        y=y0+i*rh;base=y+rh-13
        if i%2:d.rectangle((0,y,1599,y+rh-1),fill=tint)
        textline(d,34,y+21,f'{i+1:02}',17,teal)
        textline(d,76,y+20,n,23,ink,weight=1)
        textline(d,245,y+21,f'{end/30:.2f} s',17,smoke)
        if n in hits:
            a,b=hits[n];hs,he=warn[n]
            textline(d,1220,y+21,'HOLD   %.2f - %.2f s'%(hs/30,he/30),16,teal,'rm')
            textline(d,1565,y+21,'HIT   %.2f - %.2f s'%(a/30,b/30),16,rust,'rm')
        else:
            info=dict(weigh='LOOP',notice='GAME TURN INCLUDED IN PREVIEW',hurt='BELLY AND HEAD',shed='WEIGHT RELEASE',eat='LOOP',
                      open='ENDS SEATED',killed='FROM OPEN',rise='FROM OPEN',retch='LIGHT AT 2.60 s    /    INTO FLOAT')
            textline(d,1565,y+21,info[n],15,teal,'rm')
        d.line((34,base+2,1566,base+2),fill=faint,width=1)
        ts=np.linspace(0,end,12)
        for j,tile in enumerate(series(n,angles[n],(128,116),ts,aa=4,turn=(n=='notice'))):
            x=32+j*128
            paste(im,tile,x,base-116)
            color=smoke
            if n in hits:
                if hs<=ts[j]<=he:color=teal
                if a<=ts[j]<=b:color=rust
            d.rectangle((x+62,base+1,x+65,base+4),fill=color)
        if n in hits:
            for lo,hi,c in [(hs,he,teal),(a,b,rust)]:
                d.rectangle((96+1408*lo/end,base+1,96+1408*hi/end,base+4),fill=c)
        if n=='retch':
            x=96+1408*78/end
            d.line((x,base+1,1504,base+1),fill=teal,width=3)
    im.save('out/sheet.png')
    im.resize((1000,round(im.height*1000/1600)),Image.Resampling.LANCZOS).save('tmp/overview.png')

def strips():
    w,h=274,267
    for tag,a in [('front',0),('side',90),('hero',(.52,-6.7,3.55))]:
        for n,end in clips.items():
            im=Image.new('RGB',(w*6,h*2),tint)
            d=ImageDraw.Draw(im)
            for i,tile in enumerate(series(n,a,(w,h-24),aa=2,turn=(tag=='hero'))):
                x=w*(i%6);y=h*(i//6)
                paste(im,tile,x,y+21)
                d.line((x,y+h-1,x+w,y+h-1),fill=faint)
                textline(d,x+8,y+14,'%s   %.2f s'%(n,i*end/330),14,teal)
            im.save('tmp/'+tag+'-'+n+'.jpg',quality=94,subsampling=0)
    for ix,ns in enumerate([list(clips)[:5],list(clips)[5:10],list(clips)[10:]]):
        im=Image.new('RGB',(12*w,15*h),tint)
        for j,n in enumerate(ns):
            for k,tag in enumerate(['front','side','hero']):
                tile=Image.open('tmp/'+tag+'-'+n+'.jpg')
                for row in range(2):
                    im.paste(tile.crop((0,h*row,w*6,h*(row+1))),(w*6*row,h*(j*3+k)))
        im.resize((1730,round(im.height*1730/im.width)),Image.Resampling.LANCZOS).save('tmp/proof%d.jpg'%ix,quality=94)
if __name__=='__main__':
    make_sheet()
    strips()
