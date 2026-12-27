"""Render and inspect the new GLB, independent of the Blender rig."""
from checkmotion import *
from functools import lru_cache
game=Game('out/sw-moves-linked.glb')
def read(name,t,hide=True):
    ix=int(np.argmin(abs(game.clips[name][0]*30-t)))
    mask=hide and hidden(name,t)
    v,f,q=game.read('release' if mask else name,ix,game.pose(name,ix))
    if not mask:
        track=game.clips[name][1].get((game.ids['lower'],'translation'))
        if track is not None:v[:1896]+=track[ix]@conv
    return v,f,q
def sample(n):return np.rint(np.linspace(0,clips[n],12)).astype(int)
black='#202421';linen='#e1dccf';light='#f1eee4';rust='#99432c';taupe='#c6bfb0';grey='#777365'
@lru_cache(None)
def font(f,s):
    return ImageFont.truetype(f,s)
def typeat(im,x,y,txt,sz=18,face='Avenir',col=black,anchor='lm',sp=0):
    ft=font(face,sz)
    dr=ImageDraw.Draw(im)
    if not sp:
        dr.text((x,y),txt,font=ft,fill=col,anchor=anchor)
        return
    width=sum(ft.getlength(c) for c in txt)+sp*(len(txt)-1)
    if anchor[0]=='m':x-=width/2
    if anchor[0]=='r':x-=width
    for c in txt:
        dr.text((round(x),y),c,font=ft,fill=col,anchor='lm')
        x+=ft.getlength(c)+sp
def stage(d,size,ang,ppm,ctr,aa=2,persp=False,camdist=6.0):
    if persp:
        # Hero's mark is at z +2.50. Lens is well above his 1.80 m head.
        eye=V(.0,-camdist,6.49)
        aim=V(0,0,4.83)
        a=atan2((eye-aim)[2],camdist)
        return portrait(d,size,ppm,aim,ang,aa,pitch=-a*180/pi,dist=norm(eye-aim))
    return portrait(d,size,ppm,ctr,ang,aa)
def paste(im,b,cx,y,col=None):
    im.paste(col or b,(round(cx-b.width/2),y,round(cx-b.width/2)+b.width,y+b.height),b)
def shots(n,scale=1):
    poses=[read(n,t) for t in sample(n)]
    w,h=int(205*scale),int(706*scale)
    img=Image.new('RGB',(12*w,h*3),taupe)
    for k,ang in enumerate((0,90,0)):
        bg=(linen,taupe,'#a39e90')[k]
        ImageDraw.Draw(img).rectangle((0,h*k,w*12,h*(k+1)),fill=bg)
        c=V(0,0,1.07 if n=='die' else 3.78)
        ppm=scale*(98 if n=='die' else 68)
        if n.startswith('reach-'):c[2]=3.3;ppm=scale*63
        if k==1:ppm=min(ppm,scale*52 if n in ('reach-hold','reach-back','pulled','torn') else ppm)
        if k==2:ppm=scale*(40 if n in ('pulled','torn') else 48 if n.startswith('reach-') else 58)
        if n=='die' and k==2:ppm=scale*106
        for j,(d,t) in enumerate(zip(poses,sample(n))):
            if k==2:
                eye=V(.22,-4.6,6.27)
                aim=V(0,0,5.05 if n!='die' else 1.16)
                theta=atan2(eye[2]-aim[2],4.6)
                pic=portrait(d,(w,h-35),ppm,aim,2.8,2,pitch=-theta*180/pi,dist=norm(eye-aim))
            else:
                c[1]=(d[0][:,1].max()+d[0][:,1].min())/2 if k==1 and n in ('torn','pulled') else 0
                pic=stage(d,(w,h-35),ang,ppm,c,2)
            paste(img,pic,w*(j+.5),h*k)
            typeat(img,w*(j+.5),h*(k+1)-20,'%02d'%t,14,'Menlo',black,'mm')
    img.save('tmp/'+n+'-review.jpg',quality=95)
    return img
