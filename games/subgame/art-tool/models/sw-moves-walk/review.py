"""Visual checks and final game sheet. No additional lighting."""
from film import *
from steps import period,pose,travel
from PIL import Image, ImageDraw, ImageFont
def stills(id,src=None):
    gl=Game(src) if src else Game()
    studio=Studio(gl)
    w,h=218,245
    cams=[camera(90),camera(180),camera(38,8)]
    def take(n,t):
        return gl.pose(n,t) if src else pose(n,t)
    for i,n in enumerate(period):
        T=period[n]
        fs=[take(n,t) for t in np.linspace(0,T,12,endpoint=False)]
        trail=np.array([take(n,t).tip() for t in np.linspace(0,T,63)])
        v=np.concatenate([np.concatenate(gl.points(f)) for f in fs])
        im=Image.new('RGB',(w*12,3*h),(29,37,48))
        draw=ImageDraw.Draw(im)
        for k,cam in enumerate(cams):
            p=project(v,cam)
            a,b=p[:,0].min(),p[:,0].max()
            cx=(a+b)/2
            scale=min((w-7)/(b-a),(h-25)/(p[:,1].max()-min(0,p[:,1].min())))
            floor=13+max(0,-p[:,1].min())*scale
            base=(k+1)*h-floor
            draw.line((0,base,im.width,base),fill=(58,72,87))
            for j,f in enumerate(fs):
                cell=studio.render(f,cam,scale,w,h,cx,floor)
                im.paste(cell,(w*j,k*h),cell)
                tr=project(trail,cam)
                xy=lambda a:((j+.5)*w+scale*(a[0]-cx),base-scale*a[1])
                draw.line([xy(pt) for pt in tr],fill=(92,118,125))
                x,y=xy(cam@f.tip())
                draw.ellipse((x-1.5,y-1.5,x+1.5,y+1.5),fill=(255,201,96))
            draw.text((5,h*k+6),n,fill='white',font=ImageFont.load_default(size=14))
        im.save('tmp/'+id+'-'+n+'.png')
        print(id,n,flush=True)
def sheet(src):
    gl=Game(src);studio=Studio(gl)
    S=3
    H=173
    top=296
    W=1600
    dark=(21,30,40)
    white=(241,235,218)
    fog=(152,179,194)
    sand=(240,174,106)
    line=(61,78,91)
    out=Image.new('RGB',(W*S,S*(top+10*H+38)),dark)
    d=ImageDraw.Draw(out)
    def label(x,y,text,size,col=white,bold=0,track=0,center=False):
        ft=ImageFont.load_default(size=round(S*size))
        if center:x-=(ft.getlength(text)/S+(len(text)-1)*track)*.5
        for letter in text:
            d.text((round(x*S),round((y+size*.72)*S)),letter,font=ft,fill=col,stroke_width=round(S*bold),stroke_fill=col,anchor='ls')
            x+=ft.getlength(letter)/S+track
    def stroke(x1,y1,x2,y2,col=line,lw=1):
        d.line(tuple(int(S*q) for q in (x1,y1,x2,y2)),col,width=max(1,round(S*lw)))
    def poly(pts,col):
        d.polygon([(x*S,y*S) for x,y in pts],col)
    def put(f,cam,sc,x,y,w,h,cx):
        pic=studio.render(f,cam,sc*S,int(S*w),int(S*h),cx,0,aa=1)
        out.paste(pic,(round((x-w*.5)*S),round((y-h)*S)),pic)
    # Masthead, drawn sword and standing turntable.
    poly([(53,50),(58,39),(63,50),(60,93),(56,93)],sand)
    stroke(46,92,70,92,sand,3)
    stroke(58,94,58,107,sand,3)
    poly([(55,108),(58,104),(61,108),(58,112)],sand)
    label(89,46,'SW   /   MOTION LIBRARY',13,sand,.15,2.5)
    label(86,72,'Sword locomotion',49,white,.54,-1.2)
    label(90,153,'10 LOOPS',14,fog,.12,1.4)
    label(227,153,'30 FPS',14,fog,.12,1.4)
    label(332,153,'IN PLACE',14,fog,.12,1.4)
    stroke(203,151,203,166,line)
    stroke(307,151,307,166,line)
    f=gl.pose('idle',0)
    for az,x,title in [(180,921,'FRONT'),(90,1094,'SIDE'),(0,1267,'BACK'),(40,1440,'REAR  3/4')]:
        cam=camera(az)
        stroke(x-65,201,x+65,201,line)
        put(f,cam,98,x,202,155,195,0)
        label(x,217,title,11,fog,.1,1.7,True)
    stroke(43,257,W-43,257,(100,116,125))
    left,right=185,W-35
    dx=(right-left)/12
    label(44,273,'ACTION',11,fog,.12,1.4)
    for j in range(12):
        x=left+(j+.5)*dx
        label(x,273,f'{j+1:02}',11,fog,.1,1.6,True)
    cam=camera(90)
    for i,n in enumerate(period):
        T=period[n]
        y=top+H*i
        if i%2:
            d.rectangle((0,S*y,W*S,S*(y+H)),(25,35,46))
        label(44,y+35,f'{i+1:02}',12,sand,.14,1.5)
        stroke(72,y+40,98,y+40,sand,.9)
        label(43,y+59,n,22,white,.33,-.45)
        label(44,y+94,'%.2f s'%(T/30),14,fog,.03,.25)
        if n in travel:label(44,y+116,'%.1f m/s'%norm(travel[n]),14,fog,.03,.25)
        fs=[gl.pose(n,t) for t in np.linspace(0,T,12,endpoint=False)]
        pv=[project(np.concatenate(gl.points(f)),cam) for f in fs]
        x0=min(p[:,0].min() for p in pv)
        x1=max(p[:,0].max() for p in pv)
        cx=(x0+x1)*.5
        scale=min(78,(dx-5)/(x1-x0))
        base=y+H*.5+.5*max(p[:,1].max() for p in pv)*scale
        stroke(left+3,base,right-3,base,line,.65)
        for j,f in enumerate(fs):
            x=left+(j+.5)*dx
            if j:stroke(x-.5*dx,base-2.5,x-.5*dx,base+2.5,line,.85)
            put(f,cam,scale,x,base,dx,154,cx)
    stroke(43,top+10*H+6,W-43,top+10*H+6,line)
    out=out.resize((W,out.height//S),Image.Resampling.LANCZOS)
    out.save('out/sheet.png')
if __name__=='__main__':
    if sys.argv[1]=='sheet':sheet(sys.argv[2])
    else:stills(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
