"""Unlit turn, step exposures and scale checks. Type is Blender's built-in Bfont."""
from prints import *
import zlib
from steps import clips
def png(path,buf):
    def part(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    h,w=buf.shape[:2]
    buf=np.clip(buf+.5,0,255).astype('u1')
    rows=np.column_stack((np.zeros(h,'u1'),buf.reshape(h,-1))).tobytes()
    Path(path).write_bytes(b'\x89PNG\r\n\x1a\n'+part(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+part(b'IDAT',zlib.compress(rows,6))+part(b'IEND',b''))
def sheet(f):
    w,h=1600,2140
    ink=(30,34,35);fog=(220,219,212);paper=(238,236,228);lite=(246,244,236)
    coal=(40,44,44);steel=(178,185,181);rust=(177,65,34);warm=(255,145,83)
    items=[];labels=[];bands=[]
    canvas=np.full((h,w,3),paper,'f')
    def rect(x,y,width,height,clr):canvas[y:y+height,x:x+width]=clr
    def label(x,y,s,cap,clr=ink,align='LEFT',sp=1.12,wt=0):
        labels.append((x*2,y*2,s,cap*2,align,sp,wt*2))
        # Store a colour zone on the printed sheet. Type and figures don't overlap.
        span=(len(s)+.3)*cap*1.67*sp
        lo=x-2 if align=='LEFT' else x-span if align=='RIGHT' else x-span*.5
        if y==46:lo=1180
        bands.append((max(0,int(lo)),round(y-cap*1.16-3),min(w,int(lo+span)+4),round(y+cap*.38+3),clr))
    def poseat(clip,t):return f.points(f.sample(clip,t))
    def card(pair,x,y,sz,params):
        items.append((2*x,2*y,2*sz,pair,params))
    # Index and rotation plate
    rect(0,0,w,109,ink)
    rect(36,25,9,59,warm)
    label(63,80,'STRIKER',55,lite,sp=1.03,wt=1.65)
    label(504,68,'LATERAL FOOTWORK',22,lite,sp=1.28,wt=.35)
    label(1558,46,'MOTION STUDY    /    02',16,warm,'RIGHT',1.17,.25)
    label(1558,80,'36 FRAMES    /    30 FPS    /    1.20 S',14,lite,'RIGHT',1.13,.2)
    rect(0,109,w,515,fog)
    model=poseat('trudge-left',24.5)
    for ang,x,width,desc in [(0,20,380,'FRONT'),(90,400,354,'SIDE'),(180,754,380,'BACK'),(36,1134,446,'THREE QUARTERS')]:
        pp=np.vstack([projection(p,ang) for p in model])
        xmin,xmax=pp[:,0].min(),pp[:,0].max()
        scale=min(228,(width-38)/(xmax-xmin))
        card(model,x+width/2-scale*(xmin+xmax)/2,542+pp[:,1].min()*scale,scale,(ang,))
        label(x+width/2,595,desc,15,ink,'CENTER',1.22,.3)
    rect(35,542,1530,1,(151,152,145))
    # Strips at fixed scale and registration. The camera stays with the root.
    for i,clip in enumerate(clips):
        top=624+i*618
        rect(0,top,w,56,coal)
        label(38,top+37,'0'+str(i+1),18,warm,wt=.55)
        label(111,top+40,clip,25,lite,sp=1.03,wt=.65)
        label(794,top+35,'FRONT     /     SIDE     /     HERO VIEW',13,lite,'CENTER',1.16,.1)
        label(1560,top+36,('+X' if i==0 else '-X')+'     /     1.00 M/S     /     1.20 M',15,lite,'RIGHT',1.15,.18)
        rect(0,top+56,w,36,paper)
        rect(0,top+92,w,170,paper)
        rect(0,top+262,w,170,fog)
        rect(0,top+432,w,186,paper)
        for j,t in enumerate(range(0,36,3)):
            x=96+j*128
            label(x,top+85,'%02d'%t,13,rust,'CENTER',1.14,.25)
            rect(x-2,top+94,4,2,rust)
            P=poseat(clip,t)
            for y,off,sz,cam in [(180,17,76,(0,)),(347,32,76,(90,)),(510,18,64,(0,26,4.35,.70))]:
                card(P,x+off,top+y,sz,cam)
        # A pair of fine rules for the support intervals on each foot.
        from audit import sole_windows
        for j,k in enumerate(['L','R']):
            y=top+591+j*13
            label(31,y+4,k,9,ink,'CENTER',1.05,.45)
            rect(51,y-1,1510,2,(200,199,191))
            for a,b in sole_windows(clip,k):
                for shift in [0,-36]:
                    left,right=max(a+shift,0),min(b+shift,36)
                    if right>left:
                        x=51+round(1510*left/36)
                        rect(x,y-2,round(1510*right/36)+51-x,4,rust if j==0 else coal)
    # Only locomotion is present. Show the support poses in silhouette.
    rect(0,1860,1198,280,(202,201,192));rect(1198,1860,402,280,steel)
    label(39,1902,'STEP SILHOUETTES',17,ink,sp=1.18,wt=.4)
    label(1160,1901,'NO HELD WARNINGS',14,ink,'RIGHT',1.15,.2)
    for i,clip in enumerate(clips):
        for j,t in enumerate((3,7.5,12,16.5)):
            card(poseat(clip,t),114+578*i+143*j,2008,84,(0,))
        label(310+578*i,2120,clip,14,ink,'CENTER',1.12,.25)
    rect(597,1924,1,160,(158,158,149))
    bands.append((0,1920,1195,2094,(0,0,0)))
    label(1399,1902,'IN GAME    /    UNLIT',16,ink,'CENTER',1.18,.35)
    card(poseat('trudge-left',6),1342,2000,81,(0,26,4.35,.70))
    card(poseat('trudge-right',9),1500,2055,44,(0,14,8,.79))
    label(1310,2120,'HERO VIEW',13,ink,'CENTER',1.1,.23)
    label(1492,2120,'8 M',13,ink,'CENTER',1.1,.23)
    path='tmp/press.png'
    render(f,items,2*w,2*h,path,labels)
    image=bpy.data.images.load(str(Path(path).resolve()),check_existing=False)
    arr=np.empty(w*h*16,'f');image.pixels.foreach_get(arr)
    rgba=arr.reshape(2*h,2*w,4)[::-1]
    # Resolve the four samples against paper, then lay down the type in spot colour.
    a=rgba[:,:,3]
    alpha=a.reshape(h,2,w,2).mean((1,3))[:,:,None]
    gray=(a*rgba[:,:,0]).reshape(h,2,w,2).mean((1,3))*255
    foreground=np.repeat(gray[:,:,None],3,2)
    for x,y,r,b,c in bands:foreground[y:b,x:r]=alpha[y:b,x:r]*c
    png('out/sheet.png',canvas*(1-alpha)+foreground)
