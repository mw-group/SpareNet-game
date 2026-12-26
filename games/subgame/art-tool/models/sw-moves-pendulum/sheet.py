"""Orthographic, colour-only rasterization of the final skin and the packed atlas."""
from film import *
from dance import clips,windows,steps
a=Asset('out/sw-moves-pendulum.glb')
ink='#F4EDDE'; gold='#EFC185';muted='#AABBC7';cool='#82DAC9'
base=(25,35,46);bg=(41,54,67);sidebg=(43,56,69);topbg=(36,48,62)
H=515; band=355
im=Image.new('RGB',(1600,H+band*7+37),base)
draw=ImageDraw.Draw(im)
def text(x,y,s,size=16,color=ink,bold=5,anchor='lm'):
    draw.text((x,y),s,anchor=anchor,fill=color,font=ImageFont.truetype('Avenir Next.ttc',size,index=bold))
def rule(x,y,w,color):draw.line((x,y,x+w,y),color,width=1)
def label(x,y,s,col=muted):text(x,y,s,14,col,2,'mm')
text(34,55,'PENDULUM',48,ink,0)
text(369,59,'MOTION STUDY    /    07 ATTACKS',17,gold,2)
text(1566,59,'30 FPS     •     12 SAMPLES PER VIEW     •     IN PLACE',16,muted,2,'rm')
draw.rectangle((32,106,1567,497),fill=bg)
basepose=a.pose('pendulum-light1',0)
ps=[a.points(basepose,i) for i in range(2)]
for x,az,lab in [(193,0,'FRONT'),(543,-90,'PROFILE'),(874,180,'BACK'),(1203,139,'REAR   ¾')]:
    c=cam(az,0)
    bounds=np.vstack(ps)@c.T
    ctr=(bounds.min(0)+bounds.max(0))*.5
    ctr[1]=-1.024
    im.paste(render(a,ps,c,314,329,152,c.T@ctr,4,bg),(x-157,117))
    rule(x-124,439,248,'#627586')
    label(x,469,lab)
draw.line((1381,132,1381,472),fill='#536579')
wp=Asset('refs/sw-pendulum.glb')
wp.mesh[0]['TEXCOORD_0']=a.mesh[1]['TEXCOORD_0']
wp.jpg=a.jpg
q=wp.mesh[0]['POSITION']@np.array([[1,0,0],[0,0,1],[0,-1,0]])
im.paste(render(wp,[q],cam(0,0),150,331,181,v(0,0,.6),5,bg),(1399,114))
label(1472,469,'GRIP   R',gold)
for idx,(n,T) in enumerate(clips.items()):
    y=H+idx*band
    full='pendulum-'+n
    frames=sequence(a,full)
    text(34,y+29,'%02d'%(idx+1),19,gold,2)
    text(81,y+28,full,26,ink,2)
    text(383,y+31,'%.2f s'%T,18,muted)
    if n in steps:text(486,y+31,'%.2f m   STEP'%steps[n][2],15,muted,2)
    start,stop=windows[n]
    text(835,y+31,'CONTACT   %.2f – %.2f s'%(start,stop),15,gold,2)
    if n.startswith('light'):
        text(1089,y+31,'TURN   0.98 s',15,cool,2)
    text(1568,y+31,'SIDE    /    ABOVE',15,muted,2,'rm')
    for j,(c,h,color) in enumerate([(cam(-90,0),137,sidebg),(cam(180,90),120,topbg)]):
        # Keep one scale per row, translating the crop horizontally to keep the full rod visible.
        image=strip(a,frames,c,128,h,color,ss=4,fit=True)
        yy=y+[59,197][j];im.paste(image,(32,yy))
        for i in range(1,12):
            x=32+i*128
            draw.line((x,yy+6,x,yy+h-7),fill='#394C5A' if not j else '#344555')
    line=y+325
    def pixel(t):return round(96+t/T*1408)
    rule(96,line,1408,'#718498')
    draw.rectangle((pixel(start),line-1,pixel(stop),line+1),fill=gold)
    if n.startswith('light'):
        draw.rectangle((pixel(.95),line-1,pixel(1.01),line+1),fill=cool)
        draw.line((pixel(.98),line-5,pixel(.98),line+4),fill=cool,width=2)
    for t in np.linspace(0,T,12):
        x=pixel(t)
        col=gold if start<=t<=stop else muted
        draw.ellipse((x-2,line-2,x+2,line+2),fill=col)
        text(x,line+16,'%.2f'%t,13,col,5,'mm')
im.save('out/sheet.png')
im.resize((900,round(im.height*900/1600)),Image.Resampling.LANCZOS).save('tmp/checksheet.jpg',quality=95)
