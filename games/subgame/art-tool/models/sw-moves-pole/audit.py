from motion import *
def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1]
    b=f.rot(distal)@rest[distal][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
def turns(f,g):
    return {n:angle((f.rot(p).T@f.rot(n)).T@g.rot(p).T@g.rot(n)) for n,(p,*_) in bones.items() if p and n in f.d}
def ranges(records):
    result=[]
    for t in records:
        if not result or t-result[-1][-1]>.034:result.append([t])
        else:result[-1].append(t)
    return ','.join('%.3f'%a[0]+('–%.3f'%a[-1] if len(a)>1 else '') for a in result)
def short(n,fs,ts,gl,collision=False):
    a,b=gl.meshes
    lo=[];hits0={};plants={'R':{},'L':{}}
    if collision:
        from mathutils.bvhtree import BVHTree as BV
        tags=np.array(list(bones))[a['W'][a['F']].mean(1).argmax(1)]
        fa=a['F'].tolist();fb=b['F'].tolist()
    for t,f in zip(ts,fs):
        va=points(a,f);vb=points(b,f)
        lo.append((va[:,2].min(),vb[:,2].min()))
        if collision:
            ta=BV.FromPolygons(va.tolist(),fa,all_triangles=True)
            tb=BV.FromPolygons(vb.tolist(),fb,all_triangles=True)
            for tag in {str(tags[i]) for i,j in ta.overlap(tb)}-{'handR','fingersR'}:hits0.setdefault(tag,[]).append(t)
        for k in f.feet:
            xy,az,tilt,z,contact=f.feet[k]
            if z<.0001:plants[k][t]=f.errors['leg'+k]
    print(n,'floor min',[(round(min(vv)*1000,2),round(ts[np.argmin(vv)],4)) for vv in np.array(lo).T], 'hits',{k:ranges(vv) for k,vv in hits0.items()})
    for k,rec in plants.items():
        if rec and max(rec.values())>.0002:print('slip',k,round(max(rec.values()),3),ranges([t for t,e in rec.items() if e>.0002]))
    for name in ['armR','legR','legL']:
        err=np.array([f.errors[name] for f in fs])
        if max(err)>.001:print('ik',name,round(max(err),3),ranges(ts[err>.001]))
    turns0={}
    for t in np.arange(0,duration[n]-.032,.016666666667):
        for k,e in turns(sample(n,t),sample(n,t+1/30)).items():
            if e>44:turns0[k]=max(turns0.get(k,(0,0)),(round(e,2),round(t,3)))
    if turns0:print('sharp',turns0)
    a,b=home(n=='poke'),home(n=='poke')
    if n=='light2':a=light('light1',.58)
    for key,f,g in [('start',fs[0],a),('end',fs[-1],b)]:
        if key=='start' and n in ['roll-hit','run-hit','fall-hit']:continue
        bad={k:round(r,2) for k,r in turns(f,g).items() if r>.01}
        if bad:print(key,bad)
    if n in ('kill','backstab','heavy'):
        print('tips',[(round(t,2),tip(sample(n,t)).round(3).tolist()) for t in ([.4,.56,.63,.7,.77,.84,.86] if n=='heavy' else [hits[n][0]+a for a in [-.14,-.08,0,.14,.30]])])
def diagnose(names,collision=False):
    gl=stock()
    for n in names or duration:
        ts=np.append(np.arange(0,duration[n]-.0001,1/90),duration[n])
        short(n,[sample(n,t) for t in ts],ts,gl,collision)
if __name__=='__main__':diagnose(sys.argv[1:])
from drape import *
from functools import lru_cache
def clothcheck():
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree as BV
    history=lru_cache(maxsize=700)(sample)
    gl=stock()
    a=gl.meshes[0];fa=a['F'].tolist()
    tags=np.array(list(bones))[a['W'][a['F']].mean(1).argmax(1)]
    for n in duration:
        clothhits={};ranges0={}
        for t in np.arange(0,duration[n],1/90):
            f=sample(n,t);drape(n,t,f,history)
            va=points(a,f)
            ta=BV.FromPolygons(va.tolist(),fa,all_triangles=True)
            for bone in cloth:
                _,hd,tail=bones[bone]
                origin=f.pos(bone)
                vec=f.rot(bone)@(tail-hd)
                offset=0
                while offset<norm(vec)-.0001:
                    pos,no,j,d=ta.ray_cast(Vector(origin+offset*unit(vec)),Vector(unit(vec)),norm(vec)-offset)
                    if pos is None:break
                    offset+=d+.0005
                    name=str(tags[j])
                    if offset>.005 and name.startswith(('chest','spine','hips','leg','shin')):
                        clothhits.setdefault((bone,name),[]).append(t)
                        ranges0.setdefault((bone,name),[]).append(offset)
        print(n,{k:(ranges(t),float(min(ranges0[k])),float(max(ranges0[k]))) for k,t in clothhits.items()})
