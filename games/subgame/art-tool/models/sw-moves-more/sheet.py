"""Read the finished GLB, rasterize its unlit base color, and typeset the review sheet."""
from review import *
from motion import lengths
F='out/sw-moves-more.glb'
gl=loadfile(F)
V=Viewer(gl)
bg=(19,27,36); bg2=(26,36,46); slate=(32,43,54);slate2=(34,46,57)
cream=(240,236,222);cold=(151,177,193);ember=(246,172,116);dim=(78,99,113)
w=1600;margin=32;col=128;head=216;foot=44
spec=[]
for name,(keys,d) in gl.clips.items():
    times=np.linspace(0,keys[-1],12)
    frames=[gl.pose(name,t) for t in times]
    view=camera(-90)
    mesh=[V.skin(f)@view for f in frames]
    size=max(np.ptp(p[:,0]) for p in mesh)
    zoom=min(107,(col-8)/size)
    top=max(np.max(p[:,1]) for p in mesh)
    hh=round(top*zoom+26)
    spec.append((name,mesh,times,zoom,hh))
height=head+sum(s[-1]+47 for s in spec)+foot
img=Image.new('RGB',(w,height),bg)
d=ImageDraw.Draw(img)
def label(x,y,txt,sz,color=cream,spacing=0,weight=0,right=False):
    font=ImageFont.load_default(size=sz)
    if right:x-=font.getlength(txt)+spacing*(len(txt)-1)
    if spacing==0:d.text((round(x),y),txt,color,font,anchor='ls',stroke_width=weight,stroke_fill=color)
    else:
        for c in txt:
            d.text((round(x),y),c,color,font,anchor='ls',stroke_width=weight,stroke_fill=color)
            x+=font.getlength(c)+spacing
def line(x1,y1,x2,y2,c):
    d.line((x1,y1,x2,y2),fill=c)
label(34,47,'SW   /   MOTION STUDY',14,ember,2)
label(30,115,'Sword motions',59,cream,0,1)
label(34,154,'10 actions     /     30 fps     /     12 samples per action',18,cold)
# Frontal, weapon-side, back and camera-side checks
for j,(a,tag) in enumerate([(180,'FRONT'),(-90,'SIDE'),(0,'BACK'),(-38,'REAR  3/4')]):
    p=V.skin(gl.pose('toss',0))@camera(a)
    xx=780+j*197
    tile=V.draw(p,196,158,78,bg=bg,ss=4,base=12,cx=(p[:,0].min()+p[:,0].max())*.5)
    img.paste(tile,(xx,15))
    line(xx+18,162,xx+177,162,(47,64,78))
    label(xx+98-len(tag)*4.4,184,tag,12,cold,1.3)
line(margin,head-3,w-margin,head-3,dim)
y=head
for num,(name,meshes,ts,zoom,h) in enumerate(spec):
    label(margin+2,y+30,'%02d'%(num+1),16,ember,1)
    label(margin+50,y+31,name,23,cream,0,0)
    label(w-margin-1,y+30,'%.2f s'%(ts[-1]/30),17,cream,0,0,True)
    if name in ('climb','caught'):label(w-margin-95,y+29,'LOOP',13,cold,1.6,0,True)
    y+=45
    # preserve one camera scale throughout each strip and pan only to keep the point inside
    limits=[(p[:,0].max()-(col/2-3)/zoom,p[:,0].min()+(col/2-3)/zoom) for p in meshes]
    centered=(max(p[0] for p in limits)+min(p[1] for p in limits))*.5
    for j,(p,t) in enumerate(zip(meshes,ts)):
        xx=margin+j*col
        center=np.clip(centered,*limits[j])
        tile=V.draw(p,col,h,zoom,bg=slate if j%2==0 else slate2,ss=4,base=14,cx=center)
        marker=Image.new('RGBA',(col*4,h*4),(0,0,0,0));draw=ImageDraw.Draw(marker)
        track=[gl.pose(name,u).tip() for u in np.linspace(max(t-1.85,0),t,18)]
        path=[(4*(col*.5+(pnt[1]-center)*zoom),4*(h-14-pnt[2]*zoom)) for pnt in track]
        for i,(a,b) in enumerate(zip(path,path[1:])):
            draw.line([a,b],fill=(*ember,round(155*(i+1)/17)),width=3)
        px,py=path[-1]
        draw.ellipse((px-5,py-5,px+5,py+5),fill=(*ember,236))
        marker=marker.resize(tile.size,Image.Resampling.LANCZOS)
        tile.paste(marker,(0,0),marker)
        img.paste(tile,(xx,y))
        line(xx+4,y+h-13,xx+col-5,y+h-13,(64,81,93))
    y+=h+2
d.ellipse((margin+1,y+17,margin+7,y+23),fill=ember)
label(margin+18,y+25,'Sword tip and recent path',14,cold)
label(w-margin,y+25,'Unlit   /   Side view   /   In place',14,cold,0,0,True)
img.save('out/sheet.png',optimize=True)
print('Sheet',img.size)
