"""NumPy unlit rasterizer. No scene lighting, stroke overlays or modified mesh data."""
from math import cos,sin,radians
import numpy as np
from PIL import Image
from robe_glb import GLB,ACCEPTED,SOURCE,OUTPUT

def quat(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],
                     [2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],
                     [2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])

def slerp(a,b,t):
    d=np.dot(a,b)
    if d<0:
        d=-d
        b=-b
    if d>.9995:
        return a*(1-t)+b*t
    r=np.arccos(d)
    return (a*np.sin((1-t)*r)+b*np.sin(t*r))/np.sin(r)

def sample_clip(hero,name,frame):
    clip=next(x for x in hero.g['animations'] if x['name']==name)
    nodes=[dict(n) for n in hero.nodes]
    for ch in clip['channels']:
        sample=clip['samplers'][ch['sampler']]
        assert sample.get('interpolation','LINEAR')=='LINEAR'
        key=ch['target']['path']
        times=hero.fetch(sample['input']).reshape(-1)
        values=hero.fetch(sample['output']).astype(float)
        i=np.clip(np.searchsorted(times,frame/30)-1,0,len(times)-2)
        t=np.clip((frame/30-times[i])/(times[i+1]-times[i]),0.,1.)
        a,b=values[i:i+2]
        nodes[ch['target']['node']][key]=slerp(a,b,t) if key=='rotation' else a+(b-a)*t
    world=np.zeros((len(nodes),4,4))
    def apply(i,parent):
        n=nodes[i]
        local=np.eye(4)
        local[:3,:3]=quat(n.get('rotation',(0,0,0,1)))*np.array(n.get('scale',(1,1,1)))
        local[:3,3]=n.get('translation',(0,0,0))
        world[i]=parent@local
        for c in n.get('children',[]): apply(c,world[i])
    for i in hero.g['scenes'][hero.g.get('scene',0)]['nodes']:
        apply(i,np.eye(4))
    return world[hero.skin['joints']]@hero.ibm

def standing(hero):
    # Reproduce the relaxed stance from plate.py, rotating in glTF space.
    pivot=dict(zip(hero.joints,np.linalg.inv(hero.ibm)[:,:3,3]))
    transforms={n:np.eye(4) for n in hero.joints}
    def bend(joint,angle,axis,parent):
        p=pivot[joint]
        a=radians(angle)*.5
        r=quat(np.r_[np.asarray(axis)*sin(a)/np.linalg.norm(axis),cos(a)])
        m=np.eye(4)
        m[:3,:3]=r
        m[:3,3]=p-r@p
        transforms[joint]=transforms[parent]@m
    for s,hand in [(1,'R'),(-1,'L')]:
        bend('arm'+hand,33*s,[0,0,1],'chest')
        bend('fore'+hand,7*s,[0,0,1],'arm'+hand)
        bend('hand'+hand,-2*s,[0,0,1],'fore'+hand)
        bend('hand'+hand,-51*s,pivot['grip'+hand]-pivot['hand'+hand],'hand'+hand)
        for end in ['grip','fingers']:
            transforms[end+hand]=transforms['hand'+hand]
        bend('leg'+hand,-3.6*s,[0,0,1],'hips')
        bend('shin'+hand,1.7*s,[0,0,1],'leg'+hand)
        bend('foot'+hand,1.9*s,[0,0,1],'shin'+hand)
        bend('toe'+hand,-8*s,[0,1,0],'foot'+hand)
    return np.array(list(transforms.values()))

def meshdata(objects,matrices):
    points,indices,uvs,tiles=[],[],[],[]
    offset=0
    for file,i in objects:
        mesh=file.models[i]
        p=mesh['POSITION']
        M=(matrices[mesh['JOINTS_0']]*mesh['WEIGHTS_0'][:,:,None,None]).sum(1)
        points.append((M[:,:3,:3]@p[:,:,None])[:,:,0]+M[:,:3,3])
        indices.append(offset+mesh['f'])
        uvs.append(mesh['TEXCOORD_0']*file.tex.shape[0]-.5)
        tiles.append(file.tex)
        offset+=len(p)
    return np.vstack(points),np.vstack(indices),np.vstack(uvs),tiles,np.repeat(np.arange(len(tiles)),list(map(len,indices)))

