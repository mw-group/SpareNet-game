from pictures import *
from inspect_pose import *
def view(names,fn='draft',views=(-90,180,-34),w=169,h=195,ts=None,gl=None):
    lib=walk if gl is None else gl
    setup(lib)
    if gl is None:lib.meshes=lib.meshes[:1]
    im=Image.new('RGB',(w*12,h*len(views)*len(names)),'white')
    for j,n in enumerate(names):
        T=np.linspace(0,duration[n],12) if ts is None else ts
        frames=[record(n,t) if gl is None else gl.pose('axe-'+n,t) for t in T]
        for i,a in enumerate(views):
            v=6 if a==-34 else 0
            bb=np.array([np.concatenate([points(lib.meshes[0],f),axe(f)[0]])@camera(a,v) for f in frames])
            s=min((h-17)/(-bb[:,:,1].min()+.17),(w-6)/(np.ptp(bb[:,:,0],axis=1).max()+.08))
            y=(j*len(views)+i)*h
            for k,(f,p) in enumerate(zip(frames,bb)):
                shift=np.clip(0,p[:,0].max()-(w/2-3)/s,p[:,0].min()+(w/2-3)/s)
                im.paste(frame(lib,f,w,h,s,a,v,shift,.17,bg=((242,241,236),(223,229,227))[i%2]),(w*k,y))
                ImageDraw.Draw(im).text((w*k+2,y),('%s '%n if k==0 else '')+'%.3f'%T[k],fill='#874f41')
    im.save('tmp/'+fn+'.png')
if __name__=='__main__':view(sys.argv[1:])
