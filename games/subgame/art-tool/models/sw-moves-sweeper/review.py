"""Plain Python proof camera reads the delivered glTF, including interpolation."""
from check import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(family,size,index=0):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+family+'.ttc',size,index)
def write(canvas,text,x,y,size=16,color='#292d2f',anchor='ls',weight=0,family='GillSans',spacing=0):
    face=font(family,size,weight)
    pen=ImageDraw.Draw(canvas)
    w=face.getlength(text)+(len(text)-1)*spacing
    x-={'l':0,'m':.5,'r':1}[anchor[0]]*w
    for letter in text:
        pen.text((round(x),int(y)),letter,font=face,fill=color,anchor='ls')
        x+=face.getlength(letter)+spacing
def project(src,act,t,az=0,el=0,distance=0):
    pose=src.player(act,t) if hasattr(src,'player') else pose_at(act,t)
    points=src.skin(pose)
    R=yaw(az)@turn(-el)
    a,b,c=((points-Z*1.3)@R).T
    w=1./(1+b/distance) if distance else np.ones_like(b)
    return np.stack([a*w,-c*w,w if distance else -b,w],axis=1)
def proof(src,p,size,ppm,center=None,ss=3):
    w,h=size
    if center is None:center=w/2,h/2
    p=p.copy()
    p[:,:2]=(p[:,:2]*ppm+center)*ss-.5
    z=np.full((h*ss,w*ss),-50,np.float32)
    im=np.zeros_like(z,np.uint8)
    arrays=[p,src.texuv,src.triangles,src.map,z,im]
    lib.draw(w*ss,h*ss,len(src.T),*[a.ctypes.data for a in arrays])
    out=Image.fromarray(im).convert('RGBA')
    out.putalpha(Image.fromarray((z>-50).astype(np.uint8)*255))
    return out.resize((w,h),Image.Resampling.LANCZOS)
def prepare(src):
    src.map=np.ascontiguousarray(Image.open(io.BytesIO(src.jpg)).convert('L'),np.uint8)
    src.texuv=np.ascontiguousarray(src.U,np.float64)
    src.triangles=np.ascontiguousarray(src.T,np.int32)
    return src
# Look at the midline from 6 m out, 3.37 m up, just off the hero’s shoulder.
# The sightline passes at 2.16 m over the 1.80 m hero, 2.5 m from the sweeper.
hero=(-8,19,6/cos(radians(19)))
warnings=[('bow',0,'WAITS'),('sweep',12,'LIFT'),('sweep',29,'SWEEP'),('nudge',16,'NUDGE')]
def stamp(sheet,im,x,y,ink=None):
    sheet.paste(im.convert('RGB') if not ink else ink,(round(x),round(y),round(x)+im.width,round(y)+im.height),im.getchannel('A'))
def row(src,sheet,y,act,camera,H,W,margin=0,ss=3):
    frames=np.linspace(0,durations[act],12)
    P=[project(src,act,t,*camera) for t in frames]
    A=np.vstack(P)
    xy=A[:,:2]
    lo=xy.min(0);hi=xy.max(0)
    # Keep the root at the same screen location for all twelve exposures.
    ppm=min((W-9)/(hi[0]-lo[0]),(H-9)/(hi[1]-lo[1]))
    xy=np.array([W,H])*.5-ppm*(lo+hi)*.5
    for i,p in enumerate(P):
        im=proof(src,p,(W,H),ppm,xy,ss=ss)
        stamp(sheet,im,margin+i*W,y)
def reviews(src):
    for j,labels in enumerate((list(durations)[:3],list(durations)[3:6],list(durations)[6:])):
        w=170;h=207
        paper=Image.new('RGB',(12*w,9*h+3*27),'#b0b6b8')
        y=0
        for act in labels:
            ImageDraw.Draw(paper).rectangle((0,y,paper.width,y+26),fill='#252b30')
            write(paper,act.upper(),13,y+20,17,'white',spacing=2)
            write(paper,'FRONT   /   PROFILE   /   BEHIND HERO',paper.width-12,y+20,15,'white','rs',spacing=1)
            y+=27
            for i,cam in enumerate([(0,0),(90,0),hero]):
                if i==1:ImageDraw.Draw(paper).rectangle((0,y,paper.width,y+h-1),fill='#d6d7d5')
                row(src,paper,y,act,cam,h,w,ss=2)
                y+=h
        paper.save('tmp/strip%d.png'%j)
    paper=Image.new('RGB',(1600,840),'#edece6')
    for j,cam in enumerate([(0,0),hero]):
        for i,(a,t,n) in enumerate(warnings):
            p=project(src,a,t,*cam)
            im=proof(src,p,(400,389),109,center=(200 if a!='nudge' else 278,178),ss=3)
            stamp(paper,im,400*i,420*j,'black')
            write(paper,n,400*i+200,420*j+403,16,anchor='ms',spacing=2)
    paper.save('tmp/black.png')
if __name__=='__main__':
    src=prepare(File(DEST))
    reviews(src)
