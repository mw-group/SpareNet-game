from studio import *
from craft import *
def masks(pair,eye,detail=160):
    fits=[]; pics=[]
    mat=front(V(eye),V([0,0,0]))
    pos=np.concatenate([m[0] for m in pair]).reshape(-1,3)
    xy=(pos@mat)[:,:2]
    scale=detail/np.ptp(xy,axis=0).max()
    dim=tuple(np.ceil(np.ptp(xy,axis=0)*scale+5).astype(int))
    mid=V([*((xy.max(0)+xy.min(0))*.5),0])@mat.T
    for m in pair:
        pic=V(view([m],dim,mid+V(eye)*10,mid,focus=scale,ss=1,background=(255,255,255),ortho=True))
        mask=pic[:,:,0]<254
        fits.append(mask)
        pics.append(round(float(pic[mask].mean())))
    m,n=fits
    return np.sum(m&n)/np.sum(m|n),pics
def evaluate(items):
    for i in range(0,len(items),2):
        print('near / far')
        for eye in [(0,-1,.00001),(1,0,0),(0,-.00001,1),(0,-1,-.55),(.42,-1,-.82),(.6,-.91,.56),(-.85,-1,-.26)]:
            iou,values=masks(items[i:i+2],eye,320)
            print(eye,round(float(iou),3),values)
if __name__=='__main__':
    evaluate([meshfile('out/sw-roof-'+name+lod+'.glb')
              for name in ('edge-a','edge-b','hang') for lod in ('','-far')])
