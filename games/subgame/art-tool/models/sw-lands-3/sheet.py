"""Read the delivery GLBs, decode the embedded JPGs, and render one unlit contact sheet.
Run in the workspace with python3 sheet.py. All coordinates are metres in Blender axes.
"""
import io,math,functools
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from glbio import unpack_glb
from math import sin,cos,radians,pi
base=Path(__file__).resolve().parent
out=base/'out'
refs=base/'refs'
def unit(v):
    return v/np.linalg.norm(v)
def rgb(c):
    return np.asarray(c,dtype=np.float32)
def rect(u,v,U,V):
    return [(u,v),(U,v),(U,V),(u,V)]
@functools.lru_cache(None)
def load(name):
    path=(refs if name in ['sw-heap','sw-heap-top'] else out)/(name+'.glb')
    p,n,tex,f,data,js=unpack_glb(path)
    return p,tex,f,np.asarray(Image.open(io.BytesIO(data)).convert('RGB')),js['materials'][0].get('doubleSided',False)

class View:
    def __init__(self,w,h,eye,aim,field,aa=2,ortho=False,fog=0,paper=(231,226,214)):
        self.eye=np.array(eye)
        self.cam=unit(np.array(aim)-self.eye)
        self.right=unit(np.cross(self.cam,[0,0,1]))
        self.up=np.cross(self.right,self.cam)
        self.frame=np.stack((self.right,-self.up,self.cam),1)
        self.aa=aa
        self.w=w*aa;self.h=h*aa
        self.ortho=ortho
        self.mag=self.w/field if ortho else self.w/(2*math.tan(radians(field/2)))
        self.depth=np.full((self.h,self.w),-1e6,dtype=np.float32)
        self.color=np.empty((self.h,self.w,3),dtype=np.uint8)
        self.color[:]=paper
        self.fog=fog
        self.haze=rgb([235,228,216])
        self.paper=paper
    def draw(self,p,tex,f,img,twosided=False):
        c=(np.array(p)-self.eye)@self.frame
        depth=c[:,2]
        if self.ortho:
            xy=c[:,:2]*self.mag
            d=-depth
        else:
            d=1/depth
            xy=c[:,:2]*(self.mag*d[:,None])
        xy+=np.array([self.w*.5-.5,self.h*.5-.5])
        # Backface culling in screen space.
        f=np.asarray(f)
        q=xy[f]
        lo=np.maximum(0,np.ceil(q.min(axis=1))).astype(int)
        hi=np.minimum((self.w,self.h),np.ceil(q.max(axis=1))).astype(int)
        A=q[:,1]-q[:,0];B=q[:,2]-q[:,0]
        det=A[:,0]*B[:,1]-A[:,1]*B[:,0]
        mask=((hi>lo).all(1))&(depth[f].min(1)>.01)&((np.abs(det)>1e-7) if twosided else (det < -1e-7))
        if img is not None:tex=rgb(tex)
        for i in np.where(mask)[0]:
            x,y=lo[i];r,b=hi[i]
            a,j,k=f[i]
            if d[f[i]].max()<self.depth[y:b,x:r].min():continue
            X=np.arange(x,r,dtype=np.float32)-float(xy[a,0])
            Y=np.arange(y,b,dtype=np.float32)[:,None]-float(xy[a,1])
            u=X*float(B[i,1]/det[i])-Y*float(B[i,0]/det[i])
            v=Y*float(A[i,0]/det[i])-X*float(A[i,1]/det[i])
            dd=u*float(d[j]-d[a])+v*float(d[k]-d[a])+float(d[a])
            take=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)&(dd>self.depth[y:b,x:r])
            if not take.any():continue
            yy,xx=np.where(take)
            self.depth[y:b,x:r][take]=dd[take]
            if img is None:
                self.color[y:b,x:r][take]=tex
            else:
                u=u[take];v=v[take]
                if not self.ortho:
                    u*=float(d[j])/dd[take];v*=float(d[k])/dd[take]
                uv=tex[a]+u[:,None]*(tex[j]-tex[a])+v[:,None]*(tex[k]-tex[a])-.5
                s,t=uv.astype(int).T
                fu,fv=(uv-uv.astype(int)).astype('f').T
                def mix(a,b,k):
                    return a+(b.astype('f')-a)*k[:,None]
                self.color[y:b,x:r][take]=mix(mix(img[t,s],img[t,s+1],fu),mix(img[t+1,s],img[t+1,s+1],fu),fv)
    def model(self,name,shift=(0,0,0),turn=0,mirror=False,invert=False):
        p,st,f,img,two=load(name)
        angle=radians(turn)
        p=p.copy()
        if invert:p[:,2]=3-p[:,2];f=f[:,::-1]
        if mirror:p[:,0]*=-1;f=f[:,::-1]
        p=p@np.array([[cos(angle),sin(angle),0],[-sin(angle),cos(angle),0],[0,0,1]])+shift
        self.draw(p,st,f,img,two)
    def quad(self,points,box=None,color=None):
        self.draw(points,rect(*box) if box else color,[[0,1,2],[2,3,0]],load('sw-parapet')[3] if box else None,True)
    def finish(self):
        im=self.color
        if self.fog:
            for i in range(0,self.h,100):
                d=self.depth[i:i+100]
                t=np.exp(-self.fog/np.maximum(d,1e-7))[:,:,None]
                t[d<=0]=1
                im[i:i+100]=np.clip(self.haze+(im[i:i+100].astype('f')-self.haze)*t,0,255)
        return Image.fromarray(im).resize((self.w//self.aa,self.h//self.aa),Image.Resampling.LANCZOS)

def figure(view,origin,angle=0):
    # A plain, faceted scale figure, 1.8 metres from sole to crown.
    g=radians(angle)
    T=np.array([[cos(g),sin(g),0],[-sin(g),cos(g),0],[0,0,1]])
    def loft(levels,color,N=9):
        vertices=[];faces=[]
        for i,(x,y,z,w,d) in enumerate(levels):
            for j in range(N):
                t=(j+.25)*2*pi/N
                vertices.append([x+cos(t)*w,y+sin(t)*d,z])
                if i:
                    a=(i-1)*N+j;b=(i-1)*N+(j+1)%N
                    faces.extend([(a,b,b+N),(a,b+N,a+N)])
        view.draw(np.array(vertices)@T+origin,color,faces,None,True)
    for s in [-1,1]:
        x=.155*s;y=.075*s
        loft([(x,y+.04,0,.06,.144),(x,y+.04,.066,.063,.142),(x,y,.12,.054,.08),(x,y,.23,.055,.069),(s*.142,y,.36,.082,.09),(s*.132,y,.44,.068,.08),(s*.112,y+.025,.54,.076,.083),(s*.104,0,.81,.109,.125),(s*.10,0,.965,.098,.115)],(19,17,19))
        loft([(x,y,.12,.055,.078),(x,y,.19,.065,.071),(.124*s,y,.37,.085,.095),(.125*s,y,.42,.087,.095)],(30,27,28))
        loft([(.318*s,-.01,.77,.023,.025),(.322*s,.01,.82,.045,.064),(.323*s,.008,.873,.043,.06),(.314*s,.01,.927,.037,.043),(.296*s,-.005,1.08,.059,.068),(.275*s,-.028,1.16,.062,.07),(.24*s,-.013,1.34,.071,.082),(.193*s,0,1.435,.085,.105),(.177*s,.005,1.473,.04,.06)],(21,18,19))
    loft([(0,0,.736,.241,.163),(0,0,.822,.232,.153),(0,0,1.071,.177,.118),(0,0,1.164,.176,.112),(0,0,1.39,.242,.155),(0,0,1.453,.218,.117),(0,0,1.511,.097,.095),(0,0,1.608,.076,.077)],(24,21,22),12)
    loft([(0,-.012,1.293,.134,.159),(0,0,1.424,.255,.170),(0,0,1.49,.168,.129),(0,0,1.538,.11,.114)],(34,30,30),11)
    loft([(0,.013,1.513,.068,.079),(0,.01,1.585,.087,.105),(0,.014,1.693,.102,.115),(0,0,1.76,.079,.092),(0,0,1.786,0,0)],(22,19,20))
    loft([(0,-.047,1.576,.081,.068),(0,-.014,1.694,.114,.121),(0,-.016,1.763,.1,.096),(0,-.023,1.8,0,0)],(18,15,17))
    for j in range(10):
        a=j*2*pi/10
        loft([(.085*cos(a),.09*sin(a),1.676,.03,.03),(.085*cos(a),.09*sin(a),1.738,.033,.04),(.117*cos(a+.31),.111*sin(a),1.766+.019*sin(3*a),.001,.001)],(18,15,17),5)

def ground(v,blobs,wall=False):
    # Ray/ground intersection and soft projected contact shadows in the proof only.
    X=(np.arange(v.w,dtype='f')-v.w*.5+.5)/v.mag
    Y=(np.arange(v.h,dtype='f')-v.h*.5+.5)/v.mag
    wood=load('sw-parapet')[3][537:594,6:348].astype('f')
    for i in range(0,v.h,100):
        dy=Y[i:i+100,None]
        D=(v.cam[2]-dy*v.up[2]).astype('f')
        t=-float(v.eye[2])/np.minimum(-.001,D)
        x=float(v.eye[0])+t*(float(v.cam[0])+X*float(v.right[0])-dy*float(v.up[0]))
        y=float(v.eye[1])+t*(float(v.cam[1])+X*float(v.right[1])-dy*float(v.up[1]))
        if wall:
            a=(x*.19+y*.09)%2;b=(y*.32)%2
            tex=wood[(np.abs(b-1)*56).astype(int),(np.abs(a-1)*341).astype(int)]
            grad=np.minimum(1,44/t)
            c=rgb([239,234,224])+(tex-174)*.16*grad[:,:,None]
            c+=np.minimum(t[:,:,None]/44,2.0)*1.5
        else:
            c=v.color[i:i+100].astype('f')
        shade=np.zeros(x.shape,dtype='f')
        for bx,by,w,h,dark in blobs:
            if by+3*h<y.min() or by-3*h>y.max():continue
            loc=(x>bx-3*w)&(x<bx+3*w)&(y>by-3*h)&(y<by+3*h)
            dx=(x[loc]-bx)/w
            shade[loc]+=dark*np.exp(-dx*dx-((y[loc]-by)/h)**2)
        v.color[i:i+100]=np.clip(c*(1-np.minimum(shade,.8))[:,:,None],0,255)

def field():
    v=View(1600,620,(12,-48.54,6.72),(2.08,0,2.66),49.8,aa=2,fog=.0036)
    hero=(13.05,-20,0)
    blobs=[(hero[0],hero[1],.5,.24,.36),(hero[0]+.52,hero[1]-.1,.76,.19,.15)]
    row=[(i*4.14-18.63,.16*cos(i*5),0) for i in range(10)]
    for x,y,_ in row:
        for p in [-1.627,-.523,.425,1.619]:blobs.append((x+p,y,.55,.41,.255))
    for x in range(-16,11,2):blobs.append((x,7.84,1.96,.7,.19))
    ground(v,blobs,True)
    for j in range(3):
        for i in range(7):
            m=int(['0110100','1011001','0011101'][j][i])
            v.model('sw-heap-b' if (j+i)%2 else 'sw-heap',((i-3)*4-3,8,j*3),mirror=m,invert=(i,j) in [(0,0),(2,0),(5,0),(2,1),(3,1),(6,1),(1,2),(3,2),(6,2)])
    for i in range(7):v.model('sw-heap-top',((i-3)*4-3,8,9),mirror=i%3==0)
    for i,p in enumerate(row):v.model('sw-chairs-far',p,turn=[-5,4,-3,5,0][i%5],mirror=i%3==0)
    figure(v,hero,-11)
    return v.finish()

def gallery():
    v=View(1600,616,(2.45,-6,2.025),(-.35,0,.765),74,aa=2,fog=.014)
    v.haze=rgb([229,220,204])
    # Other side of the well, distant floors cut by deep openings.
    def wall(y,x,w,b,h,box):
        v.quad([(x,y,b+h),(x+w,y,b+h),(x+w,y,b),(x,y,b)],box)
    for floor in range(-2,3):
        z=floor*6.1-1.4
        for i in range(-13,4):
            x=i*6
            wall(19,x,6,z,6.1,(3,2,259,386))
            if i%2==0:
                wall(18.93,x+1.1,2.55,z,4.15,(369,193,514,246))
                wall(18.87,x+1,2.8,z+4.15,.34,(3,158,245,190))
                wall(18.87,x+.96,.25,z,4.15,(3,10,24,378))
                wall(18.87,x+3.57,.25,z,4.15,(89,10,112,378))
            wall(15.4,x,6,z-.61,.61,(10,607,915,730))
            wall(15.45,x,6,z-.94,.33,(359,190,883,244))
            v.quad([(x,15.4,z),(x+6,15.4,z),(x+6,19,z),(x,19,z)],(10,606,915,734))
        for i in range(-16,5):v.model('sw-parapet-far',(4*i,15.5,z))

    haze=np.clip(.36+(np.linspace(0,1,v.h)-.5)**2*.66,.25,.94)[:,None,None]
    v.color[:]=v.color*(1-haze)+rgb([230,222,209])*haze
    # Diffuse light lost in the well, with more air between deeper galleries.
    atten=np.maximum(0,np.linspace(-.42,.68,v.h))[:,None,None]
    v.color[:]=v.color*(1-atten)+rgb([105,98,94])*atten
    # The gallery paving is sampled from the supplied stone floor.
    for i in range(-12,6):
        for j in range(5):
            x=2*i;y=.11-j*1.08
            l=9+115*((i+2*j)%7)
            v.quad([(x,y,0),(x+2,y,0),(x+2,y-1.08,0),(x,y-1.08,0)],(l,607,l+116,734))
    # The open floor catches the paper sky.
    v.color[v.depth>.07]=v.color[v.depth>.07]*.71+rgb([238,230,218])*.29
    hero=(-1.65,-1.22,0)
    blobs=[(hero[0]+.04,hero[1],.4,.20,.55),(hero[0]-.45,hero[1]-.04,.9,.29,.34)]
    blobs.extend((i,-.17,1.48,.205,.31) for i in range(-12,13,2))
    ground(v,blobs)
    for i in range(6):v.model('sw-parapet',(-10+i*4,0,0))
    figure(v,hero,9)
    return v.finish()

def sample(name,w,h,az,el):
    p=load(name)[0]
    a=radians(az);e=radians(el)
    q=np.array([sin(a)*cos(e),-cos(a)*cos(e),sin(e)])
    center=(p.min(0)+p.max(0))*.5
    view=View(w,h,center+q*12,center,1,aa=3,ortho=True,paper=paper)
    c=(p-center)@view.frame
    view.eye+=view.frame@((c.max(0)+c.min(0))*.5)
    view.mag=.973*min(view.w/np.ptp(c[:,0]),view.h/np.ptp(c[:,1]))
    view.model(name)
    return view.finish()
paper=(232,227,215)
ink=(54,47,42)
faint=(122,110,94)
line=(174,163,145)
def font(size,name='Georgia.ttf'):return ImageFont.truetype(name,size)
def sheet():
    canvas=Image.new('RGB',(1600,2390),paper)
    draw=ImageDraw.Draw(canvas)
    def text(x,y,label,size,color=ink,style='Georgia.ttf',anchor='lm'):
        draw.text((x,y),label,fill=color,anchor=anchor,font=font(size,style))
    def rule(x,X,y,color=line,width=1):
        draw.line((x,y,X,y),fill=color,width=width)
    def title(y,number,name,caption):
        text(40,y+41,number,23,faint,'Georgia Italic.ttf')
        text(102,y+39,name,34)
        text(1556,y+41,caption,16,faint,'Menlo.ttc','rm')
    def row(y,name,h,views):
        for col in [0,1]:
            part='sw-'+name+('-far' if col else '')
            x=40+col*785
            rule(x,x+735,y)
            text(x,y+28,part,23)
            text(x+732,y+29,str(len(load(part)[2]))+' tris',16,faint,'Menlo.ttc','rm')
            for i,(az,el) in enumerate(views):
                w=[380,331][i]
                im=sample(part,w,h,az,el)
                canvas.paste(im,(x+404*i,y+59))
        return y+h+94
    title(0,'01','The Dropfields','50 m   /   chairs at distance')
    canvas.paste(field(),(0,80))
    y=row(739,'heap-b',286,[(0,0),(42,13)])
    y=row(y,'chairs',149,[(-18,6),(145,5)])
    rule(0,1599,y)
    title(y,'02','The Pillar','6 m   /   open gallery')
    canvas.paste(gallery(),(0,y+80))
    y=row(y+733,'parapet',152,[(13,14),(-148,20)])
    canvas.crop((0,0,1600,y)).save(out/'sheet.png')
if __name__=='__main__': sheet()
