"""Unlit film strips and range checks from the packaged GLB."""
from moves import *
from playback import File
from proof import render,view,raster,Image,ImageDraw,ImageFont
from verify import FILE
from types import SimpleNamespace
from pathlib import Path
def projected(pair,eye=V(355,3300,2170),aim=V(0,0,600)):
    outward=unit(eye-aim)
    right=unit(np.cross(outward,Z))
    down=np.cross(outward,right)
    M=np.array([right,outward, -down])
    scale=norm(eye-aim)
    out=[]
    for m in pair:
        v=(m.p-aim)@M.T
        v[:,[0,2]]*=scale/(scale-v[:,1:2])
        out.append(SimpleNamespace(p=v,f=m.f,uv=m.uv))
    return out
def samples(gl,name,flat=False):
    return [gl.apply(gl.pose(name,t),flat) for t in np.linspace(0,lengths[name],12)]
def film(gl,name):
    # Uniform scale, vertical position and exposure in both bag states.
    w,h=244,223
    frames=[samples(gl,name,flat) for flat in [False,True]]
    im=Image.new('RGB',(w*12,h*6),(215,211,203))
    ImageDraw.Draw(im).rectangle((0,3*h,w*12,h*6),(189,188,183))
    for i,(a,b) in enumerate([(0,3),(90,4),(0,0)]):
        ms=frames[0]+frames[1]
        if i==2:ms=[projected(pair) for pair in ms]
        verts=[np.concatenate([m.p for m in pair])@view(a,b).T for pair in ms]
        top=min(np.min(v[:,1]) for v in verts)
        bottom=max(np.max(v[:,1]) for v in verts)
        scale=min((w-9)/max(np.ptp(v[:,0]) for v in verts),(h-10)/(bottom-top))
        for j,(pair,v) in enumerate(zip(ms,verts)):
            mid=(v.min(0)+v.max(0))/2
            mid[1]=bottom-(h-10)*.5/scale
            p=render(pair,gl.tex,a,b,w,h,scale=scale,ss=2,center=view(a,b).T@mid)
            im.paste(p,(j%12*w,(i+j//12*3)*h),p)
    im.save('tmp/film-'+name+'.png')
    im.resize((1320,round(im.height*1320/im.width)),Image.Resampling.LANCZOS).save('tmp/reel-'+name+'.png')
    print('Rendered',name,flush=True)
if __name__=='__main__':
    gl=File(FILE)
    for name in sys.argv[1:] or lengths:film(gl,name)
