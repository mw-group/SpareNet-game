"""Scale mock-up scene. All roof modules are instanced from decoded GLBs."""
from render import *
from roofs import Craft,proj,F,B,R,L,D,mix
atlas['wall']=decoded(Image.open('refs/masonry.jpg'))
def add(s,p,m,d=(0,0,1),ax=None):
    c=Craft()
    if isinstance(m,tuple) and len(m)==3:
        c.face(p,None,d,uv=np.zeros((len(p),2)))
        s.extend((a,np.array(uv),m) for a,uv,_ in c.tris)
    elif isinstance(m,str) and m=='wall':
        uv=np.array(p)[:,ax]*[293,-293]+[24,74]
        c.face(p,None,d,uv=uv)
        s.extend((a,np.array(st),'wall') for a,st,_ in c.tris)
    else:
        c.face(p,m,d,ax)
        s.extend((a,np.array(st),'set') for a,st,_ in c.tris)

def block(s,x,y,z,w,d,h,m,top=None,side=None):
    a=[(x+u*w/2,y+v*d/2,z) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    b=[(x,y,z+h) for x,y,z in a]
    add(s,b,top or m,ax=(0,1) if w>=d else (1,0));add(s,a,'back',D)
    for j,n in enumerate([F,R,B,L]):
        k=(j+1)%4
        ax=(j%2,2) if (w,d)[j%2]>=h else (2,j%2)
        add(s,[a[j],a[k],b[k],b[j]],m if j%2==0 else side or m,n,ax)
def tilt(a):
    c=cos(a);s=sin(a)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def turn(a):
    c=cos(a);s=sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])

def figure(s,xyz,angle):
    # A plain 1.80m traveller for scale. Dark cowl, long mantle and boots.
    def rings(data,col,k=9):
        last=None
        for x,y,z,w,d in data:
            ring=[(x+w*cos(2*np.pi*j/k+.18),y+d*sin(2*np.pi*j/k+.18),z) for j in range(k)]
            if last:
                for j in range(k):
                    a=j-1
                    f=round(4*sin(2*np.pi*j/k)+2*cos(2*np.pi*j/k))
                    shade=(col+f+2,col+f,col+f-2)
                    add(mesh,[last[a],last[j],ring[j],ring[a]],shade,(ring[j][0]-x,ring[j][1]-y,0))
            else:add(mesh,ring,(19,17,16),D)
            last=ring
        add(mesh,last,(col+5,col+4,col+1))
    mesh=[]
    for i in (-1,1):
        x=i*.137;y=.093*i
        rings([(x,y+.044,.008,.068,.14),(x,y+.05,.078,.065,.144),(x,y,.16,.054,.061),
          (x,y,.328,.073,.084),(x,y,.381,.082,.087),(x*.89,y,.4,.06,.07)],24,7)
        rings([(x,y,.39,.066,.078),(x*.85,y+.026,.52,.081,.089),(x*.9,y,.665,.111,.108),(x*.65,0,.94,.112,.123)],29,8)
        rings([(i*.322,y,.79,.043,.054),(i*.32,y,.9,.059,.071),(i*.292,y,.95,.055,.062),
               (i*.277,y*.6,1.12,.072,.078),(i*.234,0,1.368,.085,.095),(i*.177,0,1.462,.082,.113)],30,8)
    rings([(0,-.044,.68,.276,.19),(0,-.012,.86,.244,.175),(0,0,1.046,.178,.124),(0,0,1.309,.243,.147),(0,0,1.448,.19,.112)],27)
    rings([(0,0,.96,.206,.148),(0,0,1.025,.19,.14)],19)
    rings([(0,-.023,1.267,.319,.179),(0,0,1.41,.31,.16),(0,0,1.507,.185,.138),(0,.013,1.542,.127,.108)],37,11)
    rings([(0,0,1.484,.091,.111),(0,.038,1.576,.1,.115),(0,.021,1.71,.111,.13),(0,0,1.78,.079,.092),(0,0,1.8,.04,.046)],26)
    for p,u,m in mesh:s.append((np.array(p)@turn(angle).T+xyz,u,m))
    for j,(w,h,col) in enumerate([(.56,.245,185),(.36,.16,135)]):
        add(s,[(xyz[0]-.075+w*cos(i*.48332),xyz[1]+h*sin(i*.48332),-.002+.001*j) for i in range(13)],(col+7,col+1,col-6))

