from library import *
import display, sheet
from animate import clips
def project(P,angle=0,tilt=0,game=False):
    if game:
        # Perspective camera 4.6 m behind the player looking down over the shoulder.
        R=pitch(21)@yaw(-5)
        q=(P-v(0,-.38,1.84))@R.T
        q[:,[0,2]]*=7.55/(7.55+q[:,1:2])
    else:
        R=pitch(tilt)@yaw(angle)
        q=(P-v(0,-.50,2))@R.T
    return q

def hero(x,y,scale):
    # The proxy is a 2D height guide in inspection views only.
    base=project(np.array([[0,-2.5,0],[0,-2.5,1.8]]),game=True)
    sheet.human(x+base[0,0]*scale,y-base[0,2]*scale,(base[1,2]-base[0,2])*scale/1.8,(252,208,115))
    guide=bpy.context.collection.objects[-1]
    guide.location.y=-4

def stamp(me,P,x,y,scale,color=None):
    obj=bpy.data.objects.new('frame',me.copy())
    bpy.context.collection.objects.link(obj)
    p=P*(scale*.01)+np.array(sheet.point(x,y))
    obj.data.vertices.foreach_set('co',p.astype('f').ravel())
    if color is not None:obj.data.materials[0]=sheet.material(color)
    obj.data.update()

def proof(file,mesh,name,frames,tag):
    N=clips[name]
    W=sheet.W=3192;H=sheet.H=900
    me=mesh.model(file)
    s=display.scene(W,H,W*.01,'tmp/'+tag+name+'.png')
    s.display.render_aa='8'
    s.world.color=(.152,.202,.253)
    for i in range(12):
        t=N*i/(11 if name=='gulp-set' else 12)
        P=mesh.skin(file.play(frames,t))
        for j,(angle,game) in enumerate([(0,False),(90,False),(0,True)]):
            x=266*(i+.5);y=300*j+136
            sc=46 if not game else 43
            stamp(me,project(P,angle,game=game),x,y,sc)
            if game:hero(x,y,sc)
            if not game:sheet.card(y+2*sc,1,(92,111,125),x-130,260)
        sheet.text(f'{t:04.1f}',x,279,17,213,'CENTER')
    bpy.ops.render.render(write_still=True)
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)

