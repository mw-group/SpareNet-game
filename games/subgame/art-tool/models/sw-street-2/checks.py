from read import *
from collections import Counter
from PIL import Image,ImageDraw
import forms
def check(name):
    v,u,f,jpg=read_model(name)
    assert jpg==Path('refs/lane.jpg').read_bytes()
    w,g=np.unique(v,axis=0,return_inverse=True)
    fs=g[f]
    T=w[fs]
    es=Counter((j,k) for a,b,c in fs for j,k in ((a,b),(b,c),(c,a)))
    boundary=[(a,b) for a,b in es if (b,a) not in es]
    shells=[]
    for face in fs:
        s=set(face)
        for t in list(shells):
            if t&s: s|=t;shells.remove(t)
        shells.append(s)
    print(name,len(f),'tris',len(shells),'shells',len(boundary),'border',len(es)-3*len(f),'repeat')
    # segment-triangle intersections, excluding shared vertices
    e=np.array(list(es))
    A,B=w[e[:,0]],w[e[:,1]]
    V=B-A
    fails=[]
    for i,(a,b,c) in enumerate(T):
        p=np.cross(V,c-a)
        den=p@(b-a)
        good=(np.abs(den)>1e-11)
        den[~good]=1.
        yy=A-a
        U=np.sum(p*yy,axis=1)/den
        cr=np.cross(yy,b-a)
        Z=(cr@(c-a))/den
        H=np.sum(V*cr,axis=1)/den
        mask=good&(Z>1e-5)&(Z<.99999)&(U>1e-5)&(H>1e-5)&(U+H<.99999)
        for j in np.where(mask)[0]:
            if e[j,0]<e[j,1]:fails.append((i,j))
    if fails:
        print('   crosses',len(fails))
        for i,j in fails[:3]:print(T[i].round(3).tolist(),A[j].round(3),B[j].round(3))
    return len(f),len(shells),len(boundary),len(fails)
def compare(name):
    def mask(n,r,origin,scale):
        v,u,f,jpg=read_model(n)
        p=((v@r)[:,:2]-origin)*scale
        im=Image.new('1',(310,310))
        draw=ImageDraw.Draw(im)
        for tri in p[f]:draw.polygon(list(map(tuple,tri)),1)
        return np.array(im)
    scores=[]
    for az,el in [(0,0),(90,0),(37,15),(145,30),(0,90)]:
        r=rot(az,el)
        v=(read_model(name)[0]@r)[:,:2]
        s=300/np.maximum(.02,np.ptp(v,axis=0))
        a,b=[mask(n,r,v.min(0)-4/s,s) for n in [name,name+'-far']]
        scores.append(round(100*(a&b).sum()/(a|b).sum()))
    print(name,'IoU',scores)
    return scores
if __name__=='__main__':
    for n in forms.models:
        check(n);check(n+'-far');compare(n)