def opening(s,x,width,sill,high,door=False):
    # Local facade, outside towards -Y
    sub=[]
    block(sub,0,-.031,sill,width,.055,high,'pit')
    for i in [-1,1]:block(sub,i*(width*.5+.057),-.072,sill-.035,.125,.155,high+.075,'oak' if i<0 else 'hewn','shade','shade')
    block(sub,0,-.088,sill+high,width+.55,.234,.172,'split','shade','axe')
    block(sub,0,-.081,sill-.085,width+.38,.22,.114,9 if door else 'hewn',1)
    if door:
        for i in range(6):
            block(sub,width*((i+.5)/6-.5),-.073,sill,width/6-.014,.06,high-.063,['shade','axe','shade','hewn','shade','axe'][i])
        for offset in [.24,high-.43]:
            block(sub,0,-.119,sill+offset,width-.04,.063,.104,'back')
        for k in range(3):
            block(sub,0,-.235-.296*k,.002,width+.43+.21*k,.36,sill-.13*k,[8,7,0][k],[3,1,10][k])
    else:
        for i in [-1,1]:
            block(sub,.166*width*i,-.084,sill,.047,.058,high,'shade')
        block(sub,0,-.092,sill+high*.63,width,.08,.045,'axe')
    for p,u,m in sub:s.append((np.array(p)+[x,0,0],u,m))

def walls(s):
    for sign in [-1,1]:
        add(s,[(-4,3*sign,0),(4,3*sign,0),(4,3*sign,3.2),(-4,3*sign,3.2)],'wall',(0,sign,0),(0,2))
        add(s,[(4*sign,-3,0),(4*sign,3,0),(4*sign,3,3.19),(4*sign,0,5.095),(4*sign,-3,3.19)],'wall',(sign,0,0),(1,2))
        # dark plate and tie timber below the overhang
        block(s,0,sign*3.008,2.903,8.02,.076,.227,'shade','back')
        block(s,4.01*sign,0,3.083,.103,6,.158,'shade','back','split')
        for i in range(8):
            block(s,i-3.5,sign*3.015,0,1,.117,.248,[8,7,0,9][i%4],21)
        for i in range(6):
            block(s,4.024*sign,i-2.5,0,.105,1,.248,5,24,[7,5,8][i%3])
        for j in [-1,1]:
            block(s,sign*3.909,j*2.924,.244,.197,.193,2.78,'split','shade','hewn')
        facade=[]
        opening(facade,-.59,1.17,.389,1.974,True)
        opening(facade,-2.737,.818,1.21,1.002)
        opening(facade,2.32,1.14,1.09,1.155)
        s.extend((p@turn(np.pi if sign==1 else 0).T+[0,3*sign,0],u,m) for p,u,m in facade)
        gable=[]
        opening(gable,0,.63,3.442,.797)
        for xx in [-1.481,1.481]:opening(gable,xx,.754,1.14,1.126)
        s.extend((p@turn(sign*np.pi/2).T+[4*sign,0,0],u,m) for p,u,m in gable)

def exterior(old=False,far=False,man=True):
    s=[];walls(s)
    # Contact on the plain studio ground
    for i,(w,d,l) in enumerate([(4.59,3.41,206),(4.23,3.19,176),(4.107,3.09,112)]):
        add(s,[(-w-.09,-d,-.008+i*.002),(w,-d,-.008+i*.002),(w,d+.16,-.008+i*.002),(-w-.361,d+.102,-.008+i*.002)],(l+5,l,l-9))
    if man:figure(s,(2.397,-4.67,0),.59)
    alpha=radians(32); length=3/cos(alpha)
    variant='-far' if far else ''
    for side in (1,-1):
        rot=turn(0 if side==1 else np.pi)@tilt(alpha)
        def roof(key,x,y,z=0,mirror=1,cut=None):
            def edit(p):
                p[:,:,0]=x+p[:,:,0]*mirror
                if mirror<0:p[:,:,0]*=-1
                p[:,:,1]+=y;p[:,:,2]+=z
                if key.startswith('verge') and y>2:
                    p[:,:,1]+=.15*np.clip((p[:,:,1]-y)/1.06,0,1)
                    p[:,:,2]-=.050*np.clip((p[:,:,1]-y)/1.21,0,1)
                if cut is not None:p[:,:,1]=np.clip(p[:,:,1],*cut)
                return p
            # Reflect the left barge before applying the pitch.
            row=parts(key+variant,(0,-3*side,3.2),rot@np.diag([mirror,1,1]),edit)
            for p,u,m in row:
                p[:,2]-=.12*(1-np.minimum(1,np.abs(p[:,0])/4))*(1-np.minimum(1,np.abs(p[:,1])/3))
                if np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0]))>.000001:s.append((p,u,m))
        if old:
            tmp=[];block(tmp,0,(length-.4)/2,-.09,8.55,length+.4,.173,8,(225,738,344,143,0,0),7)
            s.extend((np.array(p)@rot.T+[0,-3*side,3.2],u,m) for p,u,m in tmp)
            continue
        # The roof is laid over the room's plank lining, also visible
        # from below along the narrow projection beyond the gable.
        for y,d in [(0,.02)]:
            plane=[[x,yy,z] for x,yy,z in [(-4.21,-.38,-.058),(4.21,-.38,-.058),(4.21,length,-.058),(-4.21,length,-.058)]]
            hull=np.array(plane)@rot.T+[0,-3*side,3.2]
            add(s,hull,'soot')
            add(s,hull,'shade',D)
        for j,x in enumerate([-2,2]):
            roof('eave',x,0)
            for i in range(3):
                slug=['a','b'][(j+i+(side<0))%2]
                if side==1 and j==1 and i==1:slug='gone'
                roof('slates-'+slug,x,.256+i)
        for j in [-1,1]:
            for i in [-1,0,1,2]:
                roof('verge',4*j,i+.256,0,j,(-.43,length-.01))
        if side==1:roof('weight',-1.538,1.694,.116)
    if not old:
        # The exposed ends of the lining sit in the gable fascia.
        for i in [-1,1]:
            for j in [-1,1]:
                x=i*4.035
                add(s,[(x,0,5.095),(x,j*3.15,3.12),(x,j*3.15,2.96),(x,0,4.94)],'shade',(i,0,0),(1,2))
        for x in [-2,2]:
            def sag(p):
                p[:,:,2]-=.12*(1-np.clip(np.abs(p[:,:,0]+x)/4,0,1))
                p[:,:,0]=(p[:,:,0]+x)*1.083-x
                return p
            s+=parts('ridge'+variant,(x,0,3.2+3*tan(alpha)-.015),edit=sag)
    return s

