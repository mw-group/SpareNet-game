"""Print an unlit orthographic action sheet directly from the published GLB."""
from film import *
from choreography import titles,dur,hit,step
dark=(23,36,48); light=(245,239,220); gold=(255,183,100); cyan=(132,211,212)
soft=(173,195,205); field=(73,92,108); field2=(63,82,99)
def label(d,x,y,s,size,col=light,bold=0,anchor='lm',spacing=0):
    font=ImageFont.load_default(size)
    if spacing:
        for c in s:
            d.text((x,y),c,col,font,anchor=anchor,stroke_width=bold)
            x+=font.getlength(c)+spacing
    else:d.text((x,y),s,col,font,anchor=anchor,stroke_width=bold)
def picture(gl,seq,w,h,angles,bg,ss=3,anchor=True,modelScale=None,arc=None):
    M=camera(*angles);W,H=w*ss,h*ss
    bbox=np.array([[(np.concatenate(m)@M.T).min(0),(np.concatenate(m)@M.T).max(0)] for m in seq])
    x0,x1=bbox[:,0,0].min(),bbox[:,1,0].max()
    y0,y1=bbox[:,0,1].min(),bbox[:,1,1].max()
    scale=ss*(modelScale or min((w-9)/(x1-x0),(h-12)/(y1-y0)))
    off=np.array([W/2-(x0+x1)*.5*scale,H/2-(y1+y0)*.5*scale])
    row=Image.new('RGB',(w*len(seq),h),bg)
    for j,m in enumerate(seq):
        p=off.copy()
        sub=render(gl,m,M,W,H,p,scale,bg)
        d=ImageDraw.Draw(sub)
        if anchor:
            k=round(p[1]+ss*.66)
            d.line((3*ss,k,W-3*ss,k),fill=tuple(v+18 for v in bg),width=ss)
            r=1*ss
            d.ellipse((p[0]-r,k-r,p[0]+r,k+r),fill=soft)
        if arc is not None:
            pts=(arc@M.T)[:,:2]*scale+p
            for ix,(a,b) in enumerate(zip(pts,pts[1:])):
                if ix%3==0:continue
                if 2*ss<min(a[0],b[0])<W-2*ss and 2*ss<min(a[1],b[1])<H-2*ss:
                    d.line((*a,*b),fill=(199,159,104),width=max(1,int(.64*ss)))
        row.paste(sub.resize((w,h),Image.Resampling.LANCZOS),(j*w,0))
    return row
def sheet():
    gl=Source('out/sw-moves-coatstand.glb')
    W=1600
    out=Image.new('RGB',(W,3200),dark);d=ImageDraw.Draw(out)
    def band(y,h,bg):d.rectangle((0,y,W,y+h-1),bg)
    label(d,33,40,'COAT STAND',37,light,1,spacing=2)
    label(d,343,41,'MOTION STUDY',18,cyan,0,spacing=3)
    label(d,1565,41,'08  ACTIONS     /     30  FPS     /     1.80 m     +     2.30 m',17,soft,anchor='rm')
    band(78,324,field)
    g=gl.sample(titles[0],0)
    for x,w,theta,s in [(0,220,180,'FRONT'),(220,414,-90,'SIDE'),(634,208,0,'BACK'),(842,312,-37,'REAR  3/4')]:
        img=picture(gl,[g],w,284,(theta,5 if theta==-37 else 0),field,ss=3,modelScale=155,anchor=False)
        out.paste(img,(x,85));label(d,x+w/2,380,s,14,light,anchor='mm')
    # A separate, smaller orthographic profile of the rigid attachment.
    d.line((1163,107,1163,370),fill=(95,118,132))
    label(d,1203,129,'RIGHT GRIP',19,light,1,spacing=2)
    label(d,1203,161,'Five hooks   /   0.60 m behind the fist',16,(215,226,227))
    parts=[np.empty((0,3)),pole]
    def prop(a):
        m=gl.meshes;gl.meshes=[m[1]]
        im=picture(gl,[[pole]],370,130,a,field,4,False)
        gl.meshes=m
        return im
    out.paste(prop((-90,4)),(1198,180))
    d.line((1210,322,1554,322),fill=soft,width=1)
    for x in [1210,1300,1554]:d.line((x,316,x,328),fill=light,width=2)
    label(d,1300,348,'gripR',16,cyan,anchor='mm')
    label(d,1554,348,'1.70 m',16,light,anchor='rm')
    label(d,28,428,'SIDE VIEW     /     12 EVEN SAMPLES',15,soft,spacing=1)
    label(d,1570,428,'GOLD    Contact window        /        Dotted curve    Crown path from above',16,gold,anchor='rm')
    y=455
    for i,n in enumerate(titles):
        seq=[gl.sample(n,t) for t in np.linspace(0,dur[i],12)]
        band(y,43,(35,50,65))
        label(d,26,y+21,'%02d'%(i+1),16,cyan,1)
        label(d,78,y+21,n,22,light,1)
        label(d,402,y+21,'%.2f s'%dur[i],18,light)
        if i<5:
            label(d,561,y+21,'STEP   %.2f m    /    %.2f - %.2f s'%(step[i][2],*step[i][:2]),16,soft)
        if i==3:label(d,981,y+21,'CATCH    0.10 - 0.50 s',16,cyan)
        if i<7: label(d,1569,y+21,'HIT    %.2f - %.2f s'%hit[i],17,gold,anchor='rm')
        else:label(d,1569,y+21,'LOOP    /    LEFT GRIP',17,cyan,anchor='rm')
        y+=43
        h=[110,105,110,107,109,109,127,165][i]
        band(y,h+8,field)
        row=picture(gl,seq,132,h,(-90,0),field,ss=4,anchor=i!=7)
        out.paste(row,(8,y+5))
        d.line((74,y+4,1526,y+4),fill=(103,128,142))
        if i<7:d.line((74+1452*hit[i][0]/dur[i],y+4,74+1452*hit[i][1]/dur[i],y+4),fill=gold,width=3)
        for j in range(12):
            x=74+132*j
            d.ellipse((x-2,y+2,x+2,y+6),fill=gold if i<7 and hit[i][0]<=dur[i]*j/11<=hit[i][1] else soft)
        y+=h+8
        if i in (0,2,5):
            path=[]
            for t in np.linspace(*hit[i],97):
                f=gl.frame(n,t)
                path.append(f.pos('gripR')+1.696*direction(f))
            band(y,144,field2)
            row=picture(gl,seq,132,144,(0,90),field2,ss=4,anchor=False,arc=np.array(path))
            out.paste(row,(8,y));y+=144
        y+=6
    out.crop((0,0,W,y+9)).save('out/sheet.png')
if __name__=='__main__':sheet()
