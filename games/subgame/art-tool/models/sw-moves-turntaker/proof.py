"""Independent review of the delivered binary. Uses the reference GLB decoder
and an unlit, supersampled CPU z-buffer for the film contact sheets."""
from poses import *
from look import *
from review import File
from sheet import typeface
import math
from PIL import ImageOps
from pathlib import Path
glb='out/sw-moves-turntaker.glb'
warnings=[('notice',0),('bump',12),('bump2',12),('swing',20),('swing2',20),('sag2',15)]
views=[-56,51,65,69,38,39,62,71,-39,39,12,-18,65,64,53,-53,0,0]
labels=['FEEL FOR B','FEEL FOR A','SHOULDER','HEAD','LEG SWEEP','LEG SWEEP','EXCHANGE','BACK FALL',
        'GUARD B','GUARD A','EXPOSE','EXPOSE','THRUST','THRUST','STAND','STAND','REST','REST']
def board(g):
    page=Image.new('L',(1600,4920),219);pen=ImageDraw.Draw(page)
    def box(x,y,w,h,col):pen.rectangle((x,y,x+w-1,y+h-1),fill=col)
    def text(x,y,msg,sz=16,col=233,font='sans',anchor='lm',track=1):
        face=typeface(sz,font)
        width=sum(face.getlength(ch) for ch in msg)+track*(len(msg)-1)
        x-=width*{'l':0,'m':.5,'r':1}[anchor[0]]
        for ch in msg:
            pen.text((round(x),y),ch,fill=col,font=face,anchor='lm')
            x+=face.getlength(ch)+track
    box(0,0,1600,98,27)
    text(29,51,'THE TURN-TAKERS',49,238,'serif',track=2)
    text(1570,52,'MOTION STUDY     /     18 ACTIONS      ·      30 FPS',18,209,anchor='rm',track=2.1)
    for j,(az,label) in enumerate(zip([0,90,180,38],['FRONT','PROFILE','BACK','THREE QUARTER'])):
        page.paste(shot(g.shot('notice',0),g.atlas,360,476,az,3,scale=201,center=(0,-.017,1.10),bg=203,aa=4),(j*360,98))
        box(j*360,574,360,36,203)
        text(j*360+180,586,label,15,45,anchor='mm',track=2.1)
    for j,(name,bg) in enumerate([('notice',96),('notice2',171)]):
        page.paste(shot(g.shot(name,0),g.atlas,160,256,0,7,scale=66,dist=6,center=(0,0,1.10),bg=bg,aa=5),(1440,98+256*j))
        text(1520,323+256*j,'6 M    /    '+('B' if j else 'A'),14,241 if j==0 else 22,anchor='mm')
    box(0,610,1600,41,79)
    text(23,631,'HELD WARNINGS',16,235,track=2)
    text(1573,631,'FRONT     /     6 M',15,221,anchor='rm',track=1.8)
    sils=Image.new('L',(1600,254),231)
    for i,(name,t) in enumerate(warnings):
        a=round(i*1600/6);b=round((i+1)*1600/6)
        obs=g.shot(name,t)
        v=np.vstack([p for p,_,_ in obs])
        scale=min(82,(b-a-12)/np.ptp(v[:,0]))
        shot0=shot(obs,g.atlas,b-a,222,0,4,scale=scale,center=((v[:,0].min()+v[:,0].max())/2,0,1.26),sil=True,bg=231,aa=4,dist=6)
        sils.paste(shot0,(a,0))
    page.paste(sils,(0,651))
    for i,(name,t) in enumerate(warnings):
        text((i+.5)*1600/6,882,name if i else 'carries',19,33,anchor='mm')
    page.crop((0,608,1600,905)).save('tmp/warnings.png')
    for row,(name,N) in enumerate(clips.items()):
        y=905+row*220
        box(0,y,1600,36,32 if name in hits else 57)
        text(16,y+19,'%02d'%(row+1),16,176,'number')
        text(59,y+19,name,22)
        text(233,y+19,labels[row],14,189,track=2.2)
        if name in hits:
            a,b=hits[name]
            text(825,y+19,'HIT     %.2f   –   %.2f S'%(a/30,b/30),15,228,anchor='mm',track=1.3)
        text(1581,y+19,('B' if name.endswith('2') else 'A')+'    /    '+('%02d'%N)+' FRAMES         '+('%.2f'% (N/30))+' S',15,215,anchor='rm',track=1.2)
        strip=Image.new('L',(2400,756),185)
        samples=[g.shot(name,t) for t in np.linspace(0,N,12)]
        for j,obs in enumerate(samples):
            for i in range(3):
                if i<2:pic=shot(obs,g.atlas,200,252,[0,90][i],4,bg=182,aa=2)
                else:pic=hero(obs,g.atlas,200,252)
                strip.paste(pic,(200*j,252*i))
            a=round(j*1600/12);b=round((j+1)*1600/12)
            elev=7 if not name.startswith('die') else 18+45*ramp(j,2,9)
            # Fixed framing where possible. Re-centre for the sweep and floor work.
            az=views[row]
            if name.startswith('swing') and 1<j<9:az=33
            view=np.array([X,-Z,-Y])@rx(elev)@rz(-az)
            cloud=np.vstack([p for p,_,_ in obs])@view.T
            center=(cloud.min(0)+cloud.max(0))*.5
            scale=min(75,(b-a-6)/np.ptp(cloud[:,0]),170/np.ptp(cloud[:,1]))
            center[1]=cloud[:,1].max()-80/scale
            bg=205 if row%2==0 else 194
            pic=shot(obs,g.atlas,b-a,184,az,elev,scale=scale,center=view.T@center,bg=bg,aa=4)
            page.paste(pic,(a,y+36))
            if name in hits and hits[name][0]<=N*j/11<=hits[name][1]:box(a+4,y+36,b-a-8,4,85)
        strip.save('tmp/'+name+'.png')
    box(0,4865,1600,55,25)
    text(20,4892,'THE TURN-TAKERS      /      MOTIONS',14,206,track=1.7)
    text(1581,4892,'12 SAMPLES PER ACTION      ·      UNLIT',14,206,anchor='rm',track=1.7)
    page.save('out/sheet.png')
def hero(obs,atlas,w,h):
    # Camera 1.65 m behind the 1.8 m hero, looking over the crown at the pair.
    view=rx(23)
    p=(np.vstack([p for p,_,_ in obs])-V(0,-4.15,2.83))@view.T
    p[:,[0,2]]*=4.5/p[:,1:2]
    p[:,2]-=.01
    i=0;proj=[]
    for cloud,F,U in obs:
        proj.append((p[i:i+len(cloud)],F,U));i+=len(cloud)
    scale=min((w-8)/(2*abs(p[:,0]).max()),(h-10)/(2*abs(p[:,2]).max()),92)
    return shot(proj,atlas,w,h,0,0,scale=scale,center=O,bg=201,aa=2)
if __name__=='__main__':
    g=File(glb)
    board(g)
    from verify import verify
    verify(g)
