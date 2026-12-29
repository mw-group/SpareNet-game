from PIL import Image
import numpy as np
from pathlib import Path
import sys,json

def deposit(g):
    x,y,ao,dx,dy,cv,foot=np.load('tmp/'+g+'-projected.npy').T
    # Smooth compact projection kernel only on the geometric ambient field.
    # The normals from the fine relief pass stay at full texel pitch.
    ix=np.minimum(1023,(x/4).astype(int))+1024*np.minimum(1023,(y/4).astype(int))
    def channel(a):
        raw=np.bincount(ix,weights=a,minlength=1024*1024).reshape((1024,1024)).astype('f')
        return np.mean([np.roll(raw,(i,j),axis=(0,1)) for i in [-1,0,1] for j in [-1,0,1]],0)
    w=np.maximum(channel(ao*0+1),.5)
    def full(c):return np.array(Image.fromarray(channel(c)/w).resize((4096,4096),2))
    return [full(a) for a in (ao,dx,dy,cv,foot)]
def resolve(g):
    stem='tmp/'+g+'-'
    a,n,o=[np.load(stem+k+'.npy') for k in ('base','normal','orm')]
    ao,dx,dy,cv,foot=deposit(g)
    oc=np.clip(1-.56*ao-.29*foot+.12*cv,.52,1)
    o[:,:,0]=np.clip(o[:,:,0]*oc,0,255)
    a[:,:,:3]=np.clip(a[:,:,:3]*(.31+.69*oc+.17*cv)[:,:,None],0,255)
    v=(n.astype('f')-127.5)/127.5;v[:,:,0]+=.54*dx;v[:,:,1]+=.54*dy
    v/=np.maximum(.001,np.linalg.norm(v,axis=2,keepdims=True))
    n=np.clip(128+127.5*v,0,255).astype('uint8')
    for tex,k in [(a,'base'),(n,'normal'),(o,'orm')]:
        im=Image.fromarray(tex)
        if g=='yard' and k=='base':im.save(stem+k+'.png',compress_level=4)
        else:im.convert('RGB').save(stem+k+'.jpg',quality=95,subsampling=0)
    print('Resolved',g,flush=True)
if __name__=='__main__':
    for g in sys.argv[1:] or json.load(open('tmp/pages.json')):resolve(g)
