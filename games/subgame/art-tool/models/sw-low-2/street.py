"""Stage the demonstration lane. Prop meshes come only from the GLB reader."""
from sheet import *
import random

def compose(aa=1):
    random.seed(63)
    load("eaves")
    w,h=1600*aa,930*aa
    f=1155*aa
    eye=np.array([.92,-5.45,2.01])
    R=camera([-.105,1,-.073])
    target=np.full((h,w,3),paper,dtype=np.uint8)
    depth=np.full((h,w),1000,dtype=np.float32)
    tag=np.zeros((h,w),dtype=np.int8)
    origin=(.50*w,.5*h)
    def draw(P,T,which=0,flat=None,cull=False):
        v=(np.array(P)-eye)@R
        z=v[:,:,2:3]
        v[:,:,:2]=v[:,:,:2]*f/z+origin
        for q,t in zip(v,T):
            if q[:,2].min()>.05:tri(target,depth,q,t,False,cull,flat,(tag,which))
    def plate(v,r,which=0,rotate=0,color=None):
        l,t,r,b=r
        q=[(l,b),(r,b),(r,t),(l,t)]
        q=q[rotate:]+q[:rotate]
        draw(np.array(v)[[[0,1,2],[0,2,3]]],np.array(q)[[[0,1,2],[0,2,3]]],which,color)
    def prop(name,x,y,z,ang=0):
        p,uv=load(name)
        a=radians(ang)
        rot=np.array([[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1]])
        draw(p@rot+(x,y,z),uv,4,cull=True)
    # The street floor is broken around the moving square, never underdrawn.
    yc=3.15
    xs=[-3.57,-1.94,1.94,3.57]
    chimney=[(-2.71,1.56),(2.68,3.89)]
    def paving(l,r,y,b,i):
        rects=[(16,935,380,1012),(771,791,1012,853),(770,854,1013,936),(12,854,385,932),(764,936,1010,998),(20,938,380,1011)]
        x,t,u,v=rects[i%len(rects)]
        w=min((u-x),max(80,(r-l)/(b-y)*abs(v-t)))
        x=random.uniform(x,u-w);u=x+w
        if random.random()<.52:x,u=u,x
        plate([(l,y,0),(r,y,0),(r,b,0),(l,b,0)],(x,t,u,v),1)
    rows=[-2.92,-1.92,-.91,.102,yc-1.94,yc-.97,yc,yc+.97,yc+1.94]+[yc+1.94+i*1.04 for i in range(1,29)]
    for i,(y,b) in enumerate(zip(rows,rows[1:])):
        if 4<=i<=7:
            paving(xs[0],xs[1],y,b,i)
            paving(xs[2],xs[3],y,b,i+2)
        else:
            cuts=[xs[0],-1.92 if i%2 else -1.1,1.18 if i%2 else 2.13,xs[3]]
            for j,(l,r) in enumerate(zip(cuts,cuts[1:])):paving(l,r,y,b,i*3+j+i//4)
    prop('sinkfloor',0,yc,0)
    for i,(x,y) in enumerate(chimney):prop('chimney',x,y,0,(-8,12)[i])
    # Two 4 m walls, each capped with a run of three kit eaves.
    for side in [-1,1]:
        x=side*3.55
        for i in range(3):
            y=-1.75+4*i
            plate([(x,y,0),(x,y+4,0),(x,y+4,4),(x,y,4)],(572,479,635,527) if (i+(side>0))%2 else (637,526,572,480),2)
            prop('eaves',x,y+2,4,-side*90)
    # Distant roof streets climb back into the paper haze.
    for side in [-1,1]:
        for i in range(4):
            x=side*(4.1+i*2.25)
            high=3.23+i*1.34
            y=10.25
            plate([(x,y,0),(x,38,0),(x,38,high),(x,y,high)],(575,479,637,528),2)
            plate([(x,y,high),(x,38,high),(x+side*2.25,38,high+.4),(x+side*2.25,y,high+.4)],(457,347,810,432))
            for j in range(6):
                prop('eaves-far',x,y+2+j*4,high,-side*90)
    for x in (-1,1):
        plate([(x*3.57,10,0),(x*4.44,10,0),(x*4.44,34,0),(x*3.57,34,0)],(867,14,905,463),1)
    # Higher tiers behind the two lane walls catch only the rim of the sky.
    for side in (-1,1):
        for j in range(8):
            x=side*(4.38+1.16*j)
            high=(5.79 if side<0 else 5.39)+j*1.33
            for i in range(6):
                y=-.4+4*i-.32*(j%2)
                r=high+.125*sin(2*i-j)
                plate([(x,y,r-1.98),(x,y+4,r-1.98),(x,y+4,r),(x,y,r)],(572,479,633,528),7)
                prop('eaves-far',x,y+2,r,-side*90)
    # A distant, long flight of buried streets meets the side courses.
    for j in range(9):
        y=22+j*.92
        z=5.12+j*1.12
        for k in range(6):
            x=-12.+4*k
            r=z+.11*sin(k+j*1.77)
            plate([(x,y,r-1.56),(x+4,y,r-1.56),(x+4,y,r),(x,y,r)],(579,483,632,527),7)
            prop('eaves-far',x+2,y,r)
    # Further streets seen beyond the opening. Layered at one metre intervals.
    for i in range(3):
        y=31.+1.68*i;high=1.+i*.91
        plate([(-12,y,0),(12,y,0),(12,y,high),(-12,y,high)],(574,479,636,525),2)
        for x in [-10,-6,-2,2,6,10]:
            prop('eaves-far',x,y,high)
    def post(x,y,high):
        # Unadorned squared piers from the same pair of timber strips.
        w=.215
        base=[(x+a*w,y+b*w,0) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        top=[(a,b,high) for a,b,_ in base]
        for k in range(4):
            j=(k+1)%4
            plate([base[k],base[j],top[j],top[k]],(834,18,909,470) if (k+(x<0))%2==0 else (1008,18,935,472),3)
    rows=[10.59,14.46,18.33,22.21]
    for y in rows:
        for x in (-3.34,3.34):post(x,y,3.49)
        prop('crossbeam',0,y,3.49)
    # A 1.8 m walking reference, modelled in dark silhouette. Back to camera.
    hx,hy=-.67,.54
    def man(rings,color,count=10):
        c=np.arange(count)*tau/count
        all=[]
        for z,x,y,a,b in rings:
            all.append(np.column_stack([hx+x+a*np.cos(c),hy+y+b*np.sin(c),np.full(count,z)]))
        for p,q in zip(all,all[1:]):
            faces=np.array([[p[i-1],p[i],q[i]] for i in range(count)]+[[p[i-1],q[i],q[i-1]] for i in range(count)])
            draw(faces,[None]*len(faces),5,color)
        for ring in (all[0],all[-1]):
            draw([ring[[0,i,i+1]] for i in range(1,count-1)],[None]*(count-2),5,color)
    for side in (-1,1):
        k=side
        man([(.03,.111*k,.205*k,.066,.098),(.16,.12*k,.196*k,.056,.073),(.346,.127*k,.106*k,.082,.085),(.407,.126*k,.093*k,.086,.087),(.495,.117*k,.085*k,.07,.065),(.574,.115*k,.069*k,.079,.088),(.828,.095*k,.026*k,.115,.113),(.99,.087*k,0,.105,.096)],(24,21,22) if side==1 else (18,16,18))
        man([(0 if k==1 else .035,k*.118,k*.246+.056,.072,.142),(.065,k*.119,k*.246+.054,.076,.144),(.128,k*.12,k*.205,.063,.082)],(17,15,17))
        man([(.34,k*.124,k*.12,.086,.093),(.389,k*.123,k*.104,.092,.095),(.403,k*.125,k*.095,.084,.09)],(35,31,30))
        man([(.766,k*.33,-.182*k,.039,.048),(.826,k*.332,-.182*k,.058,.057),(.932,k*.313,-.149*k,.047,.056),(.999,k*.302,-.123*k,.066,.063),(1.139,k*.288,-.111*k,.073,.071),(1.29,k*.269,-.075*k,.076,.083),(1.394,k*.23,-.064*k,.087,.097),(1.472,k*.182,-.037*k,.071,.098)],(22,19,21))
        man([(.943,k*.31,-.117*k,.059,.059),(.988,k*.30,-.116*k,.066,.062)],(40,34,32))
    man([(.68,-.01,-.03,.218,.17),(.702,.003,-.024,.231,.186),(.856,.01,-.01,.213,.174),(1.029,0,0,.166,.132),(1.157,0,0,.195,.138),(1.337,-.008,0,.235,.149),(1.443,-.004,0,.243,.135),(1.536,-.006,0,.109,.101),(1.63,-.008,0,.084,.088)],(26,23,24))
    man([(1.011,0,0,.186,.149),(1.057,0,0,.181,.147)],(17,15,17))
    man([(1.248,.008,-.124,.055,.055),(1.343,.006,-.104,.172,.103),(1.472,-.005,-.051,.238,.154),(1.533,-.009,0,.147,.149)],(37,32,30))
    man([(1.529,0,0,.096,.111),(1.613,0,.012,.115,.13),(1.697,-.005,.006,.117,.12),(1.766,-.002,0,.089,.09),(1.8,.009,0,.037,.043)],(16,14,17),12)
    for i in range(10):
        a=tau*i/10
        man([(1.49+.064*((i*7)%5)/5,.124*cos(a),.13*sin(a),.009,.008),(1.61,.092*cos(a),.093*sin(a),.042,.047),(1.708,.076*cos(a),.075*sin(a),.021,.034)],(16,14,17),4)
    for k in [-1,1]:
        man([(.529+(.037 if k==1 else 0),.241*k,-.196,.024,.046),(.609,.168*k,-.151,.119,.071),(.779,.116*k,-.134,.121,.064),(.975,.083*k,-.058,.088,.067)],(26,23,24),7)
        man([(1.465,.145*k,-.019,.006,.02),(1.558,.109*k,-.05,.036,.063),(1.689,.078*k,-.031,.032,.068)],(16,14,17),5)
        man([(1.516,.157*k,-.009,.005,.013),(1.594,.114*k,-.025,.018,.052),(1.661,.08*k,.01,.021,.04)],(16,14,17),5)
    # Paper-coloured distance fade. Soft contacts are confined to the staging
    # surfaces. The prop pixels retain their unlit base colour.
    for a in range(0,h,80):
        end=min(a+80,h)
        z=depth[a:end]
        v,u=np.ogrid[a:end,0:w]
        p=(u-origin[0])/f;q=(v-origin[1])/f
        X,Y,Z=[eye[i]+z*(R[i,2]+p*R[i,0]+q*R[i,1]) for i in range(3)]
        channel=tag[a:end]
        shade=np.ones(z.shape)
        wall=(channel==2)
        shade[wall]*=(1.21-.38*np.exp(-np.abs(Z[wall]-3.8)*2)-.25*np.exp(-np.abs(Z[wall])*4))
        floor=(channel==1)
        shade[floor]*=(1.045-.44*np.exp(-np.abs(np.abs(X[floor])-3.55)*2))
        for x,y,k,l in [(hx,hy,.26,.24)]+[(x,y,.44,.35) for x,y in chimney]+[(x,y,.23,.23) for y in rows for x in (-3.34,3.34)]:
            if y>Y.max()+3 or y<Y.min()-3:continue
            r2=((X-x)/k)**2+((Y-y)/l)**2
            shadow=((X-x+.27)/(.42+k))**2+((Y-y-.14)/(.21+l))**2
            shade[floor]*=1.-.56*np.exp(-r2[floor]*.76)-.26*np.exp(-shadow[floor]*1.29)
        shade[channel==1]*=1.05
        fog=1-np.exp(-np.maximum(z-6,0)**1.62*.0068-np.maximum(z-20,0)**1.4*.016)
        # The terraces are farther from the lane than the plain walls.
        far=channel==7
        fog[far]=np.minimum(.99,fog[far]+.052)
        c=target[a:end].astype(np.float32)*shade[:,:,None]
        target[a:end]=np.clip(c+(np.asarray(paper)-c)*fog[:,:,None],0,255)
    return Image.fromarray(target).resize((1600,930),Image.Resampling.LANCZOS)
if __name__=='__main__':
    im=compose(int(sys.argv[1]) if len(sys.argv)>1 else 1)
    im.save('tmp/street.png')
    compare(im,'lane',1200)
