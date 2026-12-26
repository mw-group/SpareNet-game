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

def closeup(meshes,obs,im):
    sh=Sheet(meshes,obs,im,2100,1550)
    sh.rect(-1,-1,2102,1552,(158,154,149))
    def place(i,x,y,h,a,box):
        sh.models=meshes[i:i+1]
        sh.objects=obs[i:i+1]
        sh.place(x,y,h,a)
        data=bpy.context.collection.objects[-1].data
        bm=bmesh.new()
        bm.from_mesh(data)
        left,top,right,bottom=box
        for co,no in [((left,0,0),(-1,0,0)),((right,0,0),(1,0,0)),
                      ((0,0,-top),(0,0,1)),((0,0,-bottom),(0,0,-1))]:
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],
                                   plane_co=Vector(co)*.001,plane_no=no,clear_outer=True)
        bm.to_mesh(data)
        bm.free()
    place(0,730,1530,2300,0,(384,1010,1076,1550))
    place(1,725,1530,2300,0,(0,1010,384,1550))
    place(0,1420,1530,2300,-90,(1076,1010,1710,1550))
    place(1,1540,1530,2300,90,(1710,1010,2100,1550))
    for i,(x,a) in enumerate([(356,0),(1108,-30),(1648,53)]):
        for mesh in range(2):
            place(mesh,x,2500,2210,a,(700*i,526,700*(i+1),1000))
    for x,a in [(192,0),(586,-57),(1035,-90),(1476,48),(1900,156)]:
        place(0,x,3730,3710,a,(0,0,2100,515))
    sh.render('tmp/study.png',10)
