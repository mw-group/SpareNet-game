from moves import *
from render import printsheet

def tests():
    poses=[]
    for eye,jaw,muz,tongue in [
      ((0,.15,0),(.04,),(-31,0,12),()),
      ((.32,.22,-25),(.02,),(-57,-5,21),()),
      ((.52,.32,-25),(1.08,),(-62,-6,28),(75,155,26,13,17,3)),
      ((-.65,.93,-6),(1.34,),(-52,-31,18),(0,16,11)),
      ((-.16,.43,0),(1.1,),(10,22,-12),(0,32,18)),
      ((-.25,-.05,20),(.67,),(-38,-8,15,6),(57,87,23,-4,22)),
      ((1,-1.2,25),(.41,),(-58,18,18,5),()),
      ((.07,.6,-8),(.31,),(-38,-46,16,5,16),()),
      ((-.4,.5,0),(1.29,),(-61,-17,30),()),
      ((.49,.34,-33),(1.06,),(-69,-3,22),(98,177,16,30,23,13)),
      ((0,.2,-33),(.05,),(-66,-4,35),()),
      ((.12,.6,-9),(.77,),(-43,1,17),(45,111,70,-45,13))
    ]:poses.append(Pose(look=(0,),eye=eye,jaw=jaw,muzzle=muz,tongue=tongue))
    return poses
def study(st,args):
    path='tmp/take.glb'
    if 'knee' in args:
        test=[]
        for k in range(6):
            p=aimshot(5)
            if k:
                p.hip=(0,-9,-26)
                p.shift=(-.098,-.017,-.023)
                p.foot[1]=[(0,),(.013,.235,.202,-52,-21,0,.036),(-.01,.243,.21,-54,-38,0,.034),(.04,.266,.214,-57,-21,-15,.075),(.035,.19,.261,-54,-26,13,.019),(.028,.257,.221,-34,-8,14,.034)][k]
            test.append(p)
        st.bake('aim',test,False)
        append_actions(st.a,st.clips,path)
        printsheet(path,[('aim',i,y,4) for i in range(6) for y in (-36,8,55,103)],4,311,313,'tmp/knee',5)
        return
    if 'faces' in args:
        st.bake('poses',tests(),False)
        append_actions(st.a,st.clips,path)
        printsheet(path,[('poses',i,a,3) for a in [0,-41] for i in range(12)],4,460,315,'tmp/facecheck',5,portrait=True)
        return
    from layouts import panel_list
    panels=panel_list
    for name,(n,loop,func) in clips.items():
        st.bake(name,[func(i) for i in range(n+1)],bool(loop))
    append_actions(st.a,st.clips,path)
    printsheet(path,panels,8,241,245,'tmp/a',4)
    if 'legs' in args:
        printsheet(path,[(n,i,y,5) for n,y,frames in [('walk',73,range(0,24,2)),('run',-77,range(15)),('carry-run',126,[0,3,6,10,14])] for i in frames],6,254,261,'tmp/legs',4)
    if 'falls' in args:
        printsheet(path,[(n,i,y,4) for n,y in [('fall-back',66),('fall-front',-74),('up',80),('up-front',-61)] for i in range(1,28,3)],6,240,245,'tmp/falls',4)
    if 'acts' in args:
        printsheet(path,[(n,i,y,5) for n,y,frames in [('dizzy',0,range(0,60,5)),('hit',0,[1,3,6,9,11,13]),('glad',4,[0,6,13,19,46,60]),('glad-2',0,[6,10,17,25,36,46]),('sad',0,[3,12,22,33,40,54]),('sad-2',-5,[11,23,31,49,57,65])] for i in frames],6,260,263,'tmp/acts',5)
    if 'balls' in args:
        printsheet(path,[(n,i,y,6) for n,y,frames in [('knead',-34,[11,14,21,25,29,35]),('carry-run',-123,[0,3,6,8,11,13]),('throw',-46,[0,4,6,7,8,9,10,11,13,15,17,19]),('throw-big',-70,[2,8,12,16,20,24]),('slide',-19,[2,13,25]),('dodge',73,[4,9,14])] for i in frames],6,264,274,'tmp/balls',5)
    if 'check' in args:
        printsheet(path,[(n,i,y,5) for n,y,frames in [('sad-2',-37,[47,49,52,55,61,65]),('throw',-76,[4,6,7,8,9,10]),('throw-big',-48,[3,10,17,20,23,24]),('dodge',71,range(4,16))] for i in frames],6,230,246,'tmp/elbow',5)
    if 'play' in args:
        printsheet(path,[(n,f,177,34,4.6) for n,picks in [('idle',[14,48]),('walk',[0,6]),('run',[0,3,7,11]),('knead',[10,21]),('carry',[16,39]),('carry-run',[0,3,7,11]),('aim',[0,20]),('throw',[5,9,13,17]),('throw-big',[13,24]),('fall-back',[10,33]),('fall-front',[14,33]),('dizzy',[13,42]),('slide',[3,24]),('glad',[6,18,48,53,56,62]),('sad',[33,41])] for f in picks],8,216,215,'tmp/playall',5,distance=7)
        printsheet(path,[(n,f,y,4) for n,f,y in [('idle',4,0),('idle',4,90),('idle',4,180),('aim',5,-29),('idle',50,0),('dizzy',13,-23),('glad',6,7),('glad',53,14)]],4,468,510,'tmp/hero2',6,distance=2)
    if 'arc' in args:
        printsheet(path,[(n,f,y,5) for n,f,y in [('idle',1,0),('idle',1,-90),('idle',1,180),('aim',5,-33),('aim',9,57),('aim',4,-56),('throw',4,-33),('dizzy',12,-10),('sad-2',31,-25),('sad-2',52,2),('sad',53,-26),('sad',42,-45),('dodge',5,78),('dodge',10,78),('up',7,67),('up',14,27)]],4,385,390,'tmp/arc',5)
    if 'finesse' in args:
        printsheet(path,[(n,i,y,5) for n,y,frames in [('knead',-36,[10,12,14,29]),('glad',14,[6,18,48,53]),('glad-2',-7,[9,10,17,25]),('aim',-38,[4,23]),('idle',-90,[1,50])] for i in frames],4,358,350,'tmp/polish',5)
