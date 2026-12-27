"""Camera sheet and tip plots. All figure colours come from the embedded JPEGs."""
from preview import *
ink=(239,234,219)
muted=(167,184,190)
rule=(59,76,85)
night=(21,31,40)
panel=(29,42,52)
gold=(255,181,106)
aqua=(115,212,201)

def sheet(gl):
    sh=Image.new('RGB',(1600,2470),night);d=ImageDraw.Draw(sh)
    def txt(x,y,s,size,col=ink,anchor='lm',spacing=0,bold=False):
        # Use the embedded FreeType font in Pillow, so no fonts are required.
        font=ImageFont.load_default(size=size*3)
        W=int(sum(font.getlength(c)+spacing*3 for c in s)+12)
        H=int(size*4.7)
        mask=Image.new('L',(W,H)); g=ImageDraw.Draw(mask)
        u=4
        for c in s:
            g.text((u,H*.5),c,anchor='lm',font=font,fill=255,stroke_width=int(bold))
            u+=font.getlength(c)+spacing*3
        mask=mask.resize((W//3,H//3),Image.Resampling.LANCZOS)
        xx=round(x-{'l':0,'m':.5,'r':1}[anchor[0]]*mask.width)
        sh.paste(col,(xx,round(y-mask.height*.5)),mask)
    def line(x,y,x1,y1,col=rule,w=1):d.line((x,y,x1,y1),col,width=w)
    def pose(n,t):return list(meshes(gl,n,t,gl.pose(n,t)))
    def place(items,az,el,x,y,w,h,floor=.93,scale=None,bg=night,aa=3):
        im=render(items,az,el,w,h,bg=bg,floor=floor,scale=scale,aa=aa,margin=.93)
        sh.paste(im,(x,y))
    def strip(n,ts,az,el,y,h,bg):
        allitems=[pose(n,t) for t in ts]
        M=camera(az,el)
        pts=[np.concatenate([p for p,_,_ in items])@M for items in allitems]
        width=np.array([np.ptp(p[:,0]) for p in pts])
        scale=min((1512-12*13)/width.sum(),(h-44)/max(-p[:,1].min() for p in pts),
                  29/max(.05,max(p[:,1].max() for p in pts)))
        margins=(1512-scale*width.sum())/12
        X=np.rint(np.cumsum(np.r_[44,width*scale+margins])).astype(int)
        for i,(items,t) in enumerate(zip(allitems,ts)):
            a,b=X[i:i+2];w=int(b-a)
            place(items,az,el,int(a),y,w,h,(h-31)/h,scale=scale,bg=bg,aa=4)
            col=theme if HIT[n][0]<=t<=HIT[n][1] else muted
            line(a+6,y+h-13,b-6,y+h-13,theme if col==theme else rule,2 if col==theme else 1)
            txt((a+b)/2,y+h+5,'%0.3f'%t,13,col,'mm',.7)
    def trajectory(n,tx,ty,w,h,col):
        # side elevation of the actual attachment transformed into game space
        times=np.linspace(0,DUR[n],361)
        points=[]
        for t in times:
            f=gl.pose(n,t)
            end=v(0,.17,.16) if n==IRON else (v(0,1.24,.013) if .48<=t<=.7 else v(0,.611,.479))
            p=f.pos('gripR')+travel(n,t)*Y+grip(f)@end
            points.append((p[1],p[2]))
        P=np.array(points)
        minx=min(P[:,0].min(),0); maxx=P[:,0].max()
        sc=min((w-35)/(maxx-minx),(h-20)/P[:,1].max())
        def coord(x,z):return (int(tx+(w-sc*(maxx-minx))*.5+(x-minx)*sc),int(ty+h-z*sc))
        for j in np.arange(.0,2.6,.5):
            if j*sc<h:line(*coord(minx,j),*coord(maxx,j),rule)
        for j in np.arange(0,maxx,.5):line(*coord(j,0),*coord(j,(h-9)/sc),rule)
        for i,(p,q) in enumerate(zip(P[:-1],P[1:])):
            hit=HIT[n][0]<=times[i]<=HIT[n][1]
            if norm(p-q)>.2:continue
            line(*coord(*p),*coord(*q),col if hit else (147,170,178),4 if hit else 2)
        for t,p in zip(times[::12],P[::12]):
            x,y=coord(*p);rad=3 if HIT[n][0]<=t<=HIT[n][1] else 2
            d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=col if rad==3 else ink)
        x,y=coord(*(P[-1]))
        d.ellipse((x-4,y-4,x+4,y+4),fill=night,outline=ink,width=2)
    # Turnaround
    txt(42,54,'OWN STREET',42,ink,spacing=3,bold=True)
    txt(1558,54,'HEAVY ATTACKS     /     30 FPS',17,muted,'rm',2)
    line(44,100,1555,100)
    for j,(label,az,el) in enumerate([('FRONT',180,2),('RIGHT',-90,2),('BACK',0,2),('THREE QUARTERS',-135,7)]):
        x=44+308*j
        place(pose(IRON,0),az,el,x,117,308,337,scale=174)
        txt(x+154,470,label,14,muted,'mm',2)
    line(1293,147,1293,436)
    items=[]
    for m in props[IRON].meshes.values():
        p=m['P']@np.diag([-1,1,-1])+Z*.16
        items.append((p,m,texture(props[IRON])))
    place(items,-122,19,1310,194,245,205,floor=.80,scale=745)
    txt(1432,425,'SMOOTHING IRON',13,gold,'mm',1.65)
    for j,n in enumerate(DUR):
        theme=gold if n==IRON else aqua
        y=515+j*960
        d.rectangle((0,y,1599,y+407),fill=panel)
        line(44,y,1555,y,theme,2)
        txt(44,y+42,'0'+str(j+1),24,theme,spacing=1,bold=True)
        txt(108,y+42,n,33,ink,bold=True)
        a,b=HOLD[n];s,e=HIT[n]
        txt(1558,y+44,f'HOLD   {a:.2f} - {b:.2f} s         HIT   {s:.2f} - {e:.2f} s         TOTAL   {DUR[n]:.2f} s',16,theme,'rm',1)
        shots=([(.36,-147,6,'LOAD'),(.56,-55,4,'LIFT'),(.63,-92,5,'DROP'),(.87,-117,8,'PRESS')] if n==IRON else
               [(.19,-133,7,'ORBIT'),(.40,-58,5,'DRAW'),(.57,-96,4,'SNAP'),(.90,-100,2,'LEVEL')])
        x=42
        for (t,az,el,label),w in zip(shots,[280,268,342,286]):
            place(pose(n,t),az,el,x,y+76,w,276,.912,bg=panel,aa=4)
            txt(x+w/2,y+368,label+'   %.2f'%t,15,ink,'mm',1.4)
            x+=w
        line(1225,y+97,1225,y+369,rule)
        trajectory(n,1255,y+88,285,242,theme)
        txt(1397,y+368,'IRON POINT' if n==IRON else 'PAN PATH',15,theme,'mm',1.6)
        ts=np.linspace(0,DUR[n],12)
        for title,az,el,dy in [('SIDE',-90,1,438),('REAR',-28,12,690)]:
            txt(44,y+dy,title,14,theme,spacing=2,bold=True)
            line(120,y+dy,1555,y+dy)
            strip(n,ts,az,el,y+dy+14,204,night)
    sh.save('out/sheet.png')
    sh.resize((960,1482),Image.Resampling.LANCZOS).save('tmp/sheet_check.png')
if __name__=='__main__':sheet(File('out/sw-own-street.glb'))
