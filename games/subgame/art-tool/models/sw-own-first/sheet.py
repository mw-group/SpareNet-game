"""Unlit atlas proof, printed directly from the delivered GLB."""
from review import *
from check import prop
from math import floor
ink='#16313e';muted='#455f6c';orange='#b24c2f';light='#f7f7f1';accent='#ffc698'
paper=(235,239,237);stage=(213,224,228);line='#bccdd0'
@lru_cache(None)
def font(size):return ImageFont.load_default(size=size)
def txt(x,y,msg,size=16,fill=ink,align='lm',bold=0):
    draw.text((int(x),int(y)),msg,font=font(size),fill=fill,anchor=align,stroke_width=bold,stroke_fill=fill)
def rule(x1,x2,y,col=line):draw.line((x1,y,x2,y),col,1)
def bounds(items):
    p=np.concatenate([a for a,_,_ in items])
    return p.min(0),p.max(0)
def portrait(items,rect,bg,s=None):
    x,y,w,h=rect
    p0,p1=bounds(items)
    if s is None:s=min((w-14)/(p1[0]-p0[0]),(h-14)/(p1[1]-p0[1]))
    ground=max(6,round((h-s*(p1[1]-p0[1]))*.5+max(0,p1[1]*s)))
    im=render(items,w,h,scale=s,bg=bg,aa=3,ground=ground)
    board.paste(im,(x,y))
def film(y,i,az,el,legend,maxscale):
    n,d=list(clips.items())[i]
    times=np.linspace(0,d,12)
    shots=[view(scene(gl,n,t,wp[i]),az,el) for t in times]
    limits=[bounds(vs) for vs in shots]
    span=sum(b[0]-a[0] for a,b in limits)
    s=min(1354/span,maxscale)
    offset=max(max(b[1],0) for a,b in limits)*s
    h=int(np.ceil(offset-min(a[1] for a,b in limits)*s))+14
    spacing=(1520-s*span)/12
    cursor=40
    txt(40,y+15,legend,14,muted,bold=0)
    rule(126,1559,y+15)
    for j,(t,items,(lo,hi)) in enumerate(zip(times,shots,limits)):
        end=cursor+spacing+s*(hi[0]-lo[0]);w=round(end)-round(cursor)
        # Same ground, same lens, adaptive spacing for long weapons.
        pic=render(items,w,h,s,paper,3,ground=round(offset)+7)
        board.paste(pic,(round(cursor),y+30))
        x=(cursor+end)*.5
        txt(x,y+h+44,'%0.3f'%t,14,muted,'mm')
        cursor=end
    return y+h+68
def trajectory(i,rect):
    x,y,w,h=rect
    n,d=list(clips.items())[i]
    a,b=[(.24,.657),(.6,1.12),(0,.42)][i]
    ts=np.linspace(a,b,121)
    P=np.array([prop(gl.pose(n,t),i) for t in ts])
    u,v=(P[:,0],-P[:,1]) if i==0 else (P[:,1],-P[:,2])
    lo=min(min(u),0);hi=max(max(u),.05);top=min(min(v),0);bottom=max(max(v),0)
    s=min((w-58)/(hi-lo),(h-50)/(bottom-top))
    ox=x+w/2-(hi+lo)*s/2;oy=y+h/2-(top+bottom)*s/2
    coords=list(zip(u*s+ox,v*s+oy))
    draw.line((x+12,oy,x+w-12,oy),'#91aab2',1)
    if i==0:draw.line((ox,y+10,ox,y+h-10),'#91aab2',1)
    draw.ellipse((ox-4,oy-4,ox+4,oy+4),ink)
    first,last=[(.46,.58),(.92,1.04),(.32,.42)][i]
    for j,(p,q) in enumerate(zip(coords,coords[1:])):
        draw.line((p,q),orange if first<=ts[j]<=last else muted,3)
    for j in range(0,121,10):
        px,py=coords[j];r=5 if j in (0,120) else 3
        draw.ellipse((px-r,py-r,px+r,py+r),fill=orange if first<=ts[j]<=last else ink,outline=stage,width=1)
    px,py=coords[-1];tx,ty=coords[-3]
    d=unit(np.array([px-tx,py-ty]));a=np.array([px,py])
    draw.polygon([tuple(a+d*9),tuple(a-d*5+np.array([-d[1],d[0]])*6),tuple(a-d*5-np.array([-d[1],d[0]])*6)],ink)
def printsheet(a):
    global gl,wp,board,draw
    gl=a;wp=[Asset('refs/sw-'+n+'.glb') for n in weapons]
    board=Image.new('RGB',(1600,5000),paper);draw=ImageDraw.Draw(board)
    draw.rectangle((0,0,1599,349),fill=stage)
    txt(40,51,'Heavy attacks',44,ink,bold=1)
    txt(42,100,'3 ACTIONS     /     30 FPS',16,muted)
    rule(42,336,134,'#a1bac2')
    m=wp[0].meshes[0]
    profile=view([(m['P'],m,texture(wp[0]))],90,0)
    portrait(profile,(34,168,292,88),stage)
    txt(42,298,'ROPE KNIFE     /     0.50 m',16,ink)
    stand=scene(gl,'shears-heavy',0,wp[0])
    for j,(az,tag) in enumerate([(0,'FRONT'),(90,'SIDE'),(180,'BACK'),(137,'THREE QUARTERS')]):
        x=360+j*302
        portrait(view(stand,az,2),(x,18,302,284),stage,153)
        txt(x+151,319,tag,15,muted,'mm')
    y=350
    for i,(n,d) in enumerate(clips.items()):
        draw.rectangle((0,y,1599,y+66),fill=ink)
        txt(40,y+31,'0%d'%(i+1),22,accent)
        txt(100,y+31,n,31,light,bold=1)
        txt(1025,y+32,['2.60 m   STEP','0.80 m   STEP','NO STEP'][i],17,light,'rm')
        txt(1380,y+32,['HIT    0.46 - 0.58 s','HIT    0.92 - 1.04 s','RELEASE    0.42 s'][i],19,accent,'rm')
        txt(1558,y+31,'%.2f s'%d,23,light,'rm')
        y+=67
        H=[292,346,293][i]
        draw.rectangle((0,y,1599,y+H),fill=stage)
        trajectory(i,(42,y+8,313,H-58))
        txt(197,y+H-28,'TIP PATH    /    '+['TOP','SIDE','SIDE'][i],15,muted,'mm')
        poses=[[(.18,15,'Coil'),(.52,117,'Draw'),(.63,166,'Trail')],[(.52,111,'Six'),(.92,103,'Lift'),(1.24,129,'Twelve')],[(.26,130,'Sight'),(.42,80,'Release'),(.84,42,'Pickup')]][i]
        for j,(t,az,label) in enumerate(poses):
            x=365+j*400
            vs=view(scene(gl,n,t,wp[i]),az,9 if i!=1 else 4)
            portrait(vs,(x,y+9,400,H-58),stage)
            txt(x+200,y+H-28,'%s    /    %.2f s'%(label.upper(),t),15,ink,'mm')
        y+=H+7
        y=film(y,i,90,3,'SIDE',124)
        y=film(y,i,167,10,'REAR',115)
        y+=10
    board=board.crop((0,0,1600,y))
    board.save('out/sheet.png')
    board.resize((800,y//2),Image.Resampling.LANCZOS).save('tmp/proof.png')
if __name__=='__main__':printsheet(Asset('out/sw-own-first.glb'))
