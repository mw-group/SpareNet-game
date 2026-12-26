"""Unlit orthographic review sheet made directly from the baked, round-tripped GLB."""
from inspectposes import *
from PIL import ImageFilter
from functools import lru_cache
S=3;W=1600
paper=(25,35,45);header=(40,55,68);white=(247,241,225);grey=(167,188,202);amber=(255,187,106)
divider=(68,85,98)
@lru_cache(None)
def font(size):return ImageFont.load_default(size*S)
def label(im,x,y,txt,size,col=white,anchor='lm',bold=0,spacing=0):
    draw=ImageDraw.Draw(im)
    if not spacing:
        draw.text((S*x,S*y),txt,fill=col,font=font(size),anchor=anchor,stroke_width=bold)
    else:
        w=sum(font(size).getlength(c) for c in txt)/S+(len(txt)-1)*spacing
        if anchor[0]=='m':x-=w/2
        if anchor[0]=='r':x-=w
        for c in txt:
            draw.text((S*x,S*y),c,fill=col,font=font(size),anchor='lm',stroke_width=bold)
            x+=font(size).getlength(c)/S+spacing
def line(im,x0,y0,x1,y1,color,w=1):
    ImageDraw.Draw(im).line(tuple(round(q*S) for q in (x0,y0,x1,y1)),fill=color,width=max(1,round(S*w)))
def canvas(h,c):
    return np.full((h*S,W*S,3),c,np.uint8),np.full((h*S,W*S),-100.)
def baseline(rgb,x,y,rx,ry,strength):
    a,b,c,d=[int(round(i*S))for i in (x,y,rx,ry)]
    s=rgb[b-d:b+d,a-c:a+c]
    if s.shape[:2]!=(2*d,2*c):return
    yy,xx=np.ogrid[-d:d,-c:c]
    weight=np.maximum(0,1-(yy/d)**2-(xx/c)**2)**2
    s[:]=s*(1-strength*weight[:,:,None])
def place(rgb,z,f,view,x,y,scale,coords=None):
    ps=coords if coords is not None else points(f)
    pp=np.concatenate(ps)@view.T
    x-=scale*(pp[:,0].min()+pp[:,0].max())/2
    assert x+scale*pp[:,0].min()>0 and x+scale*pp[:,0].max()<W and y+scale*pp[:,1].min()>0
    for k in sides:
        p=f.pos('foot'+k)+f.rot('foot'+k)@v(0,.09,-.08)
        u=x+(view@p)[0]*scale
        baseline(rgb,u,y,scale*.186,max(scale*.025,1.6),max(.02,.53-1.5*p[2]))
    p=ps[1]
    if p[:,2].min()<.26:
        xhead=mass(f)@view[0]*scale+x
        baseline(rgb,xhead,y,scale*.27,max(scale*.032,1.8),max(.02,.4-1.6*p[:,2].min()))
    drawview(rgb,z,ps,model,view,scale*S,x*S,y*S)
def head():
    rgb,z=canvas(515,header)
    rgb[0:82*S]=paper
    f=get('light1',0)
    for i,(x,az) in enumerate([(165,0),(479,90),(785,180),(1084,220)]):
        place(rgb,z,f,project(az),x,460,164)
    # Isolated, unmodified prop in its bind frame. Orthographic dressing only.
    view=project(0)@lean(32)@yaw(-16)@pitch(-6)
    prop=weapon.geo[0]['POSITION'][:,[0,2,1]]*[-1,1,1]
    drawview(rgb,z,[prop],[model[1]],view,125*S,1487*S,392*S)
    im=Image.fromarray(rgb)
    label(im,33,39,'MAUL',42,white,bold=2,spacing=3)
    line(im,206,23,206,60,divider)
    label(im,235,41,'MOTION STUDY',17,amber,bold=1,spacing=2.4)
    label(im,1568,41,'8 ACTIONS     /     30 FPS     /     RIGHT HAND',15,grey,'rm',spacing=1.3)
    for x,txt in [(165,'FRONT'),(479,'SIDE'),(785,'BACK'),(1084,'THREE QUARTERS'),(1428,'25 KG')]:
        label(im,x,488,txt,13,grey if x!=1428 else amber,'mm',spacing=2)
    line(im,1270,114,1270,471,divider)
    return im.resize((W,515),Image.Resampling.LANCZOS)
def film(i,n,d):
    ts=np.linspace(0,d,12);frames=[get(n,t) for t in ts]
    coords=[points(f) for f in frames]
    view=project(90)
    widths=np.array([np.ptp(np.concatenate(p)@view[0]) for p in coords])
    height=max((np.concatenate(p)[:,2]).max() for p in coords)
    scale=min(74,(W-72-12*11)/sum(widths))
    gap=(W-72-scale*sum(widths))/11
    base=int(np.ceil(height*scale))+59
    h=base+18
    rgb,z=canvas(h,paper if i%2==0 else (29,40,51))
    x=36
    rgb[base*S:base*S+2,28*S:-28*S]=divider
    for f,ps,w in zip(frames,coords,widths):
        place(rgb,z,f,view,x+w*scale*.5,base,scale,ps)
        x+=w*scale+gap
    im=Image.fromarray(rgb)
    label(im,32,27,'%02d'%(i+1),16,amber,bold=1)
    label(im,80,26,'maul-'+n,23,white,bold=1)
    label(im,1565,27,'%.2f s'%d,17,white,'rm')
    start,end=hits[n]
    if n in ('kill','backstab'):
        start=end=events[n][0]
        hit='CONTACT    %.2f s'%start
    else:hit='HIT    %.2f - %.2f s'%(start,end)
    label(im,1464,26,hit,15,amber,'rm',spacing=.6)
    line(im,1486,17,1486,36,divider)
    # Time ruler with equal subdivisions and true impact interval.
    x0=292;length=935
    line(im,x0,27,x0+length,27,divider,1)
    for x in np.linspace(x0,x0+length,12):
        line(im,x,23,x,31,grey,1)
    line(im,x0+length*start/d-2,27,x0+length*end/d+2,27,amber,4)
    if start==end:
        x=x0+length*start/d
        line(im,x,19,x,35,amber,3)
    return im.resize((W,h),Image.Resampling.LANCZOS)
def render():
    rows=[head()]+[film(i,n,d) for i,(n,d) in enumerate(durations.items())]
    im=Image.new('RGB',(W,sum(r.height for r in rows)));y=0
    for r in rows:im.paste(r,(0,y));y+=r.height
    im.save('out/sheet.png')
    print(im.size)
if __name__=='__main__':render()
