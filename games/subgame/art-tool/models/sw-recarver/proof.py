"""Software unlit contact proof, using exactly the GLB indices, palette and UVs."""
from export import *
import controls as ctrl
from paint import paint_atlas
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
def authored_pose():
    ms=assemble()
    ctrl.hang+=.02-ms[0].pose(idle(0))[:,2].min()
    init(ms)
    return ms
def prepare():
    ms=authored_pose()
    grey=np.array(Image.open('concept.png'),float)[:,:,:3].mean(2)
    A=paint_atlas(grey)
    Image.fromarray(np.clip(np.rint(A[:,:,:3][::-1]*255),0,255).astype('uint8')).save('tmp/scree.jpg',quality=95,subsampling=0,optimize=True)
    return ms
class Proof:
    def __init__(self,ms,W,H,ss=2,asset=None):
        self.im=np.full((H*ss,W*ss,3),[189,184,178],np.uint8)
        self.ss=ss;self.W=W;self.H=H;self.ms=ms
        source='tmp/scree.jpg'
        if asset:
            # Feed the unlit renderer the actual exported UVs, triangles
            # and JPEG. Use the original control rig for the stress poses.
            from verify_repaint import read
            g,blocks=read(asset)
            def get(i,fmt):
                return np.frombuffer(blocks[g['accessors'][i]['bufferView']],fmt)
            for m,mesh in zip(ms,g['meshes']):
                assert mesh['name']==m.name
                prim=mesh['primitives'][0]
                faces=get(prim['indices'],'<u2').reshape(-1,3)
                assert np.array_equal(faces,m.ff)
                m.uv=get(prim['attributes']['TEXCOORD_0'],'<f4').reshape(-1,2)
                m.ff=faces
                m.tri=m.ix[faces]
            source=BytesIO(blocks[g['images'][0]['bufferView']])
        self.tex=np.asarray(Image.open(source)).astype(float)
        self.grid=np.arange(max(self.im.shape))+.5
        self.z=np.full(self.im.shape[:2],-1e9)
        self.labels=[]
    def rect(self,x,y,w,h,c):
        s=self.ss
        self.im[int(y*s):int((y+h)*s),int(x*s):int((x+w)*s)]=c
    def view(self,f,x,y,scale,ang=0,el=0,origin=(0,0,0),cut=False,box=None,persp=None):
        s=self.ss
        x0,y0,x1,y1=[int(k*s) for k in (box or (0,0,self.W,self.H))]
        R=pitch(-el)@yaw(ang)
        for m in self.ms:
            if m.name==('end' if not cut else 'rope'):continue
            P=(m.pose(f)-origin)@R.T
            size=scale*s if not persp else (scale*s*persp/(persp-P[:,1]))
            X=x*s-size*P[:,0];Y=y*s-size*P[:,2]
            D=P[:,1]
            a,b,c=m.tri.T
            det=(X[a]-X[c])*(Y[b]-Y[c])-(X[b]-X[c])*(Y[a]-Y[c])
            xs=X[m.tri];ys=Y[m.tri]
            L=np.maximum(x0,np.ceil(xs.min(1)-.5).astype(int))
            U=np.maximum(y0,np.ceil(ys.min(1)-.5).astype(int))
            M=np.minimum(x1,np.ceil(xs.max(1)-.5).astype(int))
            N=np.minimum(y1,np.ceil(ys.max(1)-.5).astype(int))
            for j in np.flatnonzero((M>L)&(N>U)&(abs(det)>.0001)):
                l,u,r,b=L[j],U[j],M[j],N[j]
                i1,i2,i3=m.tri[j]
                xx=self.grid[l:r]-X[i3];yy=self.grid[u:b,None]-Y[i3]
                w0=(xx*(Y[i2]-Y[i3])-yy*(X[i2]-X[i3]))/det[j]
                w1=(-xx*(Y[i1]-Y[i3])+yy*(X[i1]-X[i3]))/det[j]
                w2=1-w0-w1
                z=w0*D[i1]+w1*D[i2]+w2*D[i3]
                rows,cols=np.nonzero((w0>=-1e-7)&(w1>=-1e-7)&(w2>=-1e-7)&(z>self.z[u:b,l:r]))
                if not len(rows):continue
                self.z[rows+u,cols+l]=z[rows,cols]
                ab=np.column_stack([w[rows,cols] for w in (w0,w1,w2)])
                if persp:
                    ab/=persp-D[m.tri[j]]
                    ab/=ab.sum(1,keepdims=True)
                tx,ty=(ab@m.uv[m.ff[j]]*1024-.5).T
                h=tx.astype(int);k=ty.astype(int)
                dx=(tx-h)[:,None];dy=(ty-k)[:,None]
                color=(1-dy)*((1-dx)*self.tex[k,h]+dx*self.tex[k,h+1])+dy*((1-dx)*self.tex[k+1,h]+dx*self.tex[k+1,h+1])
                self.im[u+rows,l+cols]=color.astype('uint8')
    def save(self,name):
        im=Image.fromarray(self.im)
        d=ImageDraw.Draw(im)
        for x,y,t,r,c,anc in self.labels:
            font=ImageFont.load_default(size=int(self.ss*r))
            d.text((x*self.ss,y*self.ss),t,fill=c,font=font,anchor=anc)
        im.resize((self.W,self.H),Image.Resampling.LANCZOS).save(name)
def preview(ms):
    p=Proof(ms,1700,1210)
    for i,ang in enumerate((0,90,180,-36)):
        p.view(idle(0),[215,599,1055,1424][i],541,373,ang,0,origin=(0,.21,0),box=(415*i,0,425*(i+1),603))
    for i,ang in enumerate((-90,65,24,0)):
        p.view([idle(37),idle(49),idle2(10),walk2(7)][i],236+404*i,1186,376,ang,0,origin=(0,.21,0),cut=i>=2,box=(415*i,610,425*(i+1),1210))
    p.save('tmp/proof.png')
if __name__=='__main__':
    ms=prepare();write(ms);preview(ms)
