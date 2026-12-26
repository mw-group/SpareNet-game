"""Orthographic unlit proof renderer for the final GLBs.
Interpolates the actual UVs at each covered sample. All depth comparisons
(including the fingers against the grip) are made in the same 3-D space.
"""
from readglb import Glb
from PIL import Image
import numpy as np, math

def pieces(g):
    return [(m['POSITION'],m['TEXCOORD_0'],f,g.tex) for m,f in g.mesh]

def unit(v):return v/np.linalg.norm(v)
def Xrot(x):
    c=math.cos(x);s=math.sin(x)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Yrot(x):
    c=math.cos(x);s=math.sin(x)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Zrot(x):
    c=math.cos(x);s=math.sin(x)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def orient(az,el=0,tilt=0):return Zrot(math.radians(tilt))@Xrot(math.radians(el))@Yrot(math.radians(az))
def align(a,b):
    a,b=unit(a),unit(b)
    x,y,z=np.cross(a,b);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+K+K@K/(1+a@b)

def render(items,scale,az=90,el=0,roll=0,ss=3,black=False):
    rot=orient(az,el,roll)*np.array([[scale],[-scale],[scale]])*ss
    groups=[(v@rot.T,uv,f,im) for v,uv,f,im in items]
    bounds=np.concatenate([p[:,:2] for p,*_ in groups])
    xy0=np.floor(bounds.min(0)/ss)-3
    size=np.ceil(bounds.max(0)/ss).astype(int)-xy0.astype(int)+3
    W,H=size*ss
    depth=np.full(W*H,-np.inf,dtype='f')
    pix=np.zeros((W*H,4),np.uint8)
    for v,uv,f,im in groups:
        v[:,:2]-=xy0*ss+.5
        tri=v[f]
        low=np.ceil(tri[:,:,:2].min(axis=1)).astype(int)
        high=np.floor(tri[:,:,:2].max(axis=1)).astype(int)
        wh=high-low+1
        counts=wh[:,0]*wh[:,1]
        tex=np.asarray(im)
        tw,th=im.size
        for i0 in range(0,len(f),512):
            ix=np.arange(i0,min(i0+512,len(f)))
            count=counts[ix]
            ids=np.repeat(ix,count)
            if len(ids)==0: continue
            offsets=np.arange(len(ids))-np.repeat(count.cumsum()-count,count)
            x0=low[ids,0]+offsets%wh[ids,0];y0=low[ids,1]+offsets//wh[ids,0]
            a,b,c=tri.transpose(1,0,2)
            ab=b-a;ac=c-a
            det=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]
            inv=1/np.where(abs(det)<1.e-8,1,det)
            dx=x0-a[ids,0];dy=y0-a[ids,1]
            l=(dx*ac[ids,1]-dy*ac[ids,0])*inv[ids]
            h=(dy*ab[ids,0]-dx*ab[ids,1])*inv[ids]
            inside=(abs(det[ids])>1.e-8)&(l>=-1e-7)&(h>=-1e-7)&(l+h<=1.0000001)
            idx=y0[inside]*W+x0[inside]
            ids=ids[inside];l=l[inside];h=h[inside]
            z=(a[ids,2]+l*ab[ids,2]+h*ac[ids,2]).astype('f')
            np.maximum.at(depth,idx,z)
            keep=z>=depth[idx]
            ii=idx[keep]
            if black:
                pix[ii,3]=255;continue
            p,q,r=uv[f[ids[keep]]].transpose(1,0,2)
            st=p+l[keep,None]*(q-p)+h[keep,None]*(r-p)
            s,t=(st*[tw,th]-.5).T
            x=np.floor(s).astype(int);y=np.floor(t).astype(int)
            fx=(s-x)[:,None];fy=(t-y)[:,None]
            col=(1-fy)*((1-fx)*tex[y%th,x%tw]+fx*tex[y%th,(x+1)%tw])+fy*((1-fx)*tex[(y+1)%th,x%tw]+fx*tex[(y+1)%th,(x+1)%tw])
            pix[ii,:3]=np.rint(col).astype('uint8');pix[ii,3]=255
    result=Image.fromarray(pix.reshape(H,W,4)).resize(tuple(size),Image.Resampling.LANCZOS)
    return result, -xy0.astype(int)