def strips():
    for i in range(0,12,2):
        im=Image.new('RGB',(1332,2292),linen)
        for j,n in enumerate(list(clips)[i:i+2]):
            q=shots(n)
            im.paste(q.resize((1332,1146),Image.Resampling.LANCZOS),(0,j*1146))
        im.save('tmp/review%d.jpg'%(i//2),quality=92)
def warnings():
    im=Image.new('RGB',(1600,672),light)
    for j,(n,t,txt) in enumerate([('reach',0,'HANGS'),('reach',23,'REACH'),('clap',17,'CLAP')]):
        d=read(n,t)
        for x,tilt in ((144,False),(397,True)):
            b=stage(d,(249,599),0,71,(0,0,4.05),4,tilt,6)
            paste(im,b,x+526*j,13,'black')
        typeat(im,268+526*j,637,txt,19,'Avenir',black,'mm',3)
    im.save('tmp/warnings.png')
    return im
def sheet():
    out=Image.new('RGB',(1600,10200),linen)
    dr=ImageDraw.Draw(out)
    def rect(x,y,w,h,c):dr.rectangle((x,y,x+w-1,y+h-1),fill=c)
    def bar(y,title,subtitle):
        rect(0,y,1600,52,black)
        typeat(out,29,y+26,title,19,'Avenir',light,'lm',3)
        typeat(out,1572,y+26,subtitle,16,'Avenir',linen,'rm',2)
    rect(0,0,1600,128,black)
    typeat(out,31,65,'The Hand-over-Hand',73,'Baskerville',light)
    typeat(out,1563,45,'SW  /  LINKED     +     MOTION STUDIES',19,'Avenir',light,'rm',3)
    typeat(out,1563,85,'12 ACTIONS      30 FPS      45 BONES',16,'Menlo',taupe,'rm',2)
    y=128
    d=read('reach',0)
    rect(0,y,1600,1504,taupe)
    for i,(ang,txt) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(40,'THREE QUARTERS')]):
        x=i*337+169
        b=stage(d,(324,1416),ang,181,(0,0,3.73),3)
        paste(out,b,x,y+16)
        typeat(out,x,y+1468,txt,16,'Avenir',black,'mm',3)
    rect(1346,y,254,1504,'#979283')
    # Unlit face, seen upside down, and the small distant read.
    for j,(n,t,ctr,ang,ppm,label) in enumerate([
         ('open',66,(0,-.18,7.44),-8,481,'OPEN'),('reach',36,(0,-.80,7.67),-9,456,'GRIP')]):
        top=y+j*461
        rect(1346,top,254,461,['#777669','#494c45'][j])
        b=stage(read(n,t),(254,407),ang,ppm,ctr,3)
        paste(out,b,1473,top)
        typeat(out,1473,top+428,label,15,'Avenir',linen,'mm',3)
    rect(1346,y+922,254,582,'#ede8dd')
    b=stage(d,(254,516),0,52,(0,0,4.3),4,True,9)
    paste(out,b,1473,y+936)
    typeat(out,1473,y+1468,'GAME   /   9 M',16,'Avenir',black,'mm',2)
    y+=1504
    bar(y,'HELD WARNINGS','FRONT   /   ABOVE THE HERO AT 6 M');y+=52
    out.paste(warnings(),(0,y));y+=672
    descriptions=['Shoulders rise','The empty catch','Hand over hand','The return','In prayer','The break','Too heavy','The answering wave','Loose end','The thrust','Taking up the slack','The last embrace']
    for i,(n,end) in enumerate(clips.items()):
        data=[read(n,t) for t in sample(n)]
        bg=linen if i%2==0 else taupe
        h=334 if n=='die' else 550
        rect(0,y,1600,55,black);rect(0,y,71,55,rust)
        typeat(out,35,y+28,'%02d'%(i+1),18,'Menlo',light,'mm')
        typeat(out,92,y+26,n,34,'Baskerville',light)
        typeat(out,800,y+28,descriptions[i].upper(),16,'Avenir',taupe,'mm',3)
        hit={'reach':'HIT  1.10–1.35     ','clap':'HIT  0.85–1.00     '}.get(n,'')
        typeat(out,1576,y+27,hit+'%.2f S     %03d F'%(end/30,end),16,'Menlo',light,'rm',1)
        y+=55;rect(0,y,1600,h,bg)
        angle={'reach-hold':32,'reach-back':-28,'killed':49,'torn':-19,'pulled':-13,'rise':34,'hurt':31,'notice':-12,'die':-9}.get(n,0)
        center=V(0,0,3.88)
        if n in ('reach-hold','reach-back'):center[2]=3.27
        if n=='die':center[2]=1.01
        if n in ('open','rise','killed','pulled','torn'):center[2]=4.28
        ppm=min((h-63)/(2*max(np.max(abs(d[0][:,2]-center[2])) for d in data)),83.)
        if n=='clap':ppm=43
        if n in ('reach-hold','reach-back'):ppm=min(47,ppm)
        for j,(t,d) in enumerate(zip(sample(n),data)):
            cx=66+j*(1468/11)
            if n=='clap':cx=71+j*(1458/11)
            size=(200 if n not in ('reach-hold','reach-back') else 234,h-44)
            b=stage(d,size,angle,ppm,center,3)
            paste(out,b,cx,y+5)
            hitframe=(n=='reach' and 33<=t<=40.5 or n=='clap' and 25.5<=t<=30)
            if hitframe:rect(cx-31,y+h-39,62,32,rust)
            typeat(out,cx,y+h-22,'%03d'%t,15,'Menlo',light if hitframe else black,'mm')
        y+=h
    bar(y,'THE HAND-OVER-HAND','BEAM   ± 0.00 M      /      FLOOR   − 8.86 M');y+=52
    out=out.crop((0,0,1600,y))
    out.save('out/sheet.png')
    out.resize((617,round(y*617/1600)),Image.Resampling.LANCZOS).save('tmp/sheet.jpg',quality=94)
if __name__=='__main__':
    if 'sheet' not in sys.argv: strips()
    sheet()
