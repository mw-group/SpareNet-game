from test import *
def carry(H,keys,M):
 # A virtual 56 cm round shield 2 cm thick, 9 cm outboard, with centre 15 cm towards the elbow.
 pivot=np.linalg.inv(hero.ibm[hero.joints.index('gripL')]);pivot[:3,3]*=1000
 trans=np.linalg.inv(M[:,17]@pivot)@M[:,5]
 B=np.array([[1,0,0],[0,-.4472136,-.8944272],[0,-.8944272,.4472136]])
 face=H.f[np.isin(H.tags,['felt','crown'])]
 tri=H.p[face]
 u=np.arange(7)/6
 u,v=np.meshgrid(u,u);valid=u+v<=1;u,v=u[valid],v[valid]
 q=(np.array([1-u-v,u,v]).T@tri).reshape(-1,3)
 for name in ['guard','guard-walk','guard-hit','guard-broken']:
    ids=[i for i,k in enumerate(keys) if k.startswith(name+' ')]
    p=(q@trans[ids,:3,:3].transpose(0,2,1)+trans[ids,None,:3,3])@B-[0,150,90]
    d=np.hypot(np.maximum(0,np.linalg.norm(p[:,:,:2],axis=2)-280),np.maximum(0,abs(p[:,:,2])-10))
    print('Shield approximation',name,d.min(1).round())
if __name__=='__main__':carry(portrait(),*loadposes())
