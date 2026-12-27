"""1600-pixel motion atlas. Only vertex skinning, unlit texture and ground clip."""
from reader import *
from preview import Image,ImageDraw,write,render,view
from proof import distance
ink=(24,42,40);deep=(34,54,50);fog=(188,199,186);reed=(174,191,173)
cream=(244,240,224);sand=(224,221,203);gold=(241,181,97);umber=(135,66,33)
muted=(73,88,77);ruling=(165,170,151)
W=1600
def plate(gl):
    sheet=Image.new('RGB',(W,7200),cream)
    d=ImageDraw.Draw(sheet)
    def label(x,y,name,size=16,color=ink,align='left',spacing=1.1):
        write(d,x,y,name,size,color,align,spacing)
    def box(x,y,w,h,bg):d.rectangle((x,y,x+w-1,y+h-1),fill=bg)
    def panel(m,x,y,w,h,az,el,bg,**opts):
        sheet.paste(render(m,w,h,az,el,back=bg,clip=True,**opts),(x,y))
    def still(n,t):return gl.mesh(n,t)
    start=still('notice',0)
    box(0,0,W,100,ink)
    label(32,50,'THE PLANTED',44,cream,spacing=5.6)
    label(1566,34,'MOTION STUDIES     /     10 ACTIONS',19,cream,'right',2)
    label(1566,69,'30 FPS     ·     21 JOINTS     ·     UNLIT',15,gold,'right',1.9)
    panel(start,0,100,1140,300,0,9,fog,ss=2)
    label(29,126,'01   /   FRONT',14,muted,spacing=1.4)
    panel(start,1140,100,460,221,90,8,reed,ss=2)
    label(1160,126,'02   /   PROFILE',14,muted)
    sheet.paste(distance(start,0,6,460,79,sand),(1140,321))
    label(1160,360,'6 m',15,muted)
    y=400
    panel(start,0,y,850,264,180,10,sand,ss=2)
    label(29,y+24,'03   /   BACK',14,muted)
    panel(start,850,y,750,264,-43,19,fog,ss=2)
    label(870,y+24,'04   /   THREE QUARTERS',14,muted)
    y+=264
    def strip(y,title,right):
        box(0,y,W,51,ink)
        label(30,y+26,title,18,cream,spacing=2.1)
        label(1570,y+26,right,15,gold,'right',1.6)
        return y+51
    y=strip(y,'HELD WARNINGS','FRONT     /     18° ABOVE THE GROUND')
    # Keep the root centred and all warnings at the same magnification.
    for x,w,n,t,caption,offset in [(0,456,'notice',0,'stands',0),(456,416,'mows',34,'mows',.93),
                                      (872,416,'mows2',34,'mows2',-.93),(1288,312,'beats',25,'beats',0)]:
        panel(still(n,t),x,y,w,325,0,18,cream,at=(-offset,0,1.35),scale=76,ss=3,sil=(0,0,0))
        label(x+w//2,y+327,caption,19,ink,'center',1)
        if x:box(x,y+25,1,280,sand)
    y+=358
    y=strip(y,'THE STRIKES','CLOSE SAMPLING     /     SECONDS')
    for j,(n,ts,az,el) in enumerate([
      ('mows',[41.5,46,48,49.5,51,53,57],-4,55),
      ('mows2',[41.5,46,48,49.65,51,53,57],4,55),
      ('beats',[28.2,30,31,32,32.6,33.2,34],74,10)]):
        bg=[fog,sand,fog][j]
        box(0,y,W,202,bg)
        label(29,y+36,n,23,ink)
        label(29,y+69,['RIGHT','LEFT','BOTH'][j],13,muted)
        for i,t in enumerate(ts):
            m=still(n,t)
            x=151+i*205
            panel(m,x,y+3,205,161,az,el,bg,ss=3)
            if i==3:
                box(x+48,y+163,109,29,ink)
                label(x+102,y+178,f'{t/30:.3f}',15,gold,'center')
            else:label(x+102,y+178,f'{t/30:.3f}',15,muted,'center')
        y+=202
    y=strip(y,'THE CROWN','NOTICE     /     HURT')
    for i,(n,t) in enumerate([('notice',0),('notice',8),('notice',19),('hurt',3),('hurt',6),('hurt',11)]):
        bg=sand if i<3 else reed
        x=i*800//3;w=(i+1)*800//3-x
        box(x,y,w,266,bg)
        panel(still(n,t),x,y,w,230,0,5,bg,scale=187,at=(0,-.18,.7),ss=2)
        label(x+w//2,y+247,f'{n}     /     {t/30:.2f} s',14,muted,'center',1)
    y+=266
    y=strip(y,'ACTION STRIPS','12 EVEN SAMPLES EACH     /     SECONDS')
    info={
      'notice':(67,9,'Head lifts',None),
      'mows':(-14,34,'Right sweep',(1.35,1.9)),
      'mows2':(15,36,'Left sweep',(1.35,1.9)),
      'beats':(27,14,'Overhead strike',(1.,1.12)),
      'settles':(62,26,'Draw in and sink',None),
      'hurt':(-66,14,'Glancing hit',None),
      'open':(39,31,'Exposed side',None),
      'killed':(38,21,'Thrust and release',None),
      'rise':(32,25,'Return to stands',None),
      'die':(-76,12,'Final fall',None)}
    for ix,(n,L) in enumerate(T.items()):
        az,el,tag,hit=info[n]
        bg=[cream,(228,229,214)][ix%2]
        height=174 if n not in ('beats','settles','killed','die') else 201
        step=height+31
        box(0,y,W,57+2*step,bg)
        box(0,y,W,1,ruling)
        label(30,y+29,f'{ix+1:02d}',17,muted)
        label(84,y+29,n,28,ink,spacing=.5)
        label(286,y+30,tag,17,muted,spacing=.55)
        if hit:
            label(1212,y+31,f'HIT    {hit[0]:.2f} - {hit[1]:.2f} s',16,umber,'right')
        label(1565,y+31,f'{L} FRAMES    /    {L/30:.2f} s',16,ink,'right',1.6)
        y+=57
        ts=np.linspace(0,L,12)
        poses=[still(n,t) for t in ts]
        M=view(az,el)
        P=np.concatenate([q[0] for q in poses])
        Q=P[P[:,2]>=-.015]@M
        center=(Q.min(0)+Q.max(0))/2@M.T
        scale=.942*min(251/np.ptp(Q[:,0]),height/np.ptp(Q[:,1]))
        for i,m in enumerate(poses):
            x=i%6*258+26;top=y+step*(i//6)
            panel(m,x,top,251,height,az,el,bg,at=center,scale=scale,ss=3)
            focus=hit and hit[0]<=ts[i]/30<=hit[1]
            if focus:box(x+87,top+height,77,23,ink)
            label(x+125,top+height+12,f'{ts[i]/30:.2f}',14,gold if focus else muted,'center',1.15)
            if i%6:box(x-4,top+12,1,height-15,(205,207,190))
        y+=2*step
    box(0,y,W,57,ink)
    label(30,y+29,'SW     /     THE PLANTED',15,cream,spacing=2)
    label(1568,y+29,'2,977 TRIANGLES     ·     BASE COLOUR     /     1024 PX',14,reed,'right',1.4)
    sheet=sheet.crop((0,0,W,y+57))
    sheet.save('out/sheet.png')
    print('sheet',sheet.size)
    sheet.resize((800,(y+57)//2),Image.Resampling.LANCZOS).save('tmp/plate.jpg',quality=94)
if __name__=='__main__':plate(Playback())
