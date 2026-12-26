from bake import *
m=ms[0];lab=m.labels
def near(f):
    q=m.pose(f)
    a=q[(lab=='head')|(lab=='neck')|(lab=='chest')]
    b=q[(lab=='handL')|(lab=='foreL')|((lab=='armL')&(m.V[:,2]<1.238))]
    def sep(x):
        diff=x[:,None,:]-a
        return np.sqrt(np.einsum('ijk,ijk->ij',diff,diff)).min()
    return np.round([sep(b)*1000,sep(ms[2].pose(f))*1000,f.res.get('armL',0)*1000],1)
def test():
    for n,ts in [('chisel',np.arange(41,43,.25)),('cross',np.r_[42:45:.25,53:55:.25]),('peck',np.r_[27:30.5:.25,28.6])]:
        c=clips[n]
        for t in ts:
            f=c.pose(t);print(n,t,near(f),f.pos['foreL'].round(2))
if __name__=='__main__':test()
