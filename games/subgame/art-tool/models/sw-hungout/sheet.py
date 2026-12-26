"""Studio sheet, rendered directly from out/sw-hungout.glb. No local font files required."""
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from proof import plot,paste
import rig
from inspectglb import Player
W,H=1600,2780
pic=Image.new('L',(W,H),201)
def patch(x,y,w,h,col):pic.paste(int(col),(x,y,x+w,y+h))
def text(x,y,msg,sz=15,c=37,gap=2.,align='center',bold=False):
    ss=4
    f=ImageFont.load_default(size=sz*ss)
    l=[f.getlength(a)+gap*ss for a in msg]
    wid=round((sum(l)-gap*ss)/ss)
    m=Image.new('L',((wid+10)*ss,sz*ss*2))
    dr=ImageDraw.Draw(m);a=5*ss
    for i,k in enumerate(msg):
        dr.text((round(a),int(sz*ss*1.34)),k,255,f,anchor='ls',stroke_width=1 if bold else 0)
        a+=l[i]
    m=m.resize((wid+10,sz*2),Image.Resampling.LANCZOS)
    x-=5+(wid*.5 if align=='center' else wid if align=='right' else 0)
    pic.paste(int(c),(int(x),int(y-sz)),m)
def header(y,l,r):
    patch(0,y,W,50,38)
    text(32,y+25,l,17,239,2.1,'left',True)
    text(W-32,y+25,r,14,212,1.9,'right')
def fig(V,cx,cy,w,h,z=0,a=0,e=0,mid=None,ss=3,faces=None):
    f=pl.f if faces is None else pl.f[faces]
    uv=pl.uv if faces is None else pl.uv[faces]
    p=plot(V,f,uv,pl.texture,(w,h),z,at=mid,az=a,el=e,ss=ss)
    paste(pic,p,(round(cx-w/2),round(cy-h/2)))
def modelman(cx,floor,zoom,color,weight,fill=None,compress=1):
    # Mirror the right contour of a 1.8 m adult. Shoulder breadth 500 mm.
    edge=np.array([(0,1800),(40,1795),(65,1775),(79,1740),(80,1700),(89,1698),
        (81,1655),(71,1653),(53,1617),(56,1573),(92,1551),(179,1527),(209,1516),
        (239,1484),(250,1442),(252,1370),(265,1297),(277,1245),(287,1178),(284,1095),
        (292,1028),(310,979),(305,926),(293,891),(278,907),(270,948),(250,962),
        (248,1004),(254,1027),(232,1109),(213,1152),(206,1224),(191,1287),
        (179,1340),(159,1269),(143,1172),(155,1084),(176,998),(178,915),
        (170,810),(146,669),(134,548),(129,488),(144,381),(129,265),
        (111,148),(111,92),(131,62),(165,25),(166,0),(52,0),(53,86),
        (50,181),(44,270),(40,364),(54,479),(39,594),(23,752),(0,833)])/1000
    outline=np.vstack([edge,edge[-2::-1]*[-1,1]])
    ss=4;size=(round(zoom*.7+14),round(zoom*1.8+14))
    q=Image.new('L',tuple(t*ss for t in size))
    d=ImageDraw.Draw(q)
    pts=list(map(tuple,((outline*[compress,-1]*zoom+[size[0]/2,size[1]-7])*ss).round().astype(int)))
    corner=(round(cx-size[0]/2),round(floor-size[1]+7))
    if fill is not None:
        d.polygon(pts,255)
        pic.paste(fill,corner,q.resize(size,Image.Resampling.LANCZOS))
        q.paste(0,(0,0,*q.size))
    d.line(pts,255,width=round(weight*ss),joint='curve')
    pic.paste(color,corner,q.resize(size,Image.Resampling.LANCZOS))