def fragments(w,h,tri):
    """Yield covered pixel centres, face ids and barycentric weights in bounded batches."""
    lo=np.maximum(0,np.ceil(tri.min(1)-.5).astype(int))
    hi=np.minimum([w,h],np.floor(tri.max(1)-.5).astype(int)+1)
    dx,dy=np.maximum(hi-lo,0).T
    a,b,c=tri.transpose(1,0,2)
    bx,by=(b-a).T
    cx,cy=(c-a).T
    det=bx*cy-by*cx
    counts=dx*dy*(abs(det)>1e-10)
    starts=np.r_[0,np.cumsum(counts)]
    for base in range(0,starts[-1],320000):
        end=min(starts[-1],base+320000)
        start_id=np.searchsorted(starts,base,'right')-1
        end_id=np.searchsorted(starts,end,'left')
        sel=np.arange(start_id,end_id)
        nums=counts[sel].copy()
        nums[0]-=base-starts[start_id]
        nums[-1]-=starts[end_id]-end
        idx=np.repeat(sel,nums)
        local=np.arange(base,end)-starts[idx]
        x=lo[idx,0]+local%dx[idx]
        y=lo[idx,1]+local//dx[idx]
        vx=x+.5-a[idx,0]
        vy=y+.5-a[idx,1]
        r=(cy[idx]*vx-cx[idx]*vy)/det[idx]
        s=(bx[idx]*vy-by[idx]*vx)/det[idx]
        t=1-r-s
        active=(r>=-1e-8)&(s>=-1e-8)&(t>=-1e-8)
        yield (y*w+x)[active],idx[active],np.stack([t[active],r[active],s[active]],1)

def visibility(w,h,tri,z,persp):
    faces=np.full(h*w,-1,np.int32)
    zbuf=np.full(h*w,-np.inf)
    weights=np.empty((h*w,3),np.float32)
    for px,f,bary in fragments(w,h,tri):
        depth=(bary*z[f]).sum(1)
        np.maximum.at(zbuf,px,depth)
        active=zbuf[px]==depth
        vis=px[active]
        faces[vis]=f[active]
        weights[vis]=bary[active]
    vis=np.flatnonzero(faces>=0)
    f=faces[vis]
    b=weights[vis]
    if persp:
        b*=z[f]
        b/=b.sum(1,keepdims=True)
    return vis,f,b

def bilinear(tex,u,v):
    x=np.floor(u).astype(int)
    y=np.floor(v).astype(int)
    a=(u-x)[:,None]
    b=(v-y)[:,None]
    return ((1-b)*((1-a)*tex[y,x]+a*tex[y,x+1])+b*((1-a)*tex[y+1,x]+a*tex[y+1,x+1]))

def axes(angle,elev):
    a,e=map(radians,(angle,elev))
    return np.array([[cos(a),0,-sin(a)],[sin(a)*sin(e),-cos(e),cos(a)*sin(e)],[sin(a)*cos(e),sin(e),cos(a)*cos(e)]]).T

class Studio:
    def __init__(self,path=OUTPUT):
        self.robe=GLB(path)
        self.hero=GLB(SOURCE)
        assert self.hero.joints==self.robe.joints
        assert np.array_equal(self.hero.ibm,self.robe.ibm)
        self.stand=standing(self.hero)
        self.tex={id(f.tex):(f.tex.astype('f')/255)**2.2 for f in (self.robe,self.hero)}
        self.pose()

    def pose(self,name='stand',frame=0,swap=None,solo=None):
        mat=self.stand if name=='stand' else sample_clip(self.hero,name,frame)
        objects=[(self.robe if swap is None or swap==i else self.hero,i) for i in range(4) if solo is None or solo==i]
        self.scene=meshdata(objects,mat)

    def view(self,w,h,angle,elev=3,span=None,center=(0,.9,0),margin=1.1,distance=None,aa=3):
        pts,faces,uv,tiles,tileof=self.scene
        W,H=w*aa,h*aa
        p=(pts-center)@axes(angle,elev)
        if span is None:
            lo=p.min(0)
            hi=p.max(0)
            p-=(lo+hi)/2
            span=margin*max(hi[1]-lo[1],(hi[0]-lo[0])*H/W)
        z=p[:,2]
        if distance:
            z=1/(distance-z)
            p[:,:2]*=distance*z[:,None]
        xy=p[:,:2]*(H/span)+[W/2,H/2]
        vis,f,b=visibility(W,H,xy[faces],z[faces],bool(distance))
        pixels=np.zeros((H*W,4),np.uint8)
        texcoord=(uv[faces[f]]*b[:,:,None]).sum(1)
        for tile_id in set(map(id,tiles)):
            use=np.array([id(t)==tile_id for t in tiles])[tileof[f]]
            col=bilinear(self.tex[tile_id],*texcoord[use].T)
            pixels[vis[use],:3]=np.uint8(np.clip(col,0,1)**(1/2.2)*255+.5)
        pixels[vis,3]=255
        return Image.fromarray(pixels.reshape(H,W,4)).resize((w,h),Image.Resampling.LANCZOS)

def turnaround(path,target,aa=2):
    studio=Studio(path)
    canvas=Image.new('RGB',(1800,850),(175,172,166))
    for i,angle in enumerate([0,-45,-90,-135,180]):
        image=studio.view(360,850,angle,4,span=1.91,aa=aa)
        canvas.paste(image,(360*i,0),image)
    canvas.save(target)

if __name__=='__main__':
    turnaround(OUTPUT,'tmp/turn.png')
