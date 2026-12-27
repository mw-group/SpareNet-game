"""Unlit contact sheet. No scene lights or baked pictures of poses are used.
The software scan converter samples the shipped atlas on the skinned triangles.
"""
from review import *
from PIL import ImageOps
clothbones()
m=Model(out)
ss=3
ink='#19252e';blue='#416384';copper='#ab593d';grey='#586a76'
line='#bec9cd';light='#dce1e4'
def render_sheet():
    sizes=[]
    for name,(ts,_) in m.clips.items():
        samples=[m.pose(name,t) for t in np.linspace(0,ts[-1],12)]
        p=np.concatenate([m.deform(f) for f in samples])
        side=[]
        for axis in (1,0):
            mn=p[:,axis].min();mx=p[:,axis].max()
            scale=min(115. if name!='waits' else 139.,118/(mx-mn))
            height=int(np.ceil(p[:,2].max()*scale+14))
            side.append((scale,height,(mx+mn)*.5))
        sizes.append((name,samples,side))
    height=264+sum(88+arr[0][1]+arr[1][1] for _,_,arr in sizes)+36
    paper=Image.new('RGB',(1600*ss,height*ss),'white')
    d=ImageDraw.Draw(paper)
    def text(x,y,s,sz,c=ink,a='ls',bold=0):
        f=ImageFont.load_default(size=round(sz*ss))
        d.text((ss*x,ss*y),s,fill=c,font=f,anchor=a,stroke_width=bold,stroke_fill=c)
    def rule(x,y,x2,y2,col=line,w=1):
        d.line(tuple(round(j*ss) for j in (x,y,x2,y2)),fill=col,width=round(w*ss))
    def still(name,t,x,y,w,h,az,el=3):
        f=m.pose(name,t)
        p=m.deform(f)
        R=yaw(az)@pitch(-el)
        P=np.einsum('ij,jk->ik',p,R)
        centre=R@((P.max(0)+P.min(0))*.5)
        scale=min((h-3)/np.ptp(P[:,2]),(w-3)/np.ptp(P[:,0]))
        picture=render(m,f,(w*ss,h*ss),az,el,ss*scale,centre)
        paper.paste(picture,((x-w//2)*ss,y*ss))
    text(42,68,'S W    /    M O T I O N    S H E E T',15,blue,bold=1)
    text(38,154,'Shadow',86,ink,bold=3)
    text(44,201,'5 clips     /     30 fps     /     unarmed',21,grey)
    still('asks',36,587,17,216,207,51)
    still('lifts',81,828,17,216,207,130,10)
    text(587,245,'asks    1.20 s',16,grey,'ms')
    text(828,245,'lifts    2.70 s',16,grey,'ms')
    rule(986,32,986,244)
    for i,(az,label) in enumerate([(0,'Front'),(90,'Side'),(180,'Back'),(40,'Three-quarter')]):
        x=1062+i*142
        still('lifts',0,x,38,114,177,az)
        text(x,245,label,16,grey,'ms')
    y=264
    for j,(name,samples,rows) in enumerate(sizes):
        rule(40,y,1560,y,ink,1.35)
        rule(40,y,78,y,copper,3.4)
        text(41,y+39,'%02d'%(j+1),19,copper,bold=1)
        text(90,y+40,name,34,ink,bold=1)
        text(1190,y+38,'LOOP' if name in ('asks-on','waits') else 'ONCE',16,blue,'rs',1)
        text(1367,y+38,'%d frames'%m.clips[name][0][-1],18,grey,'rs')
        text(1559,y+38,'%.2f s'%(m.clips[name][0][-1]/30),23,ink,'rs',1)
        y+=51
        for idx,(scale,h,mid) in enumerate(rows):
            for i,f in enumerate(samples):
                c=(0,mid,(h/2-5)/scale) if idx==0 else (mid,0,(h/2-5)/scale)
                pose=render(m,f,(126*ss,h*ss),90 if not idx else 0,0,scale*ss,c,idx==1)
                paper.paste(pose,((44+i*126)*ss,y*ss))
            y+=h
            if not idx:
                rule(44,y,1556,y,light)
                for i in range(13):
                    x=44+i*126
                    rule(x,y-4,x,y+4,line)
                y+=9
        y+=28
    rule(40,y-8,1560,y-8,ink)
    text(42,y+19,'Profile in colour    /    Front in silhouette',16,grey)
    text(1558,y+19,'12 evenly spaced samples per clip',16,grey,'rs')
    paper=paper.resize((1600,height),Image.Resampling.LANCZOS)
    paper.save('out/sheet.png')
    print('Saved contact sheet',paper.size)
if __name__=='__main__':render_sheet()
