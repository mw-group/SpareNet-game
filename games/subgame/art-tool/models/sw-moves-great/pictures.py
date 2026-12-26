from draw import *
from solve import *
from math import pi
def proxy():
    pts=[];tri=[];colors=[]
    def band(sections,profile,palette):
        j=len(profile)
        for i,(l,w,h) in enumerate(sections):
            k=len(pts)
            for x,y in profile:pts.append([x*h,l,y*w])
            if i:
                for b in range(j):
                    c=(b+1)%j
                    tri.extend([[k+b-j,k+c-j,k+c],[k+b-j,k+c,k+b]])
                    colors.extend([palette[b%len(palette)]]*2)
            if i==0 or i==len(sections)-1:
                for b in range(2,j):
                    tri.append([k,k+b-1,k+b]);colors.append(palette[0])
    polished=[(243,249,240),(179,206,212),(140,173,189),(227,236,237)]*2
    profile=[(0,-1),(1,-.78),(1,0),(1,.78),(0,1),(-1,.78),(-1,0),(-1,-.78)]
    band([(.1,.06,.009),(1.417,.06,.009),(1.5,.004,.004)],profile,polished)
    disc=[(cos(i*pi/8),sin(i*pi/8)) for i in range(16)]
    band([(-.30,.017,.017),(.081,.017,.017)],disc,[(100,72,48),(130,93,64)])
    brass=[(179,130,72)]*5+[(236,195,122)]*7+[(198,145,85)]*4
    band([(-.33+.03*sin(a),.03*cos(a),.03*cos(a)) for a in np.linspace(-pi/2,pi/2,11)],disc,brass)
    band([(.062,.017,.124),(.068,.022,.135),(.094,.022,.135),(.10,.017,.124)],[(1,.72),(.96,1),(-.96,1),(-1,.72),(-1,-.72),(-.96,-1),(.96,-1),(1,-.72)],brass)
    band([(.061,.037,.041),(.088,.046,.048),(.099,.038,.039)],disc,brass)
    return np.array(pts),np.array(tri),np.array(colors,dtype='B')
steel,faces,colors=proxy()
tex=texture(walk)
def things(f,show=True,black=False):
    out=[(skin(body,f),body['F'],body['U'],tex if not black else np.empty(0,'B'),np.zeros((len(body['F']),3),'B'))]
    if show:out.append((steel@blade(f).T+f.pos('gripR'),faces,[],np.empty(0,'B'),colors))
    return out
def bounds(shot,cam):
    pts=np.concatenate([q[0] for q in shot])@cam.T
    return pts.min(0),pts.max(0)
def fit(shot,cam,w,h,maxs=1000,margin=6):
    lo,hi=bounds(shot,cam);x,y=(lo+hi)[:2]/2
    scale=min(maxs,(w-2*margin)/(hi[0]-lo[0]),(h-2*margin)/(hi[1]-lo[1]))
    return scale,x,-y
def review(code,gl=None):
    for ix,(a,e) in enumerate([(-90,3),(180,4),(-34,9),(0,5)]):
        cam=camera(a,e);W,H=223,211
        allimg=Image.new('RGB',(12*W,20*H),(33,42,51))
        D=ImageDraw.Draw(allimg)
        for j,n in enumerate(names):
            for i,t in enumerate(np.linspace(0,dur[n],12)):
                f=gl.pose('great-'+n,t) if gl else motion(n,t)
                shot=things(f,ix!=3,ix==3)
                p=fit(shot,cam,W,H-16,107)
                im=draw(W,H-16,shot,cam,*p,base=(36,47,58) if ix!=3 else (203,209,211))
                allimg.paste(im,(W*i,H*j+16))
                D.text((W*i+9,H*j+1),'%s   %.3f'%(n,t),fill='#f9daa1')
        allimg.save(f'tmp/{code}_{ix}.jpg',quality=92)
        allimg.resize((1440,int(allimg.height*1440/allimg.width)),Image.Resampling.LANCZOS).save(f'tmp/{code}_{ix}s.jpg',quality=88)
if __name__=='__main__':review(sys.argv[1],File(sys.argv[2]) if len(sys.argv)>2 else None)