def angles():
    patch(0,76,W,1039,111)
    patch(0,0,W,76,30)
    text(36,37,'THE HUNG-OUT',32,246,3.4,'left')
    text(W-36,39,'1 596 TRIANGLES      /      512 x 512      /      UNLIT',15,217,2,'right')
    for angle,cx,w,name in [(0,185,350,'FRONT'),(45,530,304,'45°'),(90,795,162,'PROFILE'),(135,1060,310,'135°'),(180,1410,354,'BACK')]:
        fig(frames[0],cx,577,w,988,402,a=angle,mid=[0,0,1.296],ss=3)
        text(cx,1085,name,15,234,2.4)
def values():
    header(1115,'VALUE STUDY','1.80 m FIGURE     /     FIXED FIELD OF VIEW')
    for i,(bg,ink,outline) in enumerate([(6,218,148),(128,248,207),(249,47,137)]):
        x=round(i*W/3)
        patch(x,1165,round((i+1)*W/3)-x,435,bg)
        for d,x0,x1,sz in [(3,132,266,155),(10,399,449,46.5)]:
            fig(frames[0],x+x0,1364,167,393,sz,mid=[0,0,1.264],ss=5)
            modelman(x+x1,1364+1.264*sz,sz,outline,1.7 if d==3 else 1.05)
            text(x+(196 if d==3 else 424),1573,str(d)+' m',15,ink,1.5)
def poses():
    header(1600,'CLOTH TESTS','SAME SKIN     /     FIVE POSES')
    patch(0,1650,W,554,123)
    sk={name:pl.pose(pose) for name,pose in rig.testposes().items()}
    fig(sk['sail'],259,1775,475,241,0,a=51,e=19)
    text(259,1906,'BILLOW   /   1.90 m',14,240)
    fig(sk['fall'],259,2048,480,225,0,a=77,e=30)
    text(259,2173,'FALLEN',14,240)
    fig(sk['reach'],767,1908,449,492,192,a=-18,e=-9)
    text(767,2173,'REACH',14,240)
    # Place the scale guide in the actual opening between cloth and arms.
    mid=(0,.185,1.27)
    V=sk['wrap']
    front=V[pl.f].mean(1)[:,1]>.185
    fig(V,1152,1903,258,502,193,180,0,mid,faces=~front)
    modelman(1152,1903+193*mid[2],193,183,1.55,102)
    fig(V,1152,1903,258,502,193,180,0,mid,faces=front)
    text(1152,2173,'WRAP   /   0.50 m',14,240)
    fig(sk['slant'],1431,1908,285,502,198,a=14,e=2)
    text(1431,2173,'ONE PEG',14,240)
def strip():
    header(2204,'HANGS','5.00 s     /     30 FPS     /     EVERY 15 FRAMES')
    patch(0,2254,W,526,126)
    patch(0,2608,W,133,83)
    for j,k in enumerate(range(0,150,15)):
        fig(frames[k],80+j*160,2431,158,339,130,19,0,[0,0,1.30])
        fig(frames[k],80+j*160,2674,146,132,433,43,0,[.254,.024,1.199])
        text(80+j*160,2760,'%03d'%k,13,238,1.3)
def studies():
    global pic
    before=pic
    height=350
    pic=Image.new('L',(W,height),73)
    patch(522,0,618,height,152)
    patch(1140,0,460,height,86)
    fig(frames[0],261,height/2,522,height,942,0,0,[0,0,2.325])
    fig(frames[0],831,height/2,618,height,894,0,0,[0,0,1.207])
    fig(frames[0],1370,height/2,460,height,779,-26,-37,[0,0,.272])
    details=pic
    pic=Image.new('L',(W,H+height))
    pic.paste(before,(0,0))
    pic.paste(before.crop((0,1115,W,H)),(0,1115+height))
    pic.paste(details,(0,1115))

if __name__=='__main__':
    pl=Player()
    frames=pl.verify()
    angles();values();poses();strip();studies()
    pic.save('out/sheet.png',optimize=True)
