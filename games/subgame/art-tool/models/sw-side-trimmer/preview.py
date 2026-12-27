import os,sys
sys.path.insert(0,"refs")
from reader import GLB
from steps import *
from testform import crossing
from proof import draw
from PIL import Image
a=GLB('refs/sw-trimmer.glb')
P=a.P[:,[0,2,1]]*[-1,1,1]
idx=[names.index(a.nodes[j]['name']) for j in a.sk['joints']]
_,unsplit,inv=np.unique(P,axis=0,return_index=True,return_inverse=True)
F=inv.ravel()[a.F]
def skin(f):
    return np.einsum('ni,nijk,nk->nj',a.W,f.matrices()[idx][a.J],np.column_stack([P,np.ones(len(P))]))
def test():
    page=Image.new('RGB',(1800,1152),(212,209,201))
    for ii,d in enumerate([-1,1]):
        for t in np.arange(0,13.2,.3):
            f=pose(t,d)
            p=skin(f)
            h=crossing(p[unsplit],F)
            if len(h) or max(f.error.values())>.00001:
                print('ERR',d,round(t,2),len(h),round(max(f.error.values()),5),[p[unsplit][F[face[0]]].mean(0).round(3) for face in h[:1]])
            if t<.01:
                for n in names:print(d,n,np.round(f.at(n)*1000,1), 'axis' if n.startswith('cut') else '',np.round(f.rot(n)@delta(n),3) if n.startswith('cut') else '')
        for j,(t,ang) in enumerate([(0,(0,0)),(1.72,(0,0)),(3.33,(0,0)),(4.85,(0,0)),(3.33,(90,0)),(8.3,(0,25))]):
            im=draw(skin(pose(t,d)),a.F,a.UV,a.atlas,(300,576),ang,390,center=(0,.08,.64),antialias=2)
            page.paste(im,(j*300,ii*576),im)
    page.save('tmp/test.png')
if __name__=='__main__':test()
