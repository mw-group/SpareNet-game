import numpy as np
from PIL import Image,ImageDraw
from math import *
from playback import *
from atlas import raster
def draw(m,pos,ang=0,up=0,width=500,height=640,zoom=None,center=None,tint=None,ss=1):
    w=width*ss;h=height*ss
    a=radians(ang);u=radians(up)
    R=np.array([[cos(a),sin(a),0],[sin(a)*sin(u),-cos(a)*sin(u),-cos(u)],[sin(a)*cos(u),-cos(a)*cos(u),sin(u)]])
    p=pos@R.T
    if center is None:center=(p.min(0)+p.max(0))/2
    else:center=R@center
    if zoom is None:zoom=.94*min(width/np.ptp(p[:,0]),height/np.ptp(p[:,1]))
    p=(p-center)*zoom*ss+[w/2,h/2,0]
    tri=p[m.tris]
    v1,v2=(tri[:,1]-tri[:,0]),(tri[:,2]-tri[:,0])
    n=np.cross(v1,v2)
    vis=np.where(n[:,2]<0)[0]
    t,x,y,b=raster(tri[vis,:,:2],max(w,h))
    t=vis[t]
    d=np.sum(tri[t,:,2]*b,axis=1)
    mask=(x<w)&(y<h)
    x=x[mask];y=y[mask];b=b[mask];t=t[mask];d=d[mask]
    depth=np.full((h,w),-np.inf);np.maximum.at(depth,(y,x),d)
    mask=depth[y,x]==d
    x=x[mask];y=y[mask];t=t[mask];b=b[mask]
    if hasattr(m,'img'):
        uv=np.einsum('ij,ijk->ik',b,m.tc[t])*1024-.5
        i,j=np.floor(uv).astype(int).T;du,dv=(uv-np.floor(uv)).T
        def sample(i,j):return m.img[j,i,:3].astype('f')
        rgb=(sample(i,j)*(1-du[:,None])+sample(i+1,j)*du[:,None])*(1-dv[:,None])+(sample(i,j+1)*(1-du[:,None])+sample(i+1,j+1)*du[:,None])*dv[:,None]
        if tint:rgb[np.isin(m.keys[t],['puff','scarf','streamer'])]*=np.array(tint)/255
    else:
        nm=np.einsum('ij,ijk->ik',b,m.n[m.tris[t]])@R.T
        ao=np.einsum('ij,ij->i',b,m.occl[m.tris[t],0])
        rgb=np.array([240,186,126])*(.73+.3*(nm@[-.4,-.63,.62])-.6*ao)[:,None]
    out=np.zeros((h,w,4),'uint8');out[y,x,:3]=np.clip(rgb,0,255);out[y,x,3]=255
    im=Image.fromarray(out)
    return im.resize((width,height),Image.Resampling.LANCZOS) if ss>1 else im
def turn(m):
    im=Image.new('RGB',(1600,1020),(255,239,220))
    for i,a in enumerate([0,90,180,-38,-90,33,-135,145]):
        pic=draw(m,m.pos,a,36 if i==7 else 0,400,510,ss=2)
        im.paste(pic,(400*(i%4),510*(i//4)),pic)
    im.save("tmp/view.png")
if __name__=='__main__':
    import sys
    m=scene()
    if 'paint' in sys.argv:
        import paint,atlas
        m.img=atlas.bake(m,paint.paint).astype('uint8')
        Image.fromarray(m.img[::-1]).save('tmp/map.png')
    if 'jpg' in sys.argv:m.img=np.array(Image.open('tmp/biscuit.jpg'))[::-1]
    turn(m)
def poses(m,frames=None,path='tmp/poses.png',W=248,H=285):
    if frames is None:frames=[('idle',35),('idle',50),('carry',20),('walk',7),('run',3),('aim',20),('knead',14),('throw',10),('throw-big',22),('hit',8),('fall-back',26),('fall-front',25),('dizzy',4),('slide',15),('sad',30),('glad',17),('sad-2',46),('up',12),('up-front',25),('dodge',6)]
    im=Image.new('RGB',(W*5,H*ceil(len(frames)/5)),(255,240,221))
    for i,(name,k,*ang) in enumerate(frames):
        pic=draw(m,pose(m,name,k),*ang,width=W,height=H,ss=2,tint=(241,45,50))
        x=W*(i%5);y=H*(i//5)
        im.paste(pic,(x,y),pic);ImageDraw.Draw(im).text((x+4,y+4),name+' '+str(k),fill='#462532')
    im.save(path)
