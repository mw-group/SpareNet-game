"""Additional checks for UV area, gait and paper clearances."""
from surface import *
from filecheck import File
from motion import pose,challenge
from check import crosses
def test():
    m,sh=build()
    f=File()
    print('atlas',f.tex.getextrema())
    for name,(v0,faces,uv,j,w) in f.meshes.items():
        d=uv[:,1:]-uv[:,:1];area=np.abs(np.linalg.det(d))/2
        print(name,'UV coverage',round(sum(area),3),'minimum triangle area',area.min()*1024**2,'px2','active influences',int(np.max((w>1e-6).sum(1))))
    for n,cs in f.tracks.items():
        delta=[]
        for (joint,p),values in cs.items():
            if p=='translation':delta.append(np.linalg.norm(values[1]+values[-2]-2*values[0]))
            else:
                a=values[1]+values[-2]
                delta.append(np.linalg.norm(a/np.linalg.norm(a)-values[0]))
        print('loop tangent',n,max(delta))
    for k in ('stands','walks','writes'):
        vi=np.where(np.array(m.reg)=='endR')[0];vj=np.where(np.array(m.reg)=='endL')[0]
        tips=[];bounds=[]
        for t in range(len(f.times[k])-2):
            r=pose(k,t);p=r.skin(m);a=p[m.faces[vi]];b=p[m.faces[vj]]
            bounds.append(p[:,2].min())
            if k=='writes':
                A=(a-r.p['sheet'])@r.r['sheet'];B=(b-r.p['sheet'])@r.r['sheet']
                tips.append([A[:,:,2].min(),B[:,:,2].min()])
            else:tips.append([a[:,:,2].min(),b[:,:,2].min()])
        print(k,'floor range',np.min(bounds),np.max(bounds),'tips',np.round(np.min(tips,0),3),np.round(np.max(tips,0),3))
    print('Rest hits',crosses(m))
    for n in ['sweep','strike','kneel','dry']:
        p=challenge(n).skin(m)
        print(n,p.min(0).round(4),p.max(0).round(4))
if __name__=='__main__':test()
