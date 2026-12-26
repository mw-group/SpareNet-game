"""Unlit, perspective correct camera for the output buffers, in Blender Python.
Render to oversampled RGB arrays so the final typography can be done with PIL."""
from stage import *
from player import Model
def project(Q,ang=0,el=3,dist=None,focus=(0,0,.84)):
    az,elev=np.radians([ang,el]);c,s=np.cos(az),np.sin(az);u,v=np.cos(elev),np.sin(elev)
    M=np.array([[c,s,0],[s*v,-c*v,-u],[s*u,-c*u,v]])
    p=(Q-focus)@M.T
    if dist is not None:
        p[:,2]=1/(dist-p[:,2]);p[:,:2]*=p[:,2:]*dist
    return p
def raster(p,w,h,scale=None,center=None,bg=(224,222,214),black=False,dist=None):
    p=p.copy()
    if scale is None:scale=.936*min(w/np.ptp(p[:,0]),h/np.ptp(p[:,1]))
    if center is None:center=(p[:,:2].min(0)+p[:,:2].max(0))*.5
    p[:,:2]=(p[:,:2]-center)*scale+[w*.5-.5,h*.5-.5]
    q=p[F]
    a,b,c=q.transpose(1,0,2)
    det=(a[:,0]-c[:,0])*(b[:,1]-c[:,1])-(a[:,1]-c[:,1])*(b[:,0]-c[:,0])
    low=np.maximum(0,np.ceil(q[:,:,:2].min(1))).astype(int)
    high=np.minimum([w-1,h-1],np.floor(q[:,:,:2].max(1))).astype(int)
    dx,dy=(high-low+1).T
    area=np.where((dx>0)&(dy>0)&(det<-1e-6),dx*dy,0)
    # Parallel edge functions, then a Z buffer.
    i=np.repeat(np.arange(len(q)),area)
    j=np.arange(len(i))-np.repeat(np.cumsum(area)-area,area)
    x=low[i,0]+j%dx[i];y=low[i,1]+j//dx[i]
    sx=x-c[i,0];sy=y-c[i,1]
    r=(sx*(b[i,1]-c[i,1])-sy*(b[i,0]-c[i,0]))/det[i]
    t=(sy*(a[i,0]-c[i,0])-sx*(a[i,1]-c[i,1]))/det[i]
    ok=(r>=0)&(t>=0)&(r+t<=1)
    px=(y[ok]*w+x[ok]);i=i[ok];r=r[ok];t=t[ok]
    color=np.full((h*w,3),bg,np.uint8)
    if black:color[px]=[10,10,10]
    else:
        wt=np.stack([r,t,1-r-t],1)
        if dist is not None:wt*=q[i,:,2];z=wt.sum(1);wt/=z[:,None]
        else:z=(wt*q[i,:,2]).sum(1)
        depth=np.full(w*h,-1e15);np.maximum.at(depth,px,z)
        win=depth[px]==z
        uv=(wt[win,:,None]*UV[i[win]]).sum(1)
        uv=np.clip(uv*1024-.5,0,1022.999)
        u,v=uv.astype(int).T
        r,t=(uv-uv.astype(int)).T
        r=r[:,None];t=t[:,None]
        color[px[win]]=(1-t)*((1-r)*tex[v,u]+r*tex[v,u+1])+t*((1-r)*tex[v+1,u]+r*tex[v+1,u+1])
    return color.reshape(h,w,3)
angles=dict(notice=0,lean=-64,slump=39,press=-63,turn=15,hurt=-24,open=-24,killed=-48,rise=-33,die=-69)
def proof(texture):
    global tex,UV
    tex=texture;UV=acc(2)[F]
    m=Model('out/sw-moves-leaner.glb')
    def seq(qs,ang=0,el=3,dist=None,w=368,h=392,bg=(224,222,214),black=False):
        pp=[project(q,ang,el,dist) for q in qs]
        half=np.array([np.max(np.ptp(p[:,:2],axis=0)[0]) for p in pp]).max()*.5
        allp=np.concatenate(pp)
        dy=allp[:,1].max()-allp[:,1].min()
        scale=.923*min(w/(2*half),h/dy)
        cy=allp[:,1].min()+.5*dy
        return np.concatenate([raster(p,w,h,scale,((p[:,0].min()+p[:,0].max())/2,cy),bg,black,dist) for p in pp],axis=1)
    for name,n in lengths.items():
        qs=[m.pose(name,t) for t in np.linspace(0,n,12)]
        panels=[seq(qs),seq(qs,-90),seq(qs,0,np.degrees(np.arctan2(1.34,3.35)),np.hypot(3.35,1.34))]
        panels.append(seq(qs,angles[name],8 if name!='turn' else 23,w=396,h=492,bg=(237,234,225)))
        np.savez('tmp/'+name+'.npz',strip=np.concatenate(panels[:3]),select=panels[3])
    warnings=[m.pose(k,t) for k,t in [('lean',26),('press',12),('turn',15)]]
    q=m.pose('notice',0)
    np.savez('tmp/plates.npz',warnings=np.concatenate([seq(warnings,a,el,w=588,h=654,bg=(245,243,236),black=True) for a,el in [(0,6),(-90,3),(0,22)]]),
        **{'v'+str(i):raster(project(q,ang,el),w*2,960,scale=510,bg=(221,219,208)) for i,(ang,el,w) in enumerate([(0,2,346),(-90,3,278),(180,3,350),(-35,5,332)])},
        game=raster(project(q,0,21,3.61),540,458,220,center=(0,0),bg=(56,62,63),dist=3.61),
        far=raster(project(q,0,6,10),540,330,78,center=(0,0),bg=(56,62,63),dist=10))
    for name,ts,ang,el in [('turn',[0,4,6.6,8.4,15,18,19,20,21,22,23,25,28,34,40,46],5,38),('lean',[0,8,16,30,32,34,38,41,48,52,71,81,86,92,100,110],-61,6),('press',[0,4,7,12,15,17,19,20,21,22,23,24,26,30,36,42],-41,6),('slump',[0,1.4,4,7,12,15,18,22,27,43,60,64,67,70,73,77],-85,18),('die',[0,12,17,24,27,29,31,35,41,45,48,55,58,60,66,78],-67,10)]:
        np.save('tmp/'+name+'detail.npy',seq([m.pose(name,t) for t in ts],ang,el,w=472,h=484))
if __name__=='__main__':
    from PIL import Image
    proof(np.array(Image.open('tmp/original.jpg')))
