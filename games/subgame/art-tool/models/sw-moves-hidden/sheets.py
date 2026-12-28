"""Unlit frame strips from the published file. Run in ordinary Python with Pillow."""
from render import *
from PIL import Image,ImageDraw,ImageFont
from controls import actions,hits,duration,travel
gl=File('out/sw-moves-hidden.glb')
tex=load_tex(gl)
mesh=arrays(gl)
navy='#13202b';panel='#1c2c3a';ice='#e4e8e5';muted='#9bafbb';gold='#efbd76'
views=[(90,4),(180,0),(36,10),(0,3),(0,90)]
def txt(canvas,x,y,value,size=18,c=ice,anchor='la',stroke=0):
    font=ImageFont.load_default(size)
    ImageDraw.Draw(canvas).text((x,y),value,font=font,fill=c,anchor=anchor,stroke_width=stroke)
def point(f):return f.pos('gripR')+basis(f)@v(1.54,-.034,0)
def strip(gl,i,times):
    n=actions[i];raw=[]
    for j,t in enumerate(times):
        f=gl.pose(n,t/100)
        trail=[point(gl.pose(n,u/100)) for u in np.linspace(times[max(j-1,0)],t,42)]
        raw.append((t,scene(gl,f),np.array(trail)))
    return raw
def posepic(raw,view,w,h,scale=0,floor=False,trail=True,bg=panel,k=2):
    t,p,path=raw;M=camera(*view);a=p@M;b=path@M
    if trail:
        combined=np.vstack([a,b])
    else:combined=a
    lo=np.min(combined,0);hi=np.max(combined,0)
    sx=(w-16)/(hi[0]-lo[0]);sy=(h-18)/(hi[1]-lo[1])
    s=k*min(scale or 1000,sx,sy)
    w*=k;h*=k
    c=v(w/2,h/2,0)-(lo+hi)*s*.5
    if floor and view[1]<=5:c[1]=h-9*k-s*hi[1]
    pix=Image.new('RGB',(w,h),bg);pen=ImageDraw.Draw(pix)
    if floor and view[1]<=5:pen.line((6*k,h-8*k,w-6*k,h-8*k),fill='#354653',width=1)
    if trail and norm(path[0]-path[-1])>.006:
        pts=b*s+c
        for j,(p0,p1) in enumerate(zip(pts,pts[1:])):
            col=tuple(np.round(mix(v(65,74,80),v(248,186,101),j/40)).astype(int))
            pen.line([tuple(p0[:2]),tuple(p1[:2])],fill=col,width=max(1,round(1.2*k)))
        x,y=pts[-1,:2];rad=2*k
        pen.ellipse((x-rad,y-rad,x+rad,y+rad),fill=gold)
    im=Image.fromarray(paint(tex,mesh,a*s+c,w,h))
    pix.paste(im,(0,0),im)
    return pix.resize((w//k,h//k),Image.Resampling.LANCZOS)
def desk(i):
    times=np.linspace(0,duration[i],12)
    raw=strip(gl,i,times)
    pic=Image.new('RGB',(6*318,6*318),navy)
    for row,view in enumerate(views[:3]):
        for j,item in enumerate(raw):
            x=j%6*318;y=row*636+(j//6)*318
            pic.paste(posepic(item,view,316,312),(x,y))
            txt(pic,x+7,y+6,'%.2f'%(item[0]/100),16,muted)
    pic.save('tmp/desk%d.jpg'%i,quality=94)
def detail():
    pic=Image.new('RGB',(1800,1710),navy)
    for i,ts in enumerate([[10,19,30,55,60,65,70,80,86],[6,19,28,38,48,50,55,60,73],[26,37,44,52,62,68,74,81,86]]):
        raw=strip(gl,i,ts)
        for r,view in enumerate([(26,6),(-106,7)]):
            for j,item in enumerate(raw):
                x=j*200;y=570*i+r*285
                pic.paste(posepic(item,view,199,282,trail=False),(x,y))
                txt(pic,x+5,y+4,str(ts[j]),14,muted)
    pic.save('tmp/detail.jpg',quality=95)
def layout():
    W=1600;H=554+3*1710+345
    pic=Image.new('RGB',(W,H),navy);pen=ImageDraw.Draw(pic)
    txt(pic,44,33,'UNWEIGHER',51,ice,stroke=1)
    txt(pic,47,98,'G R E A T   S W O R D      /      0 4    M O T I O N S',16,gold)
    txt(pic,1556,19,'SW    /    HIDDEN',21,ice,'ra')
    txt(pic,1556,92,'30 FPS      /      in place      /      1.54 m to tip',18,muted,'ra')
    pen.line((44,137,1556,137),fill='#39505d',width=2)
    f=gl.pose(actions[0],0);p=scene(gl,f)
    for j,view in enumerate([(180,0),(90,0),(0,0),(38,6)]):
        raw=0,p,np.zeros((1,3))
        pix=posepic(raw,view,375,322,177,True,False,navy,3)
        pic.paste(pix,(44+378*j,154))
        txt(pic,234+j*378,488,['FRONT','PROFILE','BACK','REAR   3/4'][j],15,muted,'ma')
    # Isolated weapon key, orthographic broadside.
    sub=F,np.zeros((len(V),2)),0
    icon=Image.fromarray(paint(tex,sub,V*440+[178,72,0],880,144)).resize((330,54),Image.Resampling.LANCZOS)
    pic.paste(icon,(1210,43),icon)
    for i,title in enumerate(['First cut','Second cut','Full sweep']):
        y=550+i*1710;u,end=hits[i]
        pen.line((44,y,1556,y),fill='#435665',width=1)
        txt(pic,44,y+22,'0'+str(i+1),30,gold)
        txt(pic,110,y+19,title,33,ice)
        txt(pic,1554,y+30,'HIT    %.2f - %.2f s         /         %.2f s'%(u/100,end/100,duration[i]/100),19,gold,'ra')
        raw=strip(gl,i,np.linspace(0,duration[i],12))
        txt(pic,45,y+76,'CONTACT    /    REAR  3/4',16,gold)
        contact=strip(gl,i,np.linspace(u,end,5))
        for j,item in enumerate(contact):
            xx=44+round(j*303.6);py=y+104
            tile=posepic(item,[(-52,10),(31,11),(26,15)][i],298,211,129,False,True,'#243844',3)
            pic.paste(tile,(xx,py))
            txt(pic,xx+7,py+6,'%.3f'%(item[0]/100),15,gold)
            if j==2:
                pen.line((xx,py+210,xx+297,py+210),fill=gold,width=2)
                txt(pic,xx+290,py+6,['3.00 m','3.10 m','3.30 m'][i],15,gold,'ra')
        for a,view in enumerate([(90,0),(0,0),views[4]]):
            yy=y+339+448*a
            txt(pic,45,yy,['PROFILE','FROM BEHIND','OVERHEAD'][a],16,muted)
            for j,item in enumerate(raw):
                xx=44+j%6*253;py=yy+28+204*(j//6)
                tile=posepic(item,view,247,199,105,True,True,panel,3)
                pic.paste(tile,(xx,py))
                col=gold if u<=item[0]<=end else muted
                txt(pic,xx+6,py+5,'%.2f'%(item[0]/100),15,col)
    y=H-340
    pen.line((44,y,1556,y),fill='#435665')
    txt(pic,44,y+22,'04',30,gold)
    txt(pic,110,y+19,'Draw',33,ice)
    txt(pic,1554,y+30,'1.60 s',19,gold,'ra')
    for j,item in enumerate(strip(gl,3,[0,28,55,86,120,160])):
        x=44+j*253
        pic.paste(posepic(item,(126,5),247,199,108,True,False,panel,3),(x,y+74))
        txt(pic,x+6,y+79,'%.2f'%(item[0]/100),15,muted)
    txt(pic,44,H-48,'Gold traces the tip since the preceding pose.     /     Times in seconds.',17,gold)
    txt(pic,1556,H-48,'SW    /    01 / 01',17,muted,'ra')
    pic.save('out/sheet.png')
if __name__=='__main__':
    for i in range(4):desk(i)
    detail()
    layout()