def inside():
    s=[]
    for j in range(14):
        a=-2.6+j*5.2/14;b=a+5.2/14
        add(s,[(-3.65,a,0),(3.65,a,0),(3.65,b,0),(-3.65,b,0)],['hewn','oak','split'][j%3],ax=(0,1))
    for i in [-1,1]:
        add(s,[(-3.65,i*2.6,0),(3.65,i*2.6,0),(3.65,i*2.6,3.2),(-3.65,i*2.6,3.2)],'wall',(0,-i,0),(0,2))
        add(s,[(3.65*i,-2.6,0),(3.65*i,2.6,0),(3.65*i,2.6,3.19),(3.65*i,0,4.879),(3.65*i,-2.6,3.19)],'wall',(-i,0,0),(1,2))
        block(s,0,i*2.542,3.08,7.3,.177,.22,'split')
        w=[];opening(w,.96,1.13,1.018,1.289);opening(w,-1.65,.824,1.08,1.09)
        s.extend((p@turn(np.pi if i<0 else 0).T+[0,i*2.6,0],u,m) for p,u,m in w)
        for k in range(9):
            a=k*2.6/9;b=(k+1)*2.6/9
            add(s,[(-3.65,a*i,4.874-.625*a),(3.65,a*i,4.874-.625*a),(3.65,b*i,4.874-.625*b),(-3.65,b*i,4.874-.625*b)],['shade','axe','hewn','oak2'][k%4],D,(0,1))
        for x in np.arange(-3.42,3.61,1.14):
            tmp=[];block(tmp,x,0,-.18,.168,3.095,.18,'shade','shade','axe')
            s.extend((np.array(p)@tilt(-i*radians(32)).T+[0,i*1.3,4.056],u,m) for p,u,m in tmp)
    for x in [-2.28,0,2.28]:s+=parts('beam',(x,0,3.102),turn(np.pi/2))
    return s
def angles():
    return dict(street=([9.41,-14.2,1.57],[0,-.37,2.44],44),
                above=(np.array([0,-.69,2.20])+25*norm(np.array([10,-16,16.6])),[0,-.69,2.20],32.4),
                under=([1.792,-3.47,1.61],[.64,-3.111,3.16],67),
                room=([2.068,-1.056,1.54],[-.1,.143,3.13],86))
def shot(scene,size,name,ss=2):
    eye,aim,fov=angles()[name]
    return render(scene,size,eye,aim,fov=fov,ss=ss)
if __name__=='__main__':
    s=exterior()
    pic=Image.new('RGB',(1320,1480),paper)
    for n,xy,sz in [('street',(0,0),(1320,748)),('above',(0,750),(665,373)),('under',(667,750),(653,373)),('room',(0,1125),(658,351)),('street',(662,1125),(658,351))]:
        pic.paste(shot(inside() if n=='room' else exterior(old=True) if xy[0]==662 else s,sz,n,2),xy)
    compare(pic,'homes')
