"""The unlit study sheet is rasterised directly from the delivered buffers."""
from player import Model
from proof import view
from PIL import Image,ImageFont,ImageDraw
import numpy as np
from pathlib import Path
ink=(34,33,31);paper=(218,214,205);black=(0,0,0);mist=(240,237,229)
soft=(192,188,180);slate=(124,123,120)
def sheet():
    m=Model();m.check()
    image=Image.new('RGB',(1600,2250),paper)
    d=ImageDraw.Draw(image)
    def rect(x,y,w,h,c):d.rectangle((x,y,x+w-1,y+h-1),fill=c)
    def line(x,y,x1,y1,c):d.line((x,y,x1,y1),fill=c,width=1)
    def txt(x,y,s,size=15,c=ink,space=1.5,align=0):
        f=ImageFont.load_default(size=size)
        lengths=[f.getlength(l)+space for l in s]
        x-=align*(sum(lengths)-space)
        for a,z in zip(s,lengths):
            d.text((round(x),y),a,font=f,fill=c)
            x+=z
    def badge(cx,cy,r):
        for dr in (0,5):
            d.ellipse((cx-r+dr,cy-r+dr,cx+r-dr,cy+r-dr),outline=paper,width=1)
        for t in np.arange(12)*np.pi/6:
            p=np.array([cx,cy]);q=np.array([np.sin(t),np.cos(t)])
            line(*(p+q*(r-5)),*(p+q*(r-9-(t%(np.pi/2)<.001)*3)),paper)
    def place(x,y,w,h,Q,angle=0,elev=0,bg=paper,**kw):
        image.paste(view(Q,m.F,m.UV,m.tex,w,h,angle,elev,bg=bg,**kw),(x,y))
    rect(0,0,1600,79,ink)
    badge(48,39,24)
    txt(95,18,'THE LEANER',35,paper,4)
    txt(1570,31,'1.80 m     /     2 988 TRIANGLES     /     1024 x 1024     /     UNLIT',15,paper,2,1)
    rest=m.pose('idle',7)
    for i,(title,x,w,ang,el) in enumerate([('FRONT',0,427,0,3),('LEFT PROFILE',427,340,90,2),('BACK',767,425,180,3),('THREE QUARTERS',1192,408,-45,5)]):
        bg=paper
        place(x,82,w,575,rest,ang,el,bg=bg,scale=314,ss=3)
        txt(x+w/2,653,title,14,ink,2,.5)
    # Show the rest of the turn on charcoal, at the same animation sample.
    dark=(30,29,28)
    rect(0,691,1600,417,dark)
    for i,(title,angle) in enumerate([('LEFT   /   45°',45),('LEFT   /   135°',135),('RIGHT   /   135°',-135),('RIGHT   /   90°',-90)]):
        place(i*400,694,400,376,rest,angle,4,bg=dark,scale=207,ss=3)
        txt(i*400+200,1071,title,14,paper,2,.5)
    # Paired front perspective exposures with a 48 degree vertical angle of view
    top=1108
    for i,bg in enumerate([black,slate,mist]):
        x=i*384
        rect(x,top,384,331,bg)
        for j,dist in enumerate([3,10]):
            xx=x+[0,234][j];w=[234,150][j]
            focus=(.135,-.04,.85)
            place(xx,top+1,w,286,rest,0,2,bg=bg,scale=326/np.tan(np.radians(24))/2/dist,dist=dist,focus=focus,ss=4)
            txt(xx+w*.5,top+293,str(dist)+' m',15,mist if i<2 else ink,1.5,.5)
    # Full-resolution face and emblem, no supplemental lights
    place(1152,top,448,331,rest,-16,1,bg=(63,61,58),scale=568,focus=(.30,-.29,1.397),ss=3)
    y=1439
    rect(0,y,1600,364,soft)
    stress=m.stress_poses()
    for i,(name,key,angle,el) in enumerate([('DRIVE   /   45°','Driving',-65,8),('SEATED','Seated',45,10),('ARMS WIDE','Wide',-12,6),('PRONE','Prone',-61,29)]):
        place(i*400,y+2,400,310,stress[key],angle,el,bg=soft,ss=3)
        txt(200+i*400,y+319,name,14,ink,1.8,.5)
    for i,(name,duration,angle,el,desc) in enumerate([('idle',90,-48,4,'3.0 s    /    90 FRAMES'),('walk',36,-82,4,'1.2 s    /    36 FRAMES    /    1.3 m/s')]):
        y=1792+i*229
        rect(0,y,1600,37,ink)
        txt(22,y+9,name.upper(),15,paper,2.6)
        txt(1575,y+10,desc+'    /    30 FPS',13,paper,1.7,1)
        qs=[m.pose(name,duration*j/10) for j in range(10)]
        cam=np.radians(angle);up=np.radians(el)
        rot=np.array([[np.cos(cam),np.sin(cam),0],[np.sin(cam)*np.sin(up),-np.cos(cam)*np.sin(up),-np.cos(up)]])
        b=np.concatenate(qs)
        center=(b@rot.T).max(0)*.5+(b@rot.T).min(0)*.5
        scale=min(152/np.ptp((b@rot.T)[:,0]),174/np.ptp((b@rot.T)[:,1]))
        for j,q in enumerate(qs):
            place(j*160,y+37,160,192,q,angle,el,bg=paper,focus=center@rot,scale=scale,ss=3)
    image.save('out/sheet.png',compress_level=7)
if __name__=='__main__':sheet()
