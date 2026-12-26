"""The inspection prop uses the local Y and Z of the socket in the GLB."""
from glbio import *
basis=rest['gripR'][1][:,[2,0,1]]
def mount(f):return f.pos('gripR'),f.rot('gripR')@basis
def make_prop():
    verts=[];faces=[];colors=[]
    def tri(i,j,k,c):faces.append((i,j,k));colors.append(c)
    def quad(i,j,k,l,c):tri(i,j,k,c);tri(k,l,i,c)
    # cross section through the bearded edge and the hooked poll
    wood=(131,75,44);iron=(54,69,77);side=(36,49,58);steel=(163,193,202)
    for r,y in [(.017,-.16),(.017,.60)]:
        for j in range(12):
            u=j*np.pi/6;verts.append((r*cos(u),y,r*sin(u)))
    for j in range(12):
        i=(j+1)%12
        quad(j,i,i+12,j+12,np.array(wood)*(.95+.17*sin(j*.524)))
        if j>1:tri(0,j,j-1,side)
    def loft(rows,col,bevel=False):
        for j,(z,lo,hi,w) in enumerate(rows):
            n=len(verts)
            for x,y in [(w,lo),(w,hi),(-w,hi),(-w,lo)]:verts.append((x,y,z))
            if j:
                for k in range(4):
                    t=n+(k+1)%4
                    quad(n+k-4,t-4,t,n+k,(steel if bevel and j==len(rows)-1 else col) if k%2==0 else side)
            if j in [0,len(rows)-1]:quad(n,n+1,n+2,n+3,steel if j and bevel else side)
    loft([(-.035,.511,.623,.026),(.032,.51,.624,.026),(.075,.522,.647,.021),(.102,.507,.677,.015),(.119,.465,.735,.009)],iron,True)
    for j in range(10):
        u=-1+2*j/9
        n=len(verts)
        for x in [-1,1]:
            verts.extend([(x*.011,.60+.135*u,.128-.018*u*u),(x*.002,.60+.135*u,.17-.024*u*u)])
        if j:
            for k in [0,2]:quad(n+k-4,n+k-3,n+k+1,n+k,steel if j else iron)
            quad(n-3,n-1,n+3,n+1,steel)
    loft([(-.022,.517,.62,.022),(-.073,.541,.616,.018),(-.11,.524,.599,.014),(-.13,.492,.562,.01)],iron)
    loft([(-.109,.488,.548,.012),(-.12,.437,.521,.005),(-.13,.485,.556,.009)],iron)
    return np.array(verts),np.array(faces,'i'),np.array(colors,'B')
V,F,T=make_prop()
def axe(f):
    G,R=mount(f)
    return G+V@R.T,F,T
def edge(f):
    G,R=mount(f)
    return G+R@v(0,.6,.17)
