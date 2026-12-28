"""Flat, unlit orthographic renderer for the animation desk. Depth-tested skinned triangles."""
from asset import *
def sword():
    verts=[];faces=[];colors=[]
    def ring(points,cols):
        base=len(verts)
        for z,offset,w,d in points:
            j=len(verts)
            for a,b in [(1,0),(.74,1),(-.75,1),(-1,0),(-.75,-1),(.74,-1)]:
                verts.append((z,offset+w*a,d*b))
            if j>base:
                for i in range(6):
                    a=j+i;b=j+(i+1)%6
                    faces.extend([(a-6,b-6,b),(a-6,b,a)])
                    colors.extend([cols[i]]*2)
            if j==base or j==base+(len(points)-1)*6:
                faces.extend([(j,j+i,j+i+1) for i in range(1,5)])
                colors.extend([cols[2]]*4)
    edge=(246,238,208); flat=(143,183,202); dark=(66,99,119)
    ring([(.09+1.45*u,-.034*u**2,.035*(1-.11*u if u<.98 else .06),.011 if u<.98 else .002) for u in (0,.25,.5,.75,.96,1)],(edge,flat,dark,dark,(113,154,178),edge))
    ring([(-.31,0,.018,.018),(.08,0,.018,.018)],[(98,64,43)]*6)
    ring([(.071,0,.071,.015),(.084,0,.109,.019),(.099,0,.115,.017)],[(211,161,92)]*6)
    ring([(-.33+.03*cos(a),0,.032*sin(a),.032*sin(a)) for a in np.linspace(0,np.pi,8)],[(226,176,101)]*6)
    return np.array(verts),np.array(faces),np.array(colors)
V,F,T=sword()
def weapon(f):return f.pos('gripR')+V@basis(f).T
def camera(turn,elev):
    return (yaw(turn)@pitch(elev)@np.array([X,-Z,-Y]).T)
def scene(gl,f,small=False):
    P=gl.skin(f)
    if small:
        W=gl.skin(f,1)
    else:W=weapon(f)
    return np.vstack([P,W])
def arrays(gl,small=False):
    a=gl.meshes[0];b=gl.meshes[1] if small else None
    return np.vstack((a['F'],(b['F'] if small else F)+len(a['P']))),np.vstack((a['U'],b['U'] if small else np.zeros((len(V),2)))),len(a['F']) if not small else 100000
def paint(texture,mesh,pts,width,height):
    faces,uv,n=mesh
    v=pts[faces];lo=np.maximum(np.ceil(v.min(1)[:,:2]).astype(int),0);hi=np.minimum(np.floor(v.max(1)[:,:2]).astype(int),[width-1,height-1])
    w,h=np.maximum(hi-lo+1,0).T
    idx=np.repeat(np.arange(len(v)),w*h)
    r=np.arange(len(idx))-(np.cumsum(w*h)-w*h)[idx]
    x=lo[idx,0]+r%w[idx];y=lo[idx,1]+r//w[idx]
    a,b,c=v.transpose(1,2,0)
    p=a-c;q=b-c;det=p[0]*q[1]-p[1]*q[0];det[abs(det)<1e-12]=1e-12
    u=x-c[0,idx];s=y-c[1,idx]
    l=(q[1,idx]*u-q[0,idx]*s)/det[idx];m=(-p[1,idx]*u+p[0,idx]*s)/det[idx]
    good=(l>=0)&(m>=0)&(m+l<=1)
    l=l[good];m=m[good];idx=idx[good];pixel=y[good]*width+x[good]
    z=c[2,idx]+p[2,idx]*l+q[2,idx]*m
    depth=np.full(width*height,-1e6)
    np.maximum.at(depth,pixel,z)
    use=depth[pixel]==z
    px=pixel[use];f=idx[use];a,b,c=uv[faces[f]].transpose(1,2,0)
    ij=((a-c)*l[use]+(b-c)*m[use]+c)*len(texture)-.5
    i,j=np.maximum(0,np.minimum(ij,len(texture)-1.001)).astype(int)
    x,y=ij-[i,j]
    color=mix(mix(texture[j,i].T,texture[j,i+1].T,x),mix(texture[j+1,i].T,texture[j+1,i+1].T,x),y).T
    color[f>=n]=T[f[f>=n]-n]
    rgba=np.zeros((width*height,4),np.uint8);rgba[px,:3]=color;rgba[px,3]=255
    return rgba.reshape(height,width,4)
def load_tex(gl):
    from PIL import Image
    import io
    return np.asarray(Image.open(io.BytesIO(gl.tex)).convert('RGB'))
if __name__=='__main__':
    from PIL import Image,ImageDraw
    for small in [True,False]:
        gl=File('refs/sw-body.glb') if small else File()
        mesh=arrays(gl,small);tex=load_tex(gl)
        names=list(gl.clips)[:6]
        pic=Image.new('RGB',(1800,6*210),'#263341')
        for row,n in enumerate(names):
            for j,t in enumerate(np.linspace(0,gl.clips[n][0][-1],10,endpoint=False)):
                f=gl.pose(n,t)
                p=scene(gl,f,small)@camera(138 if row%2 else -34,9)
                s=min(168/np.ptp(p[:,0]),184/np.ptp(p[:,1]))
                pts=(p-(p.max(0)+p.min(0))*.5)*s+[90,111,0]
                im=Image.fromarray(paint(tex,mesh,pts,180,210))
                pic.paste(im,(180*j,row*210),im)
            ImageDraw.Draw(pic).text((7,row*210),n)
        pic.save('tmp/accepted%d.jpg'%small,quality=94)
