from verify import *
def twist(f,j):
    p=bones[j][0]
    X,Y,Z=f.rot(p)@rest[p][1][:,0],f.rot(p)@rest[p][1][:,1],f.rot(p)@rest[p][1][:,2]
    v=f.rot(j)@rest[p][1][:,1];w=f.rot(j)@rest[p][1][:,2]
    return degrees(atan2(v@Z-w@Y,v@Y+w@Z))
for n,(ts,d) in gl.clips.items():
 fs=[gl.pose(n,t) for t in ts]
 vals=np.array([twist(f,'handR') for f in fs])
 print(n,np.round(vals[::max(len(fs)//18,1)]).astype(int),'range',np.round(np.unwrap(vals,period=360)[[0,-1]]))
