"""Fine-tune the very small distance cages against orthographic coverage from all around.
Optional outside Blender. The selected cage deltas are recorded with the source.
"""
from check import intersect
from PIL import Image, ImageDraw
import numpy as np
from form import V,cos,sin,pi
import form as f,distant as d, freight, timber, scale, json
views=[V([[cos(a),sin(a)*sin(e)],[sin(a),-cos(a)*sin(e)],[0,-cos(e)]]) for a,e in
      [(a*pi/8,0) for a in range(8)]+[(a*pi/4,(-1)**a*.22) for a in [0,1,2,3]]]
def project(v,t,level):
    uv=(v@views[level])*26+127
    coords=list(map(tuple,uv.tolist()))
    image=Image.new('L',(254,254));plot=ImageDraw.Draw(image).polygon
    for i,j,k in t:plot([coords[i],coords[j],coords[k]],1)
    return np.array(image,dtype='uint8')
def solve(near,far,seed,limit):
    f.begin('prop');near()
    v=V(f.vertices)
    refs=[project(v,f.tris,i) for i in range(len(views))]
    bounds=V([v.min(0),v.max(0)])
    n=np.array([r.sum() for r in refs])
    f.begin('mesh',True);far();d.closed()
    t=f.tris;tr=np.asarray(t)
    original=V(f.vertices);w=original.copy()
    locked=((original<=original.min(0)+.001)|(original>=original.max(0)-.001))
    # Retain authored fit at each extremum. Preserve tight joints and avoid inversions.
    lo=np.maximum(original-limit,np.minimum(bounds[0],original))
    hi=np.minimum(original+limit,np.maximum(bounds[1],original))
    if seed==3:lo[:,2]=hi[:,2]=original[:,2]
    rng=np.random.default_rng(seed*127+19)
    ids=[(i,j) for i,j in zip(*np.where(~locked))]
    def valid():
        b=w[tr]
        if np.min(np.linalg.norm(b-b[:,[1,2,0]],axis=2))<.035:return False
        if np.min(np.linalg.norm(np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]),axis=1))<.001:return False
        return not intersect(w,tr)
    def score():
        raw=[]
        for l,r in enumerate(refs):
            a=project(w,t,l)
            overlap=(a&r).sum(dtype='int32')
            raw.append(overlap/(int(n[l])+a.sum(dtype='int32')-overlap))
        return np.mean(raw)+.11*raw[4]+.17*raw[0]+.13*min(raw)-.061*np.mean(((w-original)/limit)**2)
    cur=score();print(far.__name__,len(w),round(cur,3),flush=True)
    for amount in [1,.8,.55,.38,.28,.21]:
        rng.shuffle(ids)
        for i,j in ids:
            prev=w[i,j];best=prev
            for shift in [-1,1]:
                w[i,j]=np.clip(prev+amount*limit*shift,lo[i,j],hi[i,j])
                if w[i,j]==prev:continue
                s=score()
                if s>cur+1e-5 and valid():
                    best=w[i,j];cur=s
            w[i,j]=best
    print('   fit',round(cur,3),flush=True)
    return np.round(w-original,5).tolist()
if __name__=='__main__':
    data={}
    for i,pair in enumerate(zip([timber.gallery,timber.hoist,scale.great,scale.little,freight.crates],d.builders)):
        data[pair[1].__name__]=solve(*pair,i,[.175,.162,.14,.112,.104][i])
        json.dump(data,open('tmp/fit.json','w'))