def paste(bg,r,x,y,anchor='center'):
    im,origin=r
    if anchor=='center':origin=(im.width/2,im.height/2)
    if anchor=='base':origin=(im.width/2,im.height-3)
    if anchor=='grip':origin=origin
    bg.paste(im,(round(x-origin[0]),round(y-origin[1])),im)

def aim(m,offset,goal,frame,pole):
    # Pose the existing two bone arm. Preserve its measured lengths and
    # right/left handed wrist frames. The fingertip joints travel with it.
    grip=3+offset;wrist=4+offset;elbow=5+offset;upper=6+offset
    hand=np.eye(4)
    hand[:3,:3]=frame;hand[:3,3]=goal
    transform=hand@np.linalg.inv(m[grip])
    start=m[upper][:3,3];bend=m[elbow][:3,3];end=m[wrist][:3,3]
    target=(transform@m[wrist])[:3,3]
    L1=np.linalg.norm(bend-start);L2=np.linalg.norm(end-bend)
    D=np.linalg.norm(target-start)
    d=unit(target-start)
    center=(L1**2+D**2-L2**2)/(2*D)
    perp=unit(pole-d*(d@pole))
    if D>L1+L2+.001:print('overreach',D-L1-L2)
    middle=start+d*center+perp*math.sqrt(max(0,L1*L1-center*center))
    for i in [grip,grip-1,wrist]:m[i]=transform@m[i]
    for i,old,new,pivot in [(elbow,end-bend,target-middle,middle),(upper,bend-start,middle-start,start)]:
        m[i]=m[i].copy();m[i][:3,3]=pivot;m[i][:3,:3]=align(old,new)@m[i][:3,:3]

def wield(hero,weapon,pose):
    if pose in (0,1):
        mats=hero.pose('ready',.06)
        # Wide two-handed guard. Edge carried out, elbows dropped.
        if pose==0:
            g=np.array([-.177,1.14,.461]);axis=unit(np.array([-.69,.61,.445]))
        else:
            g=np.array([-.17,1.02,.431]);axis=unit(np.array([-.78,-.38,.53]))
        side=unit(np.cross(axis,[0,-1,.33]))
        frame=np.stack([side,axis,np.cross(side,axis)],axis=1)
        aim(mats,0,g,frame@Yrot(-.64),np.array([-.92,-1,-.8]))
        aim(mats,6,g-axis*.24,frame@Yrot(.67),np.array([1,-.96,-.5]))
    else:
        a,t={2:('ready',0),3:('guard',0),4:('idle',0),5:('light1',.37),6:('run',0),7:('parry',.16),8:('light3',.51),9:('run',.18)}[pose]
        mats=hero.pose(a,t)
        frame=mats[3][:3,:3];g=mats[3][:3,3]
    items=[(v,u,f,hero.tex) for v,u,f in list(hero.skin(mats))[:-1]]
    v,u,f,tex=pieces(weapon)[0]
    items.append((v@frame.T+g,u,f,tex))
    return items

keys=['greatrule','minutehand','hookaxe','ropeknife']
def loadset():return [Glb('out/sw-'+s+'.glb') for s in keys]+[Glb('refs/sw-sword.glb')]
if __name__=='__main__':
    hero=Glb('refs/sw-hero.glb')
    weapons=loadset()
    sheet=Image.new('RGB',(1720,1700),(188,183,176))
    for row,i in enumerate([0,1,2,4,5]):
        items=wield(hero,weapons[min(row,3)],i)
        for col,az in enumerate([0,45,90,145]):
            r=render(items,152,az,6,ss=2)
            paste(sheet,r,215+col*430,170+row*340)
    sheet.save('tmp/poses.png')
