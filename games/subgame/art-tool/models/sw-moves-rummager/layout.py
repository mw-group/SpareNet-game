"""Unlit proofs from skinned GLB triangles, using the reference Cycles board."""
import bpy
from plate import Board,emission
from choreo import *
ink=(31,43,41);cream=(241,236,221);terra=(198,79,43);dark=(21,34,32)
paper=(220,218,203);sage=(190,196,181)
def clear():
    for ob in list(bpy.context.scene.objects):bpy.data.objects.remove(ob,do_unlink=True)
def warn(film,skins):
    clear()
    board=Board(skins,film.texture(),1600,836)
    board.block(0,0,1600,836,cream)
    mat=board.mat
    for r in range(2):
        name=['throw','swing'][r];t=[15,13][r]
        for i,(angle,el) in enumerate([(0,4),(-90,3),(180,3),(180 if not r else 0,28),(52,7)]):
            board.mat=emission(0) if i<4 else mat
            board.figure(160+i*320,208+418*r,305,angle,el,film.pose(name,t),box=(305,372))
    board.render('tmp/warnings.png')
    clear()

def rear_preview(film,skins):
    from throw_proof import rear_strip
    clear()
    board=Board(skins,film.texture(),1600,440)
    board.scene.cycles.samples=18
    rear_strip(board,film,0)
    board.render('tmp/rear.png')
    clear()

def sheet(film,skins):
    clear()
    W,H=1600,3352
    board=Board(skins,film.texture(),W,H)
    board.scene.cycles.samples=20
    fig=board.figure;txt=board.text;b=board.block
    b(0,0,W,82,dark)
    txt(34,40,'THE RUMMAGER',42,cream,'LEFT',1.15)
    txt(1565,42,'MOTION STUDIES     /     10 ACTIONS     /     30 FPS',17,cream,'RIGHT',1.32)
    b(0,82,1360,407,paper)
    pose=film.pose('notice',0)
    for x,angle,title in [(160,0,'FRONT'),(493,-90,'SIDE'),(827,180,'BACK'),(1164,39,'THREE QUARTERS')]:
        fig(x,270,284,angle,2,pose,box=(323,339))
        txt(x,462,title,14,ink,spacing=1.45)
    b(1360,82,240,407,sage)
    for y,d in [(212,3),(398,10)]:
        fig(1480,y,468/d,158,9,pose,distance=d)
        txt(1480,y+(111 if d==3 else 64),str(d)+' M',15,ink,spacing=1.35)
    # Black readability test, including over the player's shoulder.
    b(0,489,W,39,ink)
    txt(29,509,'THROW      /      WARNING AT 0.50 S',16,cream,'LEFT',1.3)
    txt(829,509,'SWING      /      WARNING AT 0.40 S',16,cream,'LEFT',1.3)
    b(0,528,W,244,cream);b(799,528,2,244,sage,1650)
    textile=board.mat;board.mat=emission(0)
    for j,(name,t,angle) in enumerate([('throw',15,180),('swing',12,0)]):
        for i,(a,p) in enumerate([(angle,0),(-90,1),(angle,29)]):
            x=800*j+133+267*i
            fig(x,634,161,a,p,film.pose(name,t),box=(250,191))
            txt(x,750,['PLAYER','PROFILE','FROM ABOVE'][i],12,ink,spacing=1.36)
    board.mat=textile
    from throw_proof import rear_strip
    rear_strip(board,film,772)
    captions=['0.60 S','1.50 S      /      RELEASE   0.62      /      HIT   0.85 - 0.95',
       '0.50 S      /      5 M/S      /      LOOP','1.60 S      /      HIT   0.62 - 0.84',
       '3.00 S      /      RETIE   2.60','0.40 S','2.20 S','1.60 S      /      THRUST   0.60 - 1.05','0.80 S','2.20 S']
    for i,(name,T) in enumerate(duration.items()):
        y=1212+214*i
        b(0,y,W,38,ink)
        b(0,y+38,W,176,paper if i%2==0 else (207,208,193))
        txt(28,y+19,str(i+1).zfill(2),16,(230,175,127),'LEFT',1.27)
        txt(74,y+19,name.upper(),20,cream,'LEFT',1.26)
        txt(1572,y+19,captions[i],15,cream,'RIGHT',1.24)
        for j,t in enumerate(np.linspace(0,T,12,endpoint=name!='run')):
            pose=film.pose(name,t)
            angle,pitch=[(29,2),(-68,5),(-66,3),(15,13),(-12,18),(36,4),(-58,11),(-60,17),(-52,11),(-5,9)][i]
            parts=(0,2) if name=='scatter' and t<78 else (0,1)
            x=(j+.5)*W/12
            fig(x,y+123,133,angle,pitch,pose,parts,box=(126,153))
            if j==0 and name in ("throw","swing"):
                a0,a1=(.85,.95) if name=="throw" else (.62,.84)
                b(0,y+210,W,4,sage,1610)
                b(a0*W*30/T,y+210,(a1-a0)*W*30/T,4,terra,1600)
    board.render('out/sheet.png')
    clear()
def detail(film,skins):
    clear()
    board=Board(skins,film.texture(),1730,1420)
    board.block(0,0,1730,1420,(192,193,179))
    for j,(name,t,a,pitch) in enumerate([
      ('run',2,149,4),('run',6,110,0),('run',10,164,7),('throw',18.6,67,0),
      ('swing',13,-14,8),('swing',21.9,84,4),('swing',36,54,24),('die',66,10,5),
      ('open',66,78,2),('killed',22,61,14),('killed',47,69,4),('die',66,28,18)]):
        board.figure(j%4*432+216,237+j//4*473,358,a,pitch,film.pose(name,t),box=(421,442))
    board.render('tmp/detail.png');clear()
