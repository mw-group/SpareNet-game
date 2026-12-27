"""Production sheet. 12 equally spaced moments including both end poses."""
from film import *
from PIL import ImageFont,ImageDraw
W=1600
strip=201
top=832
H=top+11*strip+55
ivory=(234,230,220)
fog=(221,218,209)
bone=(248,245,236)
ink=(34,33,32)
iron=(82,79,74)
rust=(158,59,30)
signal=(228,120,74)
tint=(194,188,177)
im=Image.new('RGB',(W,H),ivory)
def panel(x,y,w,h,c):
    im.paste(c,(int(x),int(y),int(x+w),int(y+h)))
def typeat(text,x,y,size,c=ink,tracking=0,align='left'):
    font=ImageFont.load_default(size=round(size*3))
    widths=[font.getlength(v)+tracking*3 for v in text]
    temp=Image.new('L',(int(sum(widths)+16),size*5))
    draw=ImageDraw.Draw(temp)
    xx=4
    for ch,dx in zip(text,widths):
        draw.text((xx,0),ch,font=font,fill=255)
        xx+=dx
    temp=temp.crop(temp.getbbox())
    temp=temp.resize((round(temp.width/3),round(temp.height/3)),Image.Resampling.LANCZOS)
    x=round(x-temp.width*dict(left=0,right=1,center=.5)[align])
    y=round(y-temp.height/2)
    im.paste(c,(x,y,x+temp.width,y+temp.height),temp)
def shadow(cx,base,w,amount=.27):
    w=round(w);h=round(w*.082)+1
    y,x=np.mgrid[-h:h,-w:w]
    f=(x/(w*.51))**2+(y/(h*.47))**2
    mask=Image.fromarray((255*amount*np.exp(-f)).astype(np.uint8))
    x=round(cx-w);y=round(base-h)
    im.paste(ink,(x,y,x+2*w,y+2*h),mask)
def ext(pair,a,b):
    p=np.concatenate([m.p for m in pair])@view(a,b).T
    return p.min(0),p.max(0)
def pose(pair,a,b,x,base,w,h,sc=None,black=False,ss=3,ground=True):
    lo,hi=ext(pair,a,b)
    if sc is None:sc=min((w-5)/(hi-lo)[0],(h-6)/(hi-lo)[1])
    p=render(pair,np.zeros((1,1)) if black else gl.tex,a,b,w,h,scale=sc,ss=ss)
    ht=(hi-lo)[1]*sc
    if ground and not black:shadow(x,base,min(w*.47,560*sc))
    im.paste(p,(round(x-w*.5),round(base-ht*.5-h*.5)),p)
def title():
    panel(0,0,W,96,ink)
    panel(28,26,6,44,signal)
    typeat('THE RUST-SCRAPER',54,47,44,bone,2.7)
    typeat('MOTION STUDIES',1568,34,21,bone,2.4,'right')
    typeat('11 ACTIONS     /     30 FPS     /     IN PLACE',1568,66,14,tint,1.45,'right')
    still=gl.apply(gl.pose('notice',0))
    for j,(a,title) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(-39,'THREE QUARTERS')]):
        x=180+335*j
        pose(still,a,4,x,429,336,327,sc=.229)
        typeat(title,x,459,14,iron,1.85,'center')
    panel(1356,96,244,389,(203,199,189))
    typeat('GAME VIEW',1478,136,15,ink,2,'center')
    typeat('6.0 m',1478,162,14,iron,1,'center')
    for j,(n,t) in enumerate([('notice',0),('scrape2',10)]):
        pair=projected(gl.apply(gl.pose(n,t)),V(264,6000,1980))
        pose(pair,0,0,1478,292+j*145,227,134,sc=.080,ss=4)
    panel(0,485,W,46,ink)
    typeat('SILHOUETTES',30,508,18,bone,2.5)
    typeat('STANDING POSE  /  HELD WARNINGS',1569,508,14,ivory,1.9,'right')
    panel(0,531,W,301,bone)
    for j,(n,t,cap) in enumerate([('notice',0,'scrapes'),('scrape',10.8,'scrape'),('scrape2',10,'scrape2'),('plane',19,'plane'),('puff',10,'puff')]):
        x=160+320*j
        pair=projected(gl.apply(gl.pose(n,t)),V(358,6000,2080))
        pose(pair,0,0,x,773,303,237,sc=.127,black=True,ss=3)
        typeat(cap,x,801,20,rust if j else iron,.4,'center')
def rows():
    hits={'scrape':(.55,.68),'scrape2':(.5,.63),'plane':(.95,1.2)}
    for i,((name,n),a) in enumerate(zip(lengths.items(),[15,-22,30,-38,-41,34,17,-25,42,-43,-58])):
        y=top+i*strip
        color=ivory if i%2==0 else fog
        panel(0,y,1600,strip,color)
        panel(0,y,1600,1,tint)
        typeat('%02d'%(i+1),28,y+25,16,rust,1)
        typeat(name,68,y+24,26,ink,.15)
        typeat('%.2f s'%(n/30),239,y+25,17,iron,.35)
        if name in hits:
            u,v=hits[name]
            typeat('HIT   %.2f - %.2f s'%(u,v),365,y+25,15,rust,.85)
        if name in travel_data:
            t0,t1,d=travel_data[name]
            typeat('STEP   %.1f m   %s'%(abs(d/1000),'BACK' if d<0 else 'FORWARD'),620,y+25,14,iron,1.15)
        elif name in handoff:
            prev,at=handoff[name]
            typeat('FROM   %s    /    %.2f s'%(prev.upper(),at/30),365,y+25,14,iron,1.2)
        flats=[name in ('killed','rise','open') or name=='burst' and j>=5 for j in range(12)]
        state='FULL' if not any(flats) else ('EMPTY' if all(flats) else 'FULL   /   EMPTY')
        typeat(state,1572,y+25,14,iron,1.65,'right')
        panel(26,y+46,1548,1,tint)
        if name in hits:
            u,v=hits[name]
            panel(85+1430*u*30/n,y+45,1430*(v-u)*30/n,3,rust)
        for j in range(12):
            panel(84+130*j,y+44,2,5,iron)
        b=7
        frames=[gl.apply(gl.pose(name,t),empty) for t,empty in zip(np.linspace(0,n,12),flats)]
        bounds=[hi-lo for lo,hi in (ext(m,a,b) for m in frames)]
        heights=[min(m.p[:,2].min() for m in pair) for pair in frames]
        scale=min(124/max(r[0] for r in bounds),128/max(v[1]+max(0,z) for v,z in zip(bounds,heights)))
        for j,(pair,z) in enumerate(zip(frames,heights)):
            base=y+185
            x=85+130*j
            shadow(x,base,min(58,scale*530),.19*max(.25,1-z/310))
            pose(pair,a,b,x,base-scale*max(0,z),130,140,sc=scale,ground=False,ss=3)
    panel(0,H-55,W,55,ink)
    typeat('UNLIT     /     EMBEDDED COLOUR',28,H-28,14,bone,1.75)
    typeat('12 EVEN SAMPLES PER ACTION     /     FIRST AND LAST INCLUDED',1570,H-28,14,ivory,1.42,'right')
def build():
    global gl
    gl=File(FILE)
    title();rows()
    im.save('out/sheet.png')
    im.resize((900,round(900*H/W)),Image.Resampling.LANCZOS).save('tmp/sheet-review.png')
if __name__=='__main__':build()
