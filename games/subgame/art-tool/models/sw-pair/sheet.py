"""Unlit orthographic proofs of the skin, plus perspective views from the lip."""
from draw import *
from action import *
from math import atan,degrees
def letter(page,x,y,body,size,c=225,align='LEFT',space=1.12):
    curve=bpy.data.curves.new('caption','FONT')
    curve.body=body;curve.size=size;curve.space_character=space
    curve.align_x=align;curve.align_y='CENTER'
    ob=bpy.data.objects.new('caption',curve)
    bpy.context.collection.objects.link(ob);ob.location=(x,page.h-y,8)
    curve.materials.append(page.solid(c))
def lineup(p):
    f=Frame();L=p.L
    H=v(0,0,.957 if L else .947)
    f.trunk(H,rot(0,0),rot(0,-2 if L else 3),rot(-3 if L else 3,-2 if L else 5,2 if L else -3),rot(0,0),rot(0,3 if L else 1,-4 if L else 3))
    for k,s in sides.items():
        sole(f,k,s*(.105 if L else .128),.034*s,s*11)
        solvearm(f,k,H+v(s*(.296 if L else .315),.072+.045*s,-.14+.019*s),v(.34*s,-1,0),4,-6 if L else -12)
    cloth(f,-6 if L else -2,14 if L else 4,-3 if L else 1)
    return f
def render(pair,img):
    height=4706
    page=Page(1600,height,img)
    def label(*a,**kw):letter(page,*a,**kw)
    def bar(y,h,text,detail,sz=23):
        page.rect(0,y,1600,h,32,6)
        label(25,y+h*.5,text,sz)
        label(1576,y+h*.5,detail,17,188,'RIGHT')
    bar(0,72,'THE TWO ON ONE CHAIN','SW-PAIR     /     4 180 TRIANGLES     /     1 024 PX     /     UNLIT',36)
    page.rect(0,72,1600,555,203)
    for k,(angle,title) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(-34,'THREE QUARTERS')]):
        for j,p in enumerate(pair):
            P=points(p,lineup(p))
            page.draw(p,P,108+400*k+184*j,580,254,angle)
        label(200+400*k,601,title,18,49,'CENTER',1.22)
    bar(627,46,'AT THE GAP','EYE HEIGHT  1.60 M     /     DISTANCE  2.50 M     /     UPPER AND LOWER VIEWS',21)
    for i,c in enumerate([5,125,236]):
        x=534*i
        page.rect(x,673,534,632,c)
        for j,p in enumerate(pair):
            P=points(p,pose(p,'hangs',15))
            focus=v(0,-.18,3.69 if p.L else -2.58)
            a=degrees(atan((1.60-focus[2])/2.68))
            page.draw(p,P,x+133,817+j*280,168,0,a,focus=focus,dist=np.hypot(2.68,1.6-focus[2]))
            P=points(p,pose(p,'stand',38))
            page.draw(p,P,x+364,956,203,0,15,focus=.9*Z,dist=2.6)
        label(x+267,1274,['INK','GREY','PAPER'][i],17,215 if i==0 else 38,'CENTER',1.35)
    # A continuous portrait strip, trimmed just below their collars.
    page.rect(0,1305,1600,483,158)
    for i,p in enumerate(pair):
        f=lineup(p);P=points(p,f)
        for j,angle in enumerate([0,-51 if p.L else 54]):
            page.draw(p,P,200+400*(2*i+j),1556,1310,angle,focus=f.pos('head')*p.scale+v(0,.036,.052),crop=1788)
    bar(1788,56,'MOTION STUDIES','30 FPS     /     8 SAMPLES PER ACTION     /     TIME IN SECONDS',26)
    y=1844
    for row,(n,end) in enumerate(lengths.items()):
        tall=row<=2;loop=n not in ('looks','held')
        h=491 if tall else (398 if n=='held' else 221)
        page.rect(0,y,1600,h+40,194 if row%2==0 else 177)
        page.rect(0,y,1600,40,64,6)
        label(23,y+20,n,22,243)
        label(1577,y+20,('LOOP' if loop else 'ONCE')+'     /     %.1f s'%(end/30),16,223,'RIGHT')
        y+=40
        times=np.linspace(0,end,8,endpoint=not loop)
        if n=='held':times=[0,45,90,102,108,112,116,120]
        if n=='looks':times=[0,9,18,26,61,73,82,90]
        for i,t in enumerate(times):
            x=100+i*200
            frames=[points(p,pose(p,n,t)) for p in pair]
            for j,(p,P) in enumerate(zip(pair,frames)):
                if tall:
                    # Omit the vacant run of chain in the study rows.
                    focus=v(-.048 if p.L else 0,-.25,3.685 if p.L else -2.575)
                    page.draw(p,P,x,y+(102 if p.L else 332),116,[23,-29,0][row],focus=focus)
                elif n=='held':
                    if i<5:
                        F=np.vstack(frames)
                        focus=(F.min(0)+F.max(0))*.5
                        page.draw(p,P,x,y+183,min(330/np.ptp(F[:,2]),160/np.ptp(F[:,0])),0,focus=focus)
                    else:
                        page.draw(p,P,x,y+235,89,0,focus=v(-.02,1.2,0))
                else:
                    angle=43 if n=='walk' else -24 if n=='walk-talk' else 0
                    page.draw(p,P,x,y+186,91,angle,6,focus=v(0,0,0))
            label(x,y+h-16,'%.2f'%(t/30),14,59,'CENTER')
        y+=h
    print('print end',y)
    bar(y,height-y,'SW-PAIR','LIGHT   1.76 M        /        HEAVY   1.70 M',18)
    page.render('out/sheet.png',10)