def plate(file,mesh):
    from sheet import card,text
    W=sheet.W=1600
    start=558;step=429
    end=start+5*step
    H=sheet.H=end+312+446
    s=display.scene(W,H,H*.01,'out/sheet.png')
    s.display.render_aa='32'
    s.render.dither_intensity=0
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.compression=95
    ink=(25,34,41);white=(252,247,234);paper=(222,218,203)
    mustard=(248,197,100);faint=(183,199,202)
    stone=(119,134,141);slate=(103,120,130)
    me=mesh.model(file)
    tr={name:file.tracks(name) for name in clips}
    def points(name,t):return mesh.skin(file.play(tr[name],t))
    def still(P,x,y,scale,angle=0,tilt=0,color=None):
        q=project(P,angle,tilt)
        q[:,0]-=(q[:,0].min()+q[:,0].max())/2
        q[:,2]-=q[:,2].min()
        stamp(me,q,x,y,scale,color)
    card(0,H,ink,d=15)
    # Header and the approved heavy form, all four views at the same scale.
    card(24,53,mustard,31,5)
    text('THE SWALLOWER OF WEIGHTS',56,49,47,white,space=1.05)
    text('BOSS   01     /     HEAVY',1568,33,22,mustard,'RIGHT')
    text('MOTION STUDY     /     30 FPS',1568,68,18,faint,'RIGHT')
    card(100,412,stone)
    P=points('gulp-set',27)
    for x,angle,title in [(214,0,'FRONT'),(580,90,'SIDE'),(957,180,'BACK'),(1370,-38,'THREE QUARTERS')]:
        still(P,x,474,85.8,angle)
        text(title,x,494,16,white,'CENTER')
    card(475,1,(90,109,114),0,W,6)
    text('12 SAMPLES PER MOTION',28,535,17,mustard)
    text('FRONT     /     SIDE     /     PLAYER VIEW',800,535,17,white,'CENTER')
    text('HERO    1.8 m      /      RANGE    2.5 m',1571,535,17,faint,'RIGHT')
    descriptions=['LEFT     +X       /       0.8 m/s','RIGHT     -X       /       0.8 m/s','FORWARD     +Z       /       3.4 m/s','RELEASE     0.40 s       /       IN PLACE','FORWARD     +Z       /       1.2 m/s']
    for r,(name,N) in enumerate(clips.items()):
        y=start+r*step
        card(y,1,(76,89,97))
        text(f'0{r+1}',28,y+26,21,mustard)
        text(name,94,y+25,30,white,space=1.06)
        text(descriptions[r],800,y+25,17,faint,'CENTER')
        text(('LOOP' if r!=3 else 'ONCE')+f'       /       {N/30:.2f} s',1571,y+25,19,mustard,'RIGHT')
        card(y+51,117,stone)
        card(y+168,126,(133,144,148))
        card(y+294,135,slate)
        card(y+156,1,(97,117,125),0,W,6)
        card(y+282,1,(105,124,132),0,W,6)
        for j in range(12):
            x=W*(j+.5)/12
            t=N*j/(11 if r==3 else 12)
            p=points(name,t)
            scale=[22,22,24,23,23][r]
            stamp(me,project(p),x,y+156-2*scale,scale)
            stamp(me,project(p,90),x- (8 if r in (2,3) else 2),y+230,26)
            play=21.8 if r in (2,3) else 21.0
            stamp(me,project(p,game=True),x,y+355,play)
            hero(x,y+355,play)
            if j:card(y+55,6,(185,194,191),int(W*j/12),1,5)
    text('GULP-SET',28,end+24,20,mustard)
    text('HAND PLACEMENT     /     FRAME 12',800,end+24,18,white,'CENTER')
    text('1.20 m FORWARD     /     0.20 m HIGH',1572,end+24,17,faint,'RIGHT')
    card(end+48,398,stone)
    # Four larger exposures to read the wrists and the change of grip.
    for x,t,turn,label in [(210,0,-29,'00     /     CARRY'),(593,6,44,'06     /     LOWER'),(994,12,90,'12     /     RELEASE'),(1390,17,-31,'17     /     OPEN')]:
        scale=82
        p=points('gulp-set',t)
        still(p,x,end+396,scale,turn,0)
        text(label,x,end+422,18,white,'CENTER')
        if t==12:
            q=project(p,turn)
            origin=x+scale*(-.5-(q[:,0].min()+q[:,0].max())/2)
            target=origin+1.2*scale
            card(end+396,1.2,mustard,origin-.75,target-origin+1.5,-4)
            card(end+389,8,mustard,origin-.75,1.5,-4)
            card(end+396-.2*scale,1.6,mustard,target-6,12,-4)
            card(end+390-.2*scale,22.8,mustard,target-.8,1.6,-4)
    end+=446
    text('MOTION SILHOUETTES',27,end+25,19,mustard)
    text('NO HELD WARNINGS',1298,end+25,16,faint,'RIGHT')
    text('GAME VIEW',1461,end+25,17,mustard,'CENTER')
    card(end+50,218,paper,0,1320)
    card(end+50,218,(89,108,118),1322,278)
    for i,((name,N),(t,turn)) in enumerate(zip(clips.items(),[(5,0),(3,0),(7,68),(10,-85),(18,90)])):
        x=(i+.5)*264
        still(points(name,t),x,end+232,39,turn,0,(0,0,0))
        text(name,x,end+251,18,ink,'CENTER')
    q=project(points('walk-left',17),game=True)
    stamp(me,q,1461,end+145,34);hero(1461,end+145,34)
    text('SW-GLUTTON     /     35 JOINTS',27,H-22,16,faint)
    text('UNLIT     /     1024 × 1024 JPEG',1572,H-22,16,faint,'RIGHT')
    bpy.ops.render.render(write_still=True)
