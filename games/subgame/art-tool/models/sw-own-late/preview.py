"""Unlit orthographic GLB contact sheets. Rasterize UVs at the pixel centres."""
from files import *
from PIL import Image,ImageDraw,ImageFont
import io
def raster(w,h,scene,back=(36,46,57)):
    z=np.full(w*h,-np.inf)
    rgb=np.full((w*h,3),back,np.uint8)
    for src,m,p in scene:
        if not hasattr(src,'texture'):
            src.texture=np.array(Image.open(io.BytesIO(src.tex)).convert('RGB'))
        atlas=src.texture
        tri=p[m['F']]
        # Bin by projected area to bound scratch storage
        lo=np.maximum(0,np.ceil(tri[:,:,:2].min(1))).astype(int)
        dim=np.minimum([w,h],np.floor(tri[:,:,:2].max(1)).astype(int)+1)-lo
        sizes=np.maximum(0,dim).prod(1)
        for start in range(0,len(tri),750):
            ids=np.arange(start,min(start+750,len(tri)))
            n=sizes[ids].sum()
            a=np.repeat(ids,sizes[ids])
            k=np.arange(n)-np.repeat(sizes[ids].cumsum()-sizes[ids],sizes[ids])
            xx=lo[a,0]+k%dim[a,0];yy=lo[a,1]+k//dim[a,0]
            x,y=xx-tri[a,0,0],yy-tri[a,0,1]
            u,v=(tri[:,1]-tri[:,0]).T[:2];r,s=(tri[:,2]-tri[:,0]).T[:2]
            det=u*s-r*v
            inv=np.where(abs(det)>1e-11,1/np.where(det==0,1,det),np.nan)[a]
            j=(x*s[a]-y*r[a])*inv;l=(u[a]*y-v[a]*x)*inv
            ok=(j>=-1e-8)&(l>=-1e-8)&(j+l<=1.0000001)
            ix=(xx+yy*w)[ok];b=np.stack((1-j-l,j,l),1)[ok];a=a[ok]
            dep=np.einsum('ij,ij->i',tri[a,:,2],b)
            np.maximum.at(z,ix,dep)
            good=dep==z[ix]
            uv=np.einsum('ijk,ij->ik',m['U'][m['F'][a[good]]],b[good])
            th,tw=atlas.shape[:2]
            st=uv*[tw,th]-.5;ij=np.floor(st).astype(int)
            tx,ty=ij.T;s,t=(st-ij).T[:,:,None]
            rgb[ix[good]]=mix(mix(atlas[ty%th,tx%tw],atlas[ty%th,(tx+1)%tw],s),mix(atlas[(ty+1)%th,tx%tw],atlas[(ty+1)%th,(tx+1)%tw],s),t)+.5
    return Image.fromarray(rgb.reshape(h,w,3))
def scene(src,f,prop=None):
    result=[(src,src.meshes[0],src.skin(f))]
    if prop is None:
        if len(src.meshes)>1:result.append((src,src.meshes[1],src.skin(f,1)))
    elif prop:
        for m in prop.meshes:result.append((prop,m,m['P']@mount(f).T+f.pos('gripR')))
    return result
def camera(a,e):
    d=yaw(a)@pitch(-e)@Y
    r=yaw(a)@-X
    return np.column_stack((r,np.cross(r,d),d))
def photo(s,az,el,w,h,ss=2,bg=(36,46,57),scale=None,mid=None,ground=None):
    M=camera(az,el)
    ps=[p@M for _,_,p in s]
    P=np.vstack(ps)
    if mid is None:mid=(P[:,0].max()+P[:,0].min())/2
    if ground is None:ground=P[:,1].max()
    if scale is None:scale=min((w-10)/np.ptp(P[:,0]),(h-14)/np.ptp(P[:,1]))
    off=v(w*.5-mid*scale,h-7-ground*scale,0)
    args=[(src,m,(p*scale+off)*ss) for (src,m,_),p in zip(s,ps)]
    return raster(w*ss,h*ss,args,bg).resize((w,h),Image.Resampling.LANCZOS)
def label(im,xy,s,size=16,c='#f9deae',anchor='lt'):
    ImageDraw.Draw(im).text(xy,s,font=ImageFont.load_default(size),fill=c,anchor=anchor)
def examples():
    actions=[(body,n) for n in body.clips]+[(File('refs/sw-moves-sword.glb'),'heavy'),(File('refs/sw-moves-maul.glb'),'maul-heavy'),(maul,'maul-ready')]
    w,h=175,178
    canvas=Image.new('RGB',(w*10,(h+24)*len(actions)),(25,34,45))
    for j,(src,n) in enumerate(actions):
        y=(h+24)*j
        label(canvas,(6,y+5),n if j!=6 else 'heavy (sw-moves-sword)')
        for i,t in enumerate(np.linspace(0,src.clips[n][0][-1],10,endpoint=j>1)):
            f=src.pose(n,t)
            im=photo(scene(src,f),112,9,w,h)
            canvas.paste(im,(w*i,y+24))
    canvas.save('tmp/refs.jpg',quality=96)
if __name__=='__main__' and 'refs' in sys.argv:examples()
