from motion import *
def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1]
    b=f.rot(distal)@rest[distal][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
def turns(f,g):
    return {n:angle((f.rot(p).T@f.rot(n)).T@g.rot(p).T@g.rot(n)) for n,(p,*_) in bones.items() if p and n in f.d}
def orth(k):return unit(bones[k][2]-bones[k][1])
def tabulate(gl):
    for n in durations:
        label='maul-'+n
        ts=np.r_[np.arange(0,durations[n]-.0001,1/30),durations[n]]
        fs=[gl.pose(label,t) for t in ts]
        dif=[turns(f,g) for f,g in zip(fs,fs[1:])]
        print(n,'max',max((z,k,round(float(t),3))for t,dd in zip(ts,dif)for k,z in dd.items()),'turns',[(round(float(t),2),k,round(e)) for t,dd in zip(ts,dif) for k,e in dd.items() if e>50])
        print('bends',[(round(min(s),2),round(max(s),2))for s in [[bend(f,a+k,b+k) for f in fs for k in sides] for a,b in [('leg','shin'),('arm','fore')]]])
if __name__=='__main__':
    a=Asset('out/sw-moves-maul.glb');tabulate(a)
    for n,t in [('heavy',.5),('heavy',1.18),('roll-hit',0),('light1',1.06),('fall-hit',.55),('light2',1.02),('light1',0)]:
        f=a.pose('maul-'+n,t)
        print(n,t,[(k,(f.rot('hips').T@f.rot(k)@orth(k)).round(2))for k in ['skirtF','skirtB']],[(k,f.pos(k).round(2))for k in ['legL','shinL']])
