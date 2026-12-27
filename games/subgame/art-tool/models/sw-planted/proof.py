"""1600-wide field plate. Shaded only by the JPEG decoded from the delivered GLB."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from form import *
from breeze import test
from draw import render,view,raster,sample
from verify import File
from functools import lru_cache
ink=(37,36,33);water=(131,129,123);fog=(183,179,170);leaf=(177,185,163)
paper=(246,243,235);ash=(207,203,193)
W=1600
@lru_cache(None)
def font(size):return ImageFont.load_default(size=size)
def write(draw,x,y,name,sz,col,align='left',track=1.2):
    f=font(sz)
    w=sum(f.getlength(c) for c in name)+track*(len(name)-1)
    if align=='right':x-=w
    elif align=='center':x-=w/2
    for ch in name:
        draw.text((x,y),ch,font=f,anchor='lm',fill=col)
        x+=f.getlength(ch)+track
def human(pan,x,y,height,line):
    # Outline only, with feet on the same plane as the trunk.
    half=np.array([(0,180),(6,178),(8,174),(8,165),(6,160),(5,157),(6,155),(13,152),(20,150),(23,146),(24,139),(26,126),(30,113),(33,98),(34,91),(31,86),(29,86),(28,91),(27,95),(25,93),(24,95),(27,100),(22,113),(20,120),(17,132),(15,115),(17,102),(18,94),(17,78),(14,59),(13,50),(14,42),(14,34),(11,15),(12,8),(15,4),(15,1),(13,0),(4,0),(3,4),(5,9),(4,20),(3,36),(5,45),(4,53),(3,65),(1,80),(0,83)])
    points=np.r_[half,half[::-1]*[-1,1]]
    ImageDraw.Draw(pan).line([(x+u*height/180,y-v*height/180) for u,v in points],fill=line,width=max(3,round(height*.009)),joint='curve')
def distance(mesh,angle,D,w,h,bg):
    # Perspective with fixed focal length at 3 m and 10 m, with off-axis framing.
    p,f,uv,tex=mesh
    ss=4;W=w*ss;H=h*ss
    eye=np.array([0,0,.73])
    q=(p-eye)@view(angle,0)
    focus=w*.316*ss
    iz=1./(D-q[:,2])
    q[:,:2]=q[:,:2]*iz[:,None]*focus
    foot=H*.712
    manheight=focus*1.8/D
    gap=manheight*.31
    cx=(W-(q[:,0].max()+q[:,0].min()+gap+manheight*.2))*.5
    q[:,0]+=cx;q[:,1]+=foot-focus*.73/D;q[:,2]=iz
    idx,t,b,z=raster(q,f,W,H)
    b*=iz[f[t]];b/=b.sum(1)[:,None]
    rgb=np.empty((W*H,3),np.uint8);rgb[:]=bg
    rgb[idx]=np.clip(sample(tex,(uv[t]*b[:,:,None]).sum(1)),0,255)
    pic=Image.fromarray(rgb.reshape(H,W,3))
    human(pic,q[:,0].max()+gap,foot,manheight,(169,169,169) if bg[0]<10 else (71,71,71) if bg[0]<155 else (119,119,119))
    return pic.resize((w,h),Image.Resampling.LANCZOS)
def measure(mesh):
    m=mesh[0]
    return max(np.ptp(m[:,0]),np.ptp(m[:,1]))
def boulder(mesh):
    # Neutral 500 mm fit gauge for the stress poses only.
    p,f,uv,tex=mesh
    pts=[];faces=[];col=[];n=24
    for j in range(13):
        for i in range(n):
            az=i*pi*2/n;th=j*pi/12
            d=a(cos(az)*sin(th),sin(az)*sin(th),cos(th))
            pts.append(a(-.036,-.751,.541)+a(.25,.224,.228)*d)
            if j:
                r=(j-1)*n+i;t=(j-1)*n+(i+1)%n
                faces.extend([[r,t,t+n],[r,t+n,r+n]])
                v=104+51*max(0,d@unit(a(-.55,-.23,1)))+.6*np.sin(i*6+j)
                col.extend([v,v])
    newt=np.pad(tex,((0,0),(0,24),(0,0)),mode='edge')
    newt[:,-12:]=np.arange(256).repeat(4)[:,None,None]
    stoneUV=np.array([[(1042/1048,l/256)]*3 for l in col])
    return (np.vstack([p,pts]),np.vstack([f,np.array(faces)+len(p)]),np.concatenate([uv*[1024/1048,1],stoneUV]),newt)
def plate():
    gl=File();m=build();order=gl.order(m)
    base=gl.mesh()
    sheet=Image.new('RGB',(W,4200),water);d=ImageDraw.Draw(sheet)
    def label(x,y,name,size=14,col=ink,align='left',tracking=1.5):
        write(d,x,y,name,size,col,align,tracking)
    def box(y,h,bg):
        d.rectangle((0,y,1599,y+h-1),fill=bg)
    def bar(y,left,right):
        box(y,46,ink)
        label(28,y+23,left,16,paper)
        label(1571,y+23,right,14,ash,'right')
        return y+46
    def panel(x,y,w,h,angle,elev,mesh=base,bg=water,**opts):
        sheet.paste(render(mesh,w,h,angle,elev,back=bg,**opts),(x,y))
    box(0,83,ink)
    label(30,41,'THE PLANTED',38,paper,'left',4.8)
    label(1571,30,'SW  /  THE LOWER PLAIN',16,leaf,'right',2.)
    label(1571,57,'1.15 m    /    2.70 m REACH    /    '+f'{len(gl.f):,} TRIANGLES',14,ash,'right')
    y=83
    for angle,name in [(0,'FRONT'),(180,'BACK')]:
        panel(0,y,W,401,angle,10,bg=water)
        label(31,y+29,name,15,paper)
        label(1568,y+29,str(angle)+'  DEG',13,ash,'right')
        y+=401
        box(y,1,(90,87,80));y+=1
    for row,pairs in enumerate([[(90,14,'PROFILE   /   90'),(45,17,'FRONT   /   45'),(-90,17,'PROFILE   /   270')],[(135,14,'BACK   /   135'),(-45,24,'FRONT   /   315'),(-135,19,'BACK   /   225')]]):
        widths=[[414,772,414],[532,536,532]][row];x=0
        for j,(angle,elev,name) in enumerate(pairs):
            w=widths[j];box(y,264,ash) if j==0 else None;panel(x,y,w,232,angle,elev,bg=ash)
            label(x+w*.5,y+247,name,13,ink,'center')
            x+=w
        y+=264
    y=bar(y,'COLOUR AT DISTANCE','3 m   /   10 m      +      1.80 m FIGURE     |     FIXED LENS')
    for angle,name in [(0,'FRONT'),(180,'BACK')]:
        for D in (3,10):
            h=168 if D==3 else 86
            for j,bg in enumerate([(0,0,0),water,paper]):
                l=int(W*j/3);w=int(W*(j+1)/3)-l
                sheet.paste(distance(base,angle,D,w,h,bg),(l,y))
                if j==0:label(14,y+13,name+'   /   '+str(D)+' m',12,ash)
            y+=h
        box(y,1,(72,70,67));y+=1
    y=bar(y,'SILHOUETTES','FRONT     /     BACK     /     PROFILE')
    for x,w,ang in [(0,650,0),(650,650,180),(1300,300,-90)]:
        panel(x,y,w,182,ang,10,bg=paper,sil=(0,0,0))
    y+=182
    y=bar(y,'FULL REACH    /    180 DEG SWEEP','DRAW BACK     /     EXTEND     /     CROSS     |     0.25 m')
    def hard(**kw):
        p=test(**kw).skin(m)[order]
        return (p,*base[1:])
    for k in ['R','L']:
        for j,ang in enumerate([80,-10,-100]):
            x=int(W*j/3);w=int(W*(j+1)/3)-x
            panel(x,y,w,292,-18 if k=='R' else 18,46,hard(k=k,angle=ang),bg=fog)
            if not j:label(x+21,y+267 if k=='R' else y+27,'RIGHT' if k=='R' else 'LEFT',13,ink)
        y+=292
    y=bar(y,'FOLD AND SUBMERGE','500 mm STONE     /     TRUNK AT -0.90 m')
    embrace=boulder(hard(hug=True))
    for x,w,ang in [(0,490,9),(490,375,79)]:
        panel(x,y,w,276,ang,13,embrace,bg=fog,clip=True)
    panel(865,y,735,276,-9,17,hard(sink=True),bg=fog,clip=True,at=(0,0,.06),scale=123)
    y+=276
    for name,T in [('stands',150),('aware',90)]:
        y=bar(y,name.upper()+'     /     '+str(T//30)+' s',str(T)+' FRAMES     /     30 FPS     /     LOOP')
        for i in range(10):
            t=int(T*i/10);w=W//5
            mesh=gl.mesh(name,t)
            x=i%5*w;top=y+i//5*145
            panel(x,top,w,145,-26 if name=='stands' else 15,17 if name=='stands' else 33,mesh,bg=ash)
            label(x+w/2,top+125,f'{t:03d}',12,ink,'center')
        y+=290
    y=bar(y,'SURFACE','SEDGE     /     BINDINGS     /     PALM     |     UNLIT')
    for j,(angle,el,at,scale) in enumerate([(2,4,(-.058,-.34,.791),588),(164,9,(.10,.27,.661),526),(26,32,(-2.382,-.76,.207),538)]):
        x=int(W*j/3);w=int(W*(j+1)/3)-x
        panel(x,y,w,313,angle,el,base,bg=water,scale=scale,at=at)
    y+=313
    sheet=sheet.crop((0,0,W,y));print('Plate',sheet.size,flush=True)
    sheet.save('out/sheet.png')
    sheet.resize((800,y//2),Image.Resampling.LANCZOS).save('tmp/review.jpg',quality=94)
if __name__=='__main__':plate()
