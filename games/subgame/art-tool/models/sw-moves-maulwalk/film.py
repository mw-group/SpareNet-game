"""Unlit orthographic proofing of the actual indexed glTF triangles.
No lights, colour tint, normal shading or post-processing on the model."""
from scene import *
from PIL import Image, ImageDraw, ImageFont
import io
def raster(p,F,U,tex,w,h):
    tri=p[F]
    a,b,c=tri.transpose(1,0,2)
    e=b-a; f=c-a; det=e[:,0]*f[:,1]-f[:,0]*e[:,1]
    x,y=np.maximum(np.ceil(tri[:,:,:2].min(1)),0).astype(int).T
    hi=np.minimum(np.floor(tri[:,:,:2].max(1)),[w-1,h-1]).astype(int)
    nw=hi[:,0]-x+1; nh=hi[:,1]-y+1
    counts=np.where((abs(det)>1e-10)&(nw>0)&(nh>0),nw*nh,0)
    i=np.repeat(np.arange(len(F)),counts)
    k=np.arange(len(i))-np.repeat(counts.cumsum()-counts,counts)
    dx=x[i]+k%nw[i]-a[i,0]; dy=y[i]+k//nw[i]-a[i,1]
    u=(dx*f[i,1]-dy*f[i,0])/det[i]; vv=(dy*e[i,0]-dx*e[i,1])/det[i]
    inside=(u>=-1e-6)&(vv>=-1e-6)&(u+vv<=1.000001)
    i=i[inside];k=k[inside];u=u[inside];vv=vv[inside]
    px=x[i]+k%nw[i]+(y[i]+k//nw[i])*w
    z=a[i,2]+e[i,2]*u+f[i,2]*vv
    Z=np.full(w*h,-np.inf)
    np.maximum.at(Z,px,z)
    j=z>=Z[px]; idx=px[j]
    aa,bb,cc=U[F[i[j]]].transpose(1,0,2)
    uv=(aa+(bb-aa)*u[j,None]+(cc-aa)*vv[j,None])*[tex.shape[1],tex.shape[0]]-.5
    x,y=np.floor(uv).astype(int).T
    du,dv=(uv-np.floor(uv)).T[:,:,None]
    x=np.clip(x,0,tex.shape[1]-2);y=np.clip(y,0,tex.shape[0]-2)
    color=mix(mix(tex[y,x],tex[y,x+1],du),mix(tex[y+1,x],tex[y+1,x+1],du),dv)
    return idx,color
def view(az,el=0):
    look=yaw(az)@pitch(-el)@Y
    right=yaw(az)@X
    return np.stack([-right,np.cross(look,right),look]).T
class Studio:
    def __init__(self,gl):
        self.gl=gl
        self.T=np.array(Image.open(io.BytesIO(gl.image)).convert('RGB'),float)
        m,g=gl.meshes
        self.U=np.vstack([m['U'],g['U']])
        self.F=np.vstack([m['F'],g['F']+len(m['P'])])
    def get(self,n,t):
        pose=self.gl.pose(n,t)
        return np.vstack([points(m,pose) for m in self.gl.meshes])
    def draw(self,P,V,w,h,sc,mid,base,bg=(34,42,52),ss=2,floor=True):
        p=(P@V-[mid,0,0])*sc*ss+[w*ss*.5,base*ss,0]
        out=np.empty((h*ss,w*ss,3),np.uint8);out[:]=bg
        if floor:out[round(base*ss):]=np.add(bg,[6,7,8])
        i,c=raster(p,self.F,self.U,self.T,w*ss,h*ss)
        out.reshape(-1,3)[i]=np.clip(c+.5,0,255)
        im=Image.fromarray(out)
        return im.resize((w,h),Image.Resampling.LANCZOS) if ss>1 else im
def proofs(path,tag,views=[90],width=170,height=210,names=None,ss=1):
    gl=Scene(path);st=Studio(gl); names=names or list(gl.clips)
    for az in views:
        V=view(az,7 if az==140 else 0)
        out=Image.new('RGB',(width*12,(height+22)*len(names)),(20,26,33))
        ctx=ImageDraw.Draw(out)
        for j,n in enumerate(names):
            ts=gl.clips[n][0]; loop=n not in ('light','heavy','roll','hurt','maul-toss') and 'hit' not in n and 'light' not in n
            poses=[st.get(n,t) for t in np.linspace(0,ts[-1],12,endpoint=not loop)]
            allpts=np.vstack(poses)@V
            sx=max(np.ptp((p@V)[:,0]) for p in poses) if 'maul-' not in n or 'light' in n else np.ptp(allpts[:,0])
            sc=min((width-10)/sx,(height-12)/(0.065-allpts[:,1].min()))
            for i,p in enumerate(poses):
                x=(p@V)[:,0] if 'maul-' not in n or 'light' in n else allpts[:,0]
                im=st.draw(p,V,width,height,sc,(x.min()+x.max())/2,height-6-.065*sc,ss=ss,bg=(32+3*(i%2),40+3*(i%2),46+3*(i%2)))
                out.paste(im,(i*width,j*(height+22)+22))
            ctx.text((10,j*(height+22)+1),n,fill=(236,181,101),font=ImageFont.load_default(size=16))
        out.save('tmp/'+tag+str(az)+'.png')
def plate():
    from motion import speed
    from functools import lru_cache
    gl=Scene('out/sw-moves-maulwalk.glb'); render=Studio(gl)
    field=(34,43,52); black=(19,26,33); sand=(245,237,220); orange=(244,172,105); blue=(167,196,215)
    scale=2
    W=1600
    @lru_cache(None)
    def font(pt):return ImageFont.load_default(size=pt*scale)
    def text(x,y,label,pt=16,fill=sand,anchor='lm',bold=False):
        draw.text((x*scale,y*scale),label,font=font(pt),fill=fill,anchor=anchor,stroke_width=int(bold))
    def line(x,y,x2,y2,c):
        draw.line((x*scale,y*scale,x2*scale,y2*scale),fill=c,width=scale)
    def rectangle(x,y,w,h,col):
        draw.rectangle((x*scale,y*scale,(x+w)*scale-1,(y+h)*scale-1),fill=col)
    def put(p,V,x,y,w,h,sc,mid,base,bg=field,ss=2):
        # Oversample to preserve thin pieces of the haft in the reductions.
        img=render.draw(p,V,w*scale,h*scale,sc*scale,mid,base*scale,ss=ss,bg=bg)
        canvas.paste(img,(int(scale*x),int(scale*y)))
    V=view(90)
    panels=[]
    for name,(ts,_) in gl.clips.items():
        # Uniform twelfths. The sixth toss drawing is exactly the release.
        poses=[render.get(name,t) for t in np.arange(12)*ts[-1]/12]
        pts=np.vstack(poses)@V
        mid=(pts[:,0].max()+pts[:,0].min())*.5
        sc=min(87,120/np.ptp(pts[:,0]))
        h=int(np.ceil(-pts[:,1].min()*sc+25))
        panels.append((name,ts[-1]/30,poses,mid,sc,h))
    start=646
    H=start+sum(k[-1]+46 for k in panels)+22
    canvas=Image.new('RGB',(W*scale,H*scale),black)
    draw=ImageDraw.Draw(canvas)
    text(38,53,'MAUL',49,sand,bold=True)
    line(206,29,206,76,(77,95,109))
    text(230,40,'MOVEMENT',21,orange,bold=True)
    text(230,68,'11 actions     /     30 fps',17,blue)
    text(1306,54,'25 kg',22,orange,'rm',True)
    # Small corner view of the actual maul, in its original local coordinates.
    raw=Scene('refs/sw-maul.glb').arr(0)
    p=raw@C@yaw(-21).T@lean(-77).T
    temp=render.F
    render.F=gl.meshes[1]['F']+len(gl.meshes[0]['P'])
    ps=np.zeros((len(render.U),3));ps[-len(p):]=p
    prev=render.draw(ps,view(0),486,202,256,.606,139,ss=2,bg=black,floor=False)
    canvas.paste(prev,(1320*scale,2*scale))
    render.F=temp
    P=render.get('maul-ready',0)
    for i,(az,label) in enumerate([(0,'FRONT'),(90,'SIDE'),(180,'BACK'),(225,'REAR  3/4')]):
        vmat=view(az)
        pts=P@vmat
        mid=(pts[:,0].min()+pts[:,0].max())/2
        x=32+384*i
        put(P,vmat,x,106,384,477,203,mid,452,field,1)
        text(x+192,607,label,15,blue,'mm',True)
        line(x+192,555,x+192,562,orange)
    line(32,632,1568,632,(74,93,107))
    y=start
    for j,(name,seconds,poses,mid,sc,h) in enumerate(panels):
        key=name[5:]
        label='LOOP' if key!='toss' else 'RELEASE   0.30 s'
        text(32,y+20,'%02d'%(j+1),16,orange,'lm',True)
        text(76,y+19,name,23,sand,'lm',True)
        if key in speed:
            text(1272,y+20,'%.1f m/s'%norm(speed[key]),17,blue,'rm')
        text(1425,y+20,label,15,blue,'rm',True)
        line(1451,y+11,1451,y+29,(83,101,116))
        text(1566,y+19,'%.2f s'%seconds,19,sand,'rm',True)
        y+=41
        for i,p in enumerate(poses):
            x=32+128*i
            bg=field if i%2==0 else (38,47,56)
            put(p,V,x,y,128,h,sc,mid,h-11,bg)
            if key=='toss' and i==5:rectangle(x,y+h-4,128,3,orange)
        y+=h+5
    canvas.resize((W,H),Image.Resampling.LANCZOS).save('out/sheet.png')
    print('Motion sheet',W,H)
def traces():
    gl=Scene('out/sw-moves-maulwalk.glb'); studio=Studio(gl)
    im=Image.new('RGB',(1518,222*4),(19,26,33));draw=ImageDraw.Draw(im)
    for i,n in enumerate(gl.clips):
        x=(i%3)*506;y=(i//3)*222
        V=view(187,10)
        ts=gl.clips[n][0]
        for j,t in enumerate([0,ts[-1]*.25,ts[-1]*.5,ts[-1]*.75]):
            p=studio.get(n,t)
            im.paste(studio.draw(p,V,90,196,74,0,169,ss=2),(x+91*j,y+22))
        fs=[gl.pose(n,t) for t in ts]
        path=np.array([f.pos('gripR')+1.50*direction(f,'gripR') for f in fs])
        draw.text((x+4,y+2),n,fill=(230,205,170),font=ImageFont.load_default(size=15))
        for j,V in enumerate((view(90),view(0))):
            points=path@V
            pts=(points[:,:2]-points[:,:2].mean(0))*235+[x+432,y+65+97*j]
            draw.line(list(map(tuple,pts)),fill=(241,161,87),width=2)
            for p in pts[::10]:
                a,b=p;draw.ellipse([a-1,b-1,a+1,b+1],fill='white')
    im.save('tmp/traces.png')
if __name__=='__main__':
    if sys.argv[1]=='ref':
        proofs('refs/sw-body.glb','body',[90],132,166,ss=2)
        proofs('refs/sw-moves-maul.glb','maul',[90],155,184,['maul-light1','maul-run-hit'],2)
        proofs('refs/sw-moves-walk.glb','walk',[140],120,150,ss=2)
    elif sys.argv[1]=='sheet':plate()
    elif sys.argv[1]=='traces':traces()
    else:proofs('out/sw-moves-maulwalk.glb',sys.argv[1],[90,0,140],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4:] or None)
