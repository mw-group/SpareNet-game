import bpy,os,subprocess
from math import sin,cos,radians
from make import view
from filmdata import moments
def draw(sc,arm,inspect=False):
    def frame(name,t):
        arm.animation_data.action=bpy.data.actions[name]
        sc.frame_set(t)
    def shoot(name,az,alt,target,span,w,h):
        x,y,z=target
        a=radians(az);e=radians(alt)
        loc=(x+5*cos(e)*sin(a),y-5*cos(e)*cos(a),z+5*sin(e))
        view(sc,name,loc,target,span,w*2,h*2)
    if inspect:
        frame('stay',0)
        shoot('ear',-75,24,(0,.25,1.08),.56,485,445)
        shoot('buttons',-56,23,(0,-.02,.75),.63,530,554)
        shoot('buttons2',53,30,(0,-.02,.75),.63,530,554)
        shoot('edge',-92,11,(0,-.27,.59),1.57,690,630)
        frame('stay',95)
        shoot('bell',15,12,(-.142,-.21,.93),.45,480,480)
        return
    frame('stay',0)
    shoot('front',0,19,(0,-.18,.615),1.64,370,517)
    shoot('profile',90,5,(0,-.27,.605),1.517,508,525)
    shoot('back',180,7,(0,.02,.602),1.47,325,525)
    shoot('turn',-33,17,(.036,-.21,.612),1.63,396,525)
    view(sc,'meet',(0,-2.50,1.60),(0,-.146,.534),44,758,860,True)
    shoot('other',-90,7,(0,-.27,.60),1.55,598,602)
    shoot('far45',45,11,(0,-.235,.60),1.59,602,603)
    frame('talk',27)
    angles(sc)
    shoot('eyes',4,14,(.012,.15,1.103),.523,556,442)
    for name,times in moments.items():
        for i,t in enumerate(times):
            frame(name,t)
            if name=='point':shoot(name+str(i),-4,10,(.235,-.135,.637),1.775,196,235)
            else:shoot(name+str(i),-18 if name=='stay' else 13 if name=='talk' else -7,14,(0,-.16,.600),1.64,196,235)
    subprocess.run(['python3','sheet.py'],check=True)

def angles(sc):
    """View the actual imported model at both scales with the same focal length
    across all player shots. The near camera orbits the local head axis."""
    from carve import pose, v
    from make import flip
    p=pose('talk',27)
    H=p.rot('head')
    center=flip@(p.pos('head')+H@v(0,.011,.102))
    for angle in (0,45,90,180,-45,-90,135):
        a=radians(angle)
        eye=center+flip@H@v(-sin(a),cos(a),.04)*2.5
        view(sc,'curl'+str(angle),eye,center,.345,752,736)
    for angle in (0,45,90,180,-45,-90):
        a=radians(angle)
        target=(0,-.146,.534)
        eye=(2.5*sin(a),-2.5*cos(a),1.60)
        view(sc,'dist'+str(angle),eye,target,44,880,870,True)
