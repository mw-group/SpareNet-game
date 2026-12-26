from moves import *
from studio import *
from check import report
from collections import Counter
def motionproof(meshes,obs,im):
    sh=Sheet(meshes,obs,im,2100,1610)
    sh.rect(-1,-1,2102,1612,156)
    for k,kind in enumerate(tests):
        f=test_pose(kind)
        print(kind,report(meshes,f),f.errors)
        if k<6:
            sh.place(k*350+175,478,461,[-12,11,-23,66,-12,68][k],-6,f,fit=331)
    for j,fn in enumerate((idle,walk)):
        hits=Counter()
        for t in range(91 if j==0 else 34):
            f=fn(t)
            errors={k:round(x) for k,x in f.errors.items() if x>1}
            if errors:print('reach error',t,errors)
            h=report(meshes,f)
            if h and t%5==0: print(fn.__name__,t,h)
            hits.update(h)
        print(fn.__name__,hits)
        for k in range(6):
            t=k*(90 if j==0 else 33)/6
            f=fn(t)
            sh.place(175+350*k,1020+j*563,510,[0,-34,88,0,-77,163][k] if not j else [0,-37,74,-86,-28,144][k],-5,f,fit=330)
    sh.render('tmp/acting.png')

def details(meshes,obs,im):
    sh=Sheet(meshes,obs,im,1960,1320)
    sh.rect(-1,-1,1962,1322,(151,147,141))
    for j,a in enumerate([0,88,-45,180]):
        sh.place(239+492*j,655,2620,a,-6 if j==2 else 0)
    for j,a in enumerate([0,-38,90,145]):
        sh.place(245+484*j,4760,4030,a,0)
    sh.render('tmp/details.png',12)
