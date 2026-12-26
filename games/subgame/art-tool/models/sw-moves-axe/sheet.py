"""Orthographic, supersampled software renders of the exported triangle skin and socket."""
from pictures import *
from prop import axe,mount,basis
from bake import duration,blows,loops,steps,windows,output
from PIL import ImageFilter
from functools import lru_cache
ink=(31,50,57);slate=(81,104,107);ember=(174,72,38)
ivory=(249,248,244);mint=(233,239,237);sep=(183,198,194)
@lru_cache(None)
def font(size,weight):
    try:return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',size,index=weight)
    except:return ImageFont.load_default(size)
def text(im,x,y,s,sz=16,weight=2,color=ink,anchor='lm'):
    ImageDraw.Draw(im).text((x,y),s,font=font(sz,weight),fill=color,anchor=anchor)
def tile(gl,f,w,h,s,a,v,off,base,bg,sup=3):
    pic=frame(gl,f,w,h,s,a,v,off,base,bg,sup=sup)
    cam=camera(a,v)
    mask=Image.new('L',(w,h))
    draw=ImageDraw.Draw(mask)
    for k in sides:
        foot=f.pos('foot'+k)+f.rot('foot'+k)@np.array([0,.05,-.08])
        x,y,_=foot@cam
        x=w/2+(x-off)*s;y=h-base*s+(y+foot[2])*s
        w0=s*(.084+.065*abs(sin(radians(a))));h0=s*.017
        draw.ellipse((x-w0,y-h0,x+w0,y+h0),fill=int(38*sat(1-.95*foot[2])))
    mask=mask.filter(ImageFilter.GaussianBlur(float(.021*s)))
    ok=(np.asarray(pic)==bg).all(2)
    return Image.composite(Image.new('RGB',(w,h),ink),pic,Image.fromarray(np.array(mask)*ok))
def strip(gl,n,a,index,height=249):
    bg=(ivory,mint)[index%2]
    w=1600
    im=Image.new('RGB',(w,height),bg)
    d=ImageDraw.Draw(im)
    times=np.linspace(0,duration[n],12,endpoint=n not in loops)
    fs=[gl.pose('axe-'+n,t) for t in times]
    # Each cel keeps its scale. Space wider poses from their projected bounds.
    coords=np.array([np.r_[points(gl.meshes[0],f),axe(f)[0]]@camera(a) for f in fs])
    left=coords[:,:,0].min(1);right=coords[:,:,0].max(1)
    tall=-coords[:,:,1].min()
    scale=min((height-62)/tall, (w-2*25-12*13)/(right-left).sum(),104)
    origin=height-16
    gaps=(w-2*25-(right-left).sum()*scale)/12
    anchor=25
    for j,f in enumerate(fs):
        next=anchor+gaps+(right[j]-left[j])*scale
        mid=(right[j]+left[j])/2
        tw=round(next)-round(anchor)
        im.paste(tile(gl,f,tw,height-39,scale,a,0,mid,16/scale,bg,4),(round(anchor),39))
        if a==0:mark='REAR'
        else:mark='SIDE'
        anchor=next
    accent=(ember if n in blows else (43,103,104))
    d.rectangle((28,12,32,31),fill=accent)
    text(im,46,22,f'{list(duration).index(n)+1:02}',16,0,accent)
    text(im,88,21,'axe-'+n,22,0)
    text(im,321,22,mark,14,0,slate)
    text(im,401,22,'%.2f s'%duration[n],16,2,slate)
    if n in steps:
        text(im,524,22,'%.1f m  /  %.2f–%.2f s'%steps[n],15,5,slate)
    event=''
    if n in blows:
        A,B=windows[n]
        event=('HIT   %.2f–%.2f s'%(A,B)) if n not in ('kill','backstab') else 'CONTACT   %.2f s'%B
    elif n=='toss':event='RELEASE   0.30 s'
    else:event='LOOP'
    text(im,1125,22,event,14,0,accent,'rm')
    u0,u1=1161,1568
    d.line((u0,22,u1,22),fill=sep,width=2)
    def time_x(t):return u0+round((u1-u0)*t/duration[n])
    for t in times:
        x=time_x(t)
        d.ellipse((x-2,20,x+2,24),fill=slate)
    if n in blows[:7]:d.line((time_x(A),22,time_x(B),22),fill=ember,width=5)
    elif n in blows or n=='toss':
        x=time_x(.30 if n=='toss' else B)
        d.ellipse((x-5,17,x+5,27),fill=ember)
    d.line((26,origin+1,1574,origin+1),fill=sep,width=1)
    return im
def header(gl):
    im=Image.new('RGB',(1600,615),ivory)
    dr=ImageDraw.Draw(im)
    dr.rectangle((0,0,1600,90),fill=ink)
    text(im,36,46,'One-handed axe',43,0,ivory)
    text(im,1560,46,'20 ACTIONS      /      30 FPS      /      IN PLACE',17,2,(210,227,222),'rm')
    f=gl.pose('axe-ready',0)
    for j,(a,label) in enumerate(zip((180,-90,0,137),('FRONT','SIDE','BACK','THREE QUARTERS'))):
        x=12+j*337
        im.paste(tile(gl,f,337,457,212 if j==3 else 217,a,10 if j==3 else 0,0,.098 if j==3 else .075,ivory,4),(x,98))
        text(im,x+168,580,label,15,2,slate,'mm')
    dr.line((1362,136,1362,563),fill=sep,width=2)
    # isolate the same temporary prop for a profile inset
    import copy
    empty=copy.copy(gl)
    empty.meshes=[(np.empty((0,3)),np.empty((0,len(bones))),np.empty((0,3),'i'),np.empty((0,2)))]
    prop=Frame()
    prop.d['gripR']=v(0,0,.16),np.stack((-X,Z,Y),1)@basis.T
    im.paste(frame(empty,prop,210,316,308,-90,0,.016,.07,ivory,sup=4),(1374,150))
    text(im,1479,486,'gripR',21,0,ink,'mm')
    text(im,1479,518,'PREVIEW ONLY',13,2,slate,'mm')
    return im
def sheet(gl):
    setup(gl)
    rows=[header(gl)]
    for n in duration:
        for a in ([-90,0] if n in blows[:4] else [-90]):
            rows.append(strip(gl,n,a,len(rows),260 if n in blows else 235))
    im=Image.new('RGB',(1600,sum(r.height for r in rows)))
    y=0
    for row in rows:im.paste(row,(0,y));y+=row.height
    im.save('out/sheet.png')
    im.crop((0,0,1600,1655)).save('tmp/top.png')
    im.resize((800,im.height//2),Image.Resampling.LANCZOS).save('tmp/contact.png')
if __name__=='__main__':sheet(Glb(output))
