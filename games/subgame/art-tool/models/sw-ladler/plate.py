"""Orthographic camera placements, in final plate pixels."""
from acting import *
from math import sin,cos,radians
W=1600;Height=2482
def camera(a,h):
    a=radians(a);h=radians(h)
    front=v(sin(a),cos(a),0)
    return np.array([v(cos(a),-sin(a),0),front*sin(h)-Z*cos(h),front*cos(h)+Z*sin(h)]).T

def layout(models):
    # frame, azimuth, elevation, crop box, optional scale and registration
    poses={}
    for name in hard:poses[name]=stress(name)
    for name in clips:
        for i in range(10):poses[name+str(i)]=load_pose(name,i*clips[name]/10)
    frames={name:[posed(m,p) for m in models] for name,p in poses.items()}
    frames['rest']=[m.P for m in models]
    def put(n,a,h,crop,scale=None,cen=None):
        x,y,w,b=crop
        Q=np.vstack(frames[n])@camera(a,h)
        lo,hi=Q[:,:2].min(0),Q[:,:2].max(0)
        r=scale if scale else min(np.array([w-6,b-6])/(hi-lo))
        assert np.all((hi-lo)*r<np.array([w+1,b+1])),(n,hi-lo,r,(w,b))
        ctr=(lo+hi)*.5 if cen is None else cen
        Q[:,:2]=(Q[:,:2]-ctr)*r+v(x+w/2,y+b/2)
        return Q
    # primary views
    yield put('rest',0,8,(19,99,274,452))
    yield put('rest',90,7,(306,99,615,452))
    yield put('rest',180,7,(931,99,273,452))
    yield put('rest',-29,10,(1218,99,368,452))
    # Shadow-side views. Empty state from behind, exposed to black.
    for i,(n,a,e) in enumerate([('rest',45,12),('rest',135,8),('rest',-90,9),('hollow3',144,8)]):
        yield put(n,a,e,(400*i+12,617,376,284))
    # Comparisons made at a fixed angular size with depth compression for the long shaft
    for i in range(3):
        yield put('holds0',0,10,(i*534+28,972,181,325),165)
        yield put('holds0',0,10,(i*534+363,1174,65,103),49.5)
    # Stress views
    for n,a,e,crop in zip(hard,[-43,72,68,68,-102],[12,4,8,6,6],
                      [(4,1360,300,247),(311,1360,328,247),(647,1360,213,247),(868,1360,330,247),(1206,1360,390,247)]):
        yield put(n,a,e,crop)
    # Register an action's ten exposures to one camera
    for i,name in enumerate(clips):
        labels=[name+str(k) for k in range(10)]
        a,e=[(26,12),(-28,9),(-32,11),(-62,7)][i]
        allq=np.vstack([np.vstack(frames[n]) for n in labels])@camera(a,e)
        lo,hi=allq[:,:2].min(0),allq[:,:2].max(0)
        r=min(144/(hi[0]-lo[0]),119/(hi[1]-lo[1]))
        for k,n in enumerate(labels):
            yield put(n,a,e,(k*160+4,1676+i*158,152,125),r,(hi+lo)/2)
    # Full and hollow at the very same distance and angles, with all paint masked.
    for j,a in enumerate([0,45,90,180]):
        for i,n in enumerate(['holds0','hollow3']):
            offset=400*j+200*i
            yield put(n,a,6,(offset+13,2278,174,139),49.5)
