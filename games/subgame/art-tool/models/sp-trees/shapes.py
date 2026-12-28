"""Low-resolution control cages. A ring is a list of IDs, with a duplicated
UV, never a duplicated position, where the cylindrical map closes."""
from math import sin,cos,pi,sqrt,tau
from mathutils import Vector, Matrix
import bpy
from paint import uv

def circle(a):
    return Vector((sin(a),-cos(a),0))
Z=Vector((0,0,1))
class Skin:
    def __init__(self,name):
        self.name=name
        self.verts=[]
        self.faces=[]
        self.maps=[]
        self.slots=[]
    def v(self,v):
        self.verts.append(Vector(v))
        return len(self.verts)-1
    def f(self,ids,coords,slot=0):
        self.faces.append(tuple(ids))
        self.maps.append(coords)
        self.slots.append(slot)
    def loop(self,n,fn):
        return [self.v(fn(tau*(j/n-.5))) for j in range(n)]
    def band(self,P,Q,key,v,w,slot=0,skip=(),warp=None):
        # Advance around both contours in angular order, joining unequal
        # resolutions at the closest pair of spokes.
        m,n=len(P),len(Q)
        def get(t,y):
            if warp:return warp(t,y)
            return uv(key,t,y)
        i=j=0
        while i<m or j<n:
            a,b=P[i%m],Q[j%n]
            c,d=P[(i+1)%m],Q[(j+1)%n]
            t,u=i/m,j/n
            if (2*i+1)*n<(2*j+1)*m or ((2*i+1)*n==(2*j+1)*m and
                    (self.verts[c]-self.verts[b]).length_squared<(self.verts[a]-self.verts[d]).length_squared):
                if i not in skip:self.f((a,c,b),(get(t,v),get((i+1)/m,v),get(u,w)),slot)
                i+=1
            else:
                if j not in skip:self.f((a,d,b),(get(t,v),get((j+1)/n,w),get(u,w)),slot)
                j+=1
    def end(self,ring,pt,key,v,w,slot=0,reverse=False):
        idx=self.v(pt) if not isinstance(pt,int) else pt
        m=len(ring)
        for i,a in enumerate(ring):
            face=(a,ring[(i+1)%m],idx)
            coords=(uv(key,i/m,v),uv(key,(i+1)/m,v),uv(key,(i+.5)/m,w))
            if reverse:
                face=face[::-1]
                coords=coords[::-1]
            self.f(face,coords,slot)
        return idx
    def object(self,mats):
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts,[],self.faces)
        mesh.update()
        assert not mesh.validate(verbose=True)
        for slot in sorted(set(self.slots)):mesh.materials.append(mats[slot])
        st=mesh.uv_layers.new(name='Atlas')
        for face,coords,slot in zip(mesh.polygons,self.maps,self.slots):
            for idx,co in zip(face.loop_indices,coords):
                st.data[idx].uv=co
            face.material_index=slot
            face.use_smooth=True
        ob=bpy.data.objects.new(self.name,mesh)
        print(self.name,len(mesh.polygons),'triangles',flush=True)
        return ob
    def size(self,w,d,h):
        bb=list(zip(*self.verts))
        sx=w/(max(bb[0])-min(bb[0]))
        sy=d/(max(bb[1])-min(bb[1]))
        sz=h/max(bb[2])
        for p in self.verts:
            p.x*=sx
            p.y*=sy
            if p.z>0:p.z*=sz

def base(s,n,r,h,core):
    old=None
    for rr,z,val in [(1,-.1,.015),(.977,.29*h,.31),(.794,.88*h,.65),(core,.79*h,.99)]:
        def shape(a):
            bump=.57*cos(4*a+.27)+.34*cos(3*a-.6)+.22*sin(2*a)
            return circle(a)*r*rr*(1+.09*bump)+Z*(z if z<0 else z+h*bump*.327)
        ring=s.loop(n,shape)
        if old:s.band(old,ring,'cuff',t,val)
        t,old=val,ring
    return old

def fir(kind):
    s=Skin('fir-'+kind)
    soft=kind=='round'
    lamps=kind=='lights'
    if soft:
        sizes=[(16,14,10),(13,12,9)]
        steps=[(.69,2.88,1.39,1.20),(2.88,4.96,1.079,1.10)]
    else:
        sizes=[(18,14,12),(15,12,10),(12,10,8)]
        if lamps:sizes=[(12,12,12),(12,12,10),(12,10,8)]
        steps=[(.94,2.44,1.39,1),(2.44,3.92,1.104,.973),(3.92,5.16,.823,.86)]
    ring=base(s,7,.63,.305,.53)
    up=s.loop(7,lambda a:circle(a)*(.226+.014*sin(a*3+1))+Z*steps[0][0])
    s.band(ring,up,'bark',.02,.965)
    ring=up
    hooks=[]
    for i,((n,m,k),(z,nextz,R,b)) in enumerate(zip(sizes,steps)):
        top=i==len(steps)-1
        A=(.08,2.71,1.2)[i]
        def profile(a,rr,h,flop):
            a1=a+.07*sin(3*a+A)
            flutes=(.62*cos((n//3)*a+A)+.34*cos(3*a+A*3)+.29*sin((n//2)*a+1))
            sweep=cos(a-1.2+i*2.14)
            flick=max(0,cos(a+(1.5 if i!=1 else 1.98)))**9
            delta=flop*(.185*flutes+.116*sweep-.077*cos(a*2-A))
            if not top:
                delta+=flick*(.228 if i==1 else .133)*flop*max(0,1-abs(h-.62)*2)
            if top:delta+=flop*.141*sin(a-.24)
            r=R*rr*(1+(.063*flutes+.032*sin(3*a+A)+.02*cos(2*a-.2))*(flop+.17))
            return circle(a1)*r+Vector((.074*sin(i*4)+(.088*(h*b)**2-.09 if top else 0),.035*cos(i*2),z+h*b+delta*b))
        # Elliptic green fringe turns back under a pillowy snow roll.
        last=.0
        for nn,rr,h,jig,val in [(n,.889,-.058 if not i else .052,.29,.060),(n,1.01,.164,.851,.161),
                             (n,.83,.562,.93,.312),(n,.979,.531,1.00,.374),
                             (n,1.032,.704,1.04,.505),(m,.88 if not soft else .913,1.004 if not soft else 1.25,.63,.691),
                             (k,.485 if not top else .588,(nextz-z)/b,.06,.99 if not top else .738)]:
            nr=s.loop(nn,lambda a:profile(a,rr,h,jig))
            if lamps and val==.691:
                s.band(ring,nr,'sash',0,1)
            elif top and last>=.505:
                vmap={.505:.248,.691:.488,.738:.631}
                s.band(ring,nr,'snow',vmap[last],vmap[val])
            else:s.band(ring,nr,'fir',last,val)
            if lamps and val==.374:
                for idx in nr[::n//6]:
                    P=s.verts[idx]
                    dr=Vector((P.x,P.y,0)).normalized()
                    hooks.append((P,dr,.152 if i==0 else .139 if i==1 else .115))
            ring,last=nr,val
    # The snow curls in the wind, through a succession of tilted planes.
    curl=[(8,.334,.229,5.438,.325,.738),(7,.231,.403,5.74,.735,.821),(6,.166,.62,5.88,1.34,.898),(5,.105,.793,5.84,1.92,.952)]
    if soft:curl=[(8,.412,.156,5.445,.28,.767),(7,.273,.279,5.76,.75,.794),(6,.157,.504,5.911,1.35,.913)]
    last=.631
    for n,r,x,h,theta,v in curl:
        nr=s.loop(n,lambda a: Vector((x+r*sin(a)*cos(theta),-.044-r*cos(a),h-r*sin(a)*sin(theta))))
        s.band(ring,nr,'snow',last,v)
        ring,last=nr,v
    s.end(ring,(.71 if soft else .887,-.036,5.78),'snow',last,.99)
    for P,dr,r in hooks:
        bell(s,P,dr,r)
    if soft:s.size(1.8,1.77,2.6)
    elif lamps:s.size(2.51,2.46,4.5)
    else:s.size(2.8,2.78,6)
    return s

def bell(s,P,dr,r):
    # The upper point is seated on the underside of the snow cornice.
    c=P+dr*(.99*r)-Z*1.02*r
    N=5 if dr.y<-.945 and r>.12 else 4
    p=s.loop(N,lambda a:c+circle(a+.41)*r*.945-Z*.379*r)
    q=s.loop(N,lambda a:c+circle(a-.37)*r*.93+Z*.402*r)
    s.end(p,c-Z*r,'bulb',.286,0,1,True)
    s.band(p,q,'bulb',.286,.707,1)
    s.end(q,P,'bulb',.707,1,1)

def far():
    s=Skin('fir-far')
    a=s.loop(4,lambda t:circle(t)*.57-Z*.1)
    b=s.loop(4,lambda t:circle(t)*.316+Z*.21)
    s.band(a,b,'cuff',0,.946)
    a=s.loop(4,lambda t:circle(t)*.23+Z*.9)
    s.band(b,a,'bark',.02,.984)
    b=a
    for n,r,z,lo,hi in [(6,1.445,1.122,.001,.214),(4,.67,2.43,.214,.985),(5,1.137,2.60,.015,.22),(5,.804,3.995,.22,.984)]:
        a=s.loop(n,lambda t:circle(t)*r+Z*(z+.1*cos(t*2+z)))
        s.band(b,a,'fir',lo,hi)
        b=a
    s.end(b,(.46,0,6),'fir',.152,.855)
    s.size(2.8,2.78,6)
    return s

def stump():
    s=Skin('stump')
    ring=None
    for radius,z,v in [(.403,-.1,.011),(.40,.027,.331),(.363,.078,.69),(.302,.072,.985)]:
        def lower(a):
            bump=.57*cos(5*a+1.2)+.38*sin(3*a)
            return circle(a)*radius*(1+.06*bump)+Z*(z if z<0 else z+.019*bump)
        row=s.loop(12,lower)
        if ring:s.band(ring,row,'cuff',last,v)
        ring,last=row,v
    last=.016
    def drip(a):
        return max(0,cos(a-1.09))**1.7+.68*max(0,cos(a+2.43))**2
    def shape(a,r,z,root):
        pull=.49*cos(6*a-.6)+.28*cos(3*a+.1)+.32*sin(4*a-1)
        return circle(a+.047*sin(a*3))*r*(1+pull*root)+Vector((-.008*z,.065*z,z+.015*cos(a*2+1)+.013*sin(a-.5)-drip(a)*max(0,(z-.17)*.577)))
    for n,r,z,pull,v in [(16,.294,.152,.169,.311),(16,.284,.248,.091,.749),(16,.267,.319,.071,.943)]:
        new=s.loop(n,lambda a:shape(a,r,z,pull))
        s.band(ring,new,'bark',last,v)
        last,ring=v,new
    # Expose a crescent of the cut, eccentric to the snow cushion.
    rim=s.loop(16,lambda a:shape(a,.228,.34,.048))
    sole=s.loop(16,lambda a:shape(a,.165+.029*drip(a),.374,.046))
    for row in [rim,sole]:
        start=len(s.faces)
        s.band(ring,row,'cut',0,1)
        for j in range(start,len(s.faces)):
            s.maps[j]=[uv('cut',.5+s.verts[idx].x*1.71,.5+(s.verts[idx].y-.02)*1.71) for idx in s.faces[j]]
        ring=row
    last=.011
    for n,r,z,v in [(16,.195,.367,.146),(16,.23,.415,.342),(12,.189,.478,.598),(8,.116,.509,.818)]:
        def cap(a):
            k=.021*cos(a*4-.4)+.012*sin(6*a)
            spill=drip(a)
            r2=r+(.107*spill+.036*cos(a-2.83))*max(0,1.47-1.98*v)
            h=z+.015*cos(a*2+1)+.013*sin(a-.5)+.01*sin(a*4)
            h+=.043-.106*spill*(1.23-v)
            return Vector((.02,.021,h))+circle(a)*(r2+k)
        row=s.loop(n,cap)
        s.band(ring,row,'snow',last,v)
        ring,last=row,v
    s.end(ring,(.019,.053,.551),'snow',last,.99)
    s.size(.80,.785,.50)
    return s

def ground(s,n,R,z):
    old=None
    for rr,level,val in [(.94,-.1,.027),(1,z*.22,.31),(.939,z*.748,.677),(.807,z*.89,.995)]:
        def shape(a):
            bump=.52*cos(5*a-.8)+.23*sin(3*a)+.22*cos(8*a+.72)
            return circle(a)*R*(rr+.078*bump)+Z*(level if level<0 else level+.347*z*bump)
        ring=s.loop(n,shape)
        if old:s.band(old,ring,'cuff',v,val)
        old,v=ring,val
    return old
def rock():
    s=Skin('rock')
    ring=ground(s,14,.816,.139)
    last=.014
    for n,r,z,v in [(16,.763,.276,.329),(16,.745,.51,.71),(16,.651,.616,.972)]:
        def stone(a):
            lobe=.068*sin(3*a-2.1)+.046*cos(a*5-.3)-.017*cos(a*7)
            pitch=.049*cos(2*a+.3)+.127*sin(a+.4)
            return circle(a+.065*sin(4*a))*(r+lobe)+Vector((.077*z,.077*z,z+pitch*z*1.19))
        row=s.loop(n,stone)
        s.band(ring,row,'stone',last,v)
        last,ring=v,row
    last=.015
    for n,r,z,v in [(18,.715,.677,.144),(18,.748,.711,.339),(16,.699,.825,.495),(14,.517,.925,.68),(10,.285,.983,.842)]:
        def cap(a):
            wave=.059*sin(5*a)+.029*cos(7*a-.83)+.093*sin(a+.4)+.039*cos(2*a+.3)
            lobe=.05*sin(3*a-2.1)+.032*cos(a*5-.3)-.017*cos(a*7)
            return circle(a)*(r+lobe)+Vector((.055+.117*v,.043,z+wave*min(1,(1-v)*1.64)))
        row=s.loop(n,cap)
        s.band(ring,row,'snow',last,v)
        ring,last=row,v
    s.end(ring,(.203,.067,1.007),'snow',last,.987)
    s.size(1.6,1.45,1)
    return s

def berries():
    s=Skin('berries')
    ring=ground(s,12,.514,.117)
    last=.017
    for n,r,z,v in [(20,.555,.208,.157),(20,.607,.368,.373),(20,.602,.542,.64),(20,.45,.648,.976)]:
        def leaves(a):
            lobe=.036*sin(5*a+2*v)+.044*cos(7*a-v)+.054*cos(3*a-2.33)
            sag=.042*cos(4*a-.5)+.023*sin(7*a+2)-.035*sin(2*a)
            return circle(a+.012*sin(5*a+v))*(r+lobe)+Vector((-.036*v,.024*v,z+sag*v**2+.026*sin(5*a-.4)*(1-v)))
        row=s.loop(n,leaves)
        s.band(ring,row,'holly',last,v)
        last,ring=v,row
    last=.0
    for n,r,z,v in [(20,.55,.706,.143),(20,.576,.763,.354),(16,.501,.853,.539),(14,.377,.935,.693),(8,.198,.988,.854)]:
        def cap(a):
            wave=.056*cos(4*a-.5)+.026*sin(7*a+1.91)-.042*sin(2*a)
            lobe=.046*cos(4*a-.3)+.037*cos(7*a-1)+.053*cos(3*a-2.33)
            return circle(a)*(r+lobe)+Vector((-.044-.038*v,.025+.037*v,z+wave*(1.06-v)))
        row=s.loop(n,cap)
        s.band(ring,row,'snow',last,v)
        ring,last=row,v
    s.end(ring,(-.153,.063,1.016),'snow',last,.996)
    s.size(1.3,1.21,1)
    return s

X=Vector((1,0,0))
Y=Vector((0,1,0))
def birch():
    s=Skin('birch')
    # The gaps cut between these contours become the roots of the limbs.
    ring=base(s,10,.599,.264,.56)
    trunk=[(-.073,.019,.84,.237),(-.15,0,1.44,.218),(-.064,.04,1.983,.198),
            (.108,.045,2.176,.183),(.144,.005,2.64,.172),(.086,-.021,2.855,.15),
            (-.051,-.035,3.258,.136),(-.066,.019,3.493,.119),
            (.033,.078,3.817,.098),(.14,.131,4.14,.084),(.119,.188,4.486,.069),
            (.005,.215,4.68,.045)]
    holes={2:1,4:5,6:7,8:3}
    forks=[]
    last=.004
    for j,(x,y,z,r) in enumerate(trunk):
        row=s.loop(8 if j<=8 else 5,lambda a:Vector((x,y,z))+circle(a)*r*(1+.071*cos(3*a+z)))
        idx=holes.get(j)
        if j in (3,7,10):last=.003
        v={0:.44,1:.688,2:.995,3:.185,4:.502,5:.663,6:.993,7:.18,8:.593,9:.989,10:.52,11:.851}[j]
        if idx is not None:
            a,b,c=idx,(idx+1)%8,(idx+2)%8
            s.band(ring,row,'birch',last,v,skip=(a,b))
            rim=[ring[a],ring[b],ring[c],row[c],row[b],row[a]]
            forks.append(rim)
        else:s.band(ring,row,'birch',last,v)
        ring,last=row,v
    leaves=[]
    end=s.end(ring,(-.112,.19,4.754),'birch',last,.963)
    leaves.append((s.verts[end],(-.89,0,.46),.32,-.51))
    paths=[
     [(-.49,.019,1.838,.201),(-.853,.044,1.887,.164),(-1.135,.128,2.064,.144),
        (-1.38,.122,2.386,.115),(-1.449,.034,2.771,.092),(-1.535,-.122,2.96,.062),(-1.723,-.22,3.08,.04)],
     [(.542,-.066,2.53,.185),(.842,-.118,2.604,.154),(1.104,-.088,2.823,.135),
        (1.28,.018,3.108,.105),(1.299,.108,3.462,.079),(1.413,.196,3.757,.048),(1.57,.222,3.845,.041)],
     [(-.056,.337,3.152,.137),(-.077,.665,3.244,.119),(-.286,.899,3.482,.105),
        (-.538,1.048,3.693,.084),(-.729,1.084,3.967,.062),(-.802,1.109,4.195,.05),(-.953,1.128,4.316,.04)],
     [(-.084,-.243,3.734,.123),(.004,-.506,3.814,.113),(.221,-.711,3.976,.083),
        (.414,-.814,4.111,.065),(.481,-.887,4.297,.052),(.551,-.924,4.385,.048),(.687,-.998,4.453,.04)]
    ]
    for i,(hole,path) in enumerate(zip(forks,paths)):
        D=[-X,X,Y,-Y][i]
        A=Z.cross(D)
        B=Z.copy()
        ring=hole
        last=.014
        # A padded saddle of snow coloured into the upper arcs of the fork.
        for j,(x,y,z,r) in enumerate(path[:-1]):
            start=Vector((x,y,z))
            back=Vector(path[max(j-1,0)][:3])
            direct=(Vector(path[j+1][:3])-back).normalized()
            if not j:direct=(.88*D+.12*Z).normalized()
            A=(A-A.dot(direct)*direct).normalized()
            B=direct.cross(A)
            n=6 if j<4 else 5
            def section(a):
                a+=2*pi/3
                emb=1.0
                if j<2 and cos(a)<0:
                    return start+r*(A*sin(a)*1.52+B*(1.795 if cos(a)<-.7 else (.204 if j==1 else .29)))
                return start+r*(A*(sin(a)*emb)-B*(cos(a)*(emb*1.12)))
            row=s.loop(n,section)
            v=(j+1)*.158
            off=len(s.faces)
            if j==3 and i<2:
                # Attach a second-order twig through the outer side wall.
                s.band(ring,row,'birch',last,v,skip=(0,1))
                twig=[ring[0],ring[1],ring[2],row[2],row[1],row[0]]
                stem=sum((s.verts[k] for k in twig),Vector())/6
                for l,(dist_,high,rad) in enumerate([(.203,-.035,.091),(.402,.037,.068),(.524,.216,.052)]):
                    ctr=stem+dist_*D+high*Z
                    out=(D+Z*[-.04,.697,1.97][l]).normalized()
                    bv=out.cross(A).normalized()
                    new=s.loop(4,lambda a:ctr+rad*(A*sin(a+2*pi/3)-bv*cos(a+2*pi/3)))
                    if i:
                        # Shift the seam behind the fork, following the tangent.
                        s.band(twig[-2:]+twig[:-2],new[-2:]+new[:-2],'birch',.04+l*.25,.29+l*.25)
                    else:s.band(twig,new,'birch',.04+l*.25,.29+l*.25)
                    twig=new
                if i:twig=twig[2:]+twig[:2]
                end=s.end(twig,ctr+.066*D+.096*Z,'birch',.79,.867)
                leaves.append((s.verts[end],(D*.77+Z*.25),.31,.17))
            else:s.band(ring,row,'birch',last,v)
            if i in (1,2):
                def rewrap(idx):
                    row0=ring if idx in ring else row
                    return ((row0.index(idx)+2)%len(row0))/len(row0)
                for k in range(off,len(s.faces)):
                    if not all(idx in ring or idx in row for idx in s.faces[k]):continue
                    uu=[rewrap(idx) for idx in s.faces[k]]
                    if max(uu)-min(uu)>.5:uu=[1 if u<.01 else u for u in uu]
                    s.maps[k]=[uv('birch',u,last if idx in ring else v) for u,idx in zip(uu,s.faces[k])]
            if j<=2:
                # A local chart over the crown of the junction, left to right.
                for k in range(off,len(s.faces)):
                    ids=s.faces[k]
                    cols=[ring.index(idx) if idx in ring else row.index(idx) for idx in ids]
                    cols=[c if c else 6 for c in cols]
                    if min(cols)<3 or max(cols)>5 or 1 in cols:continue
                    s.maps[k]=[uv('snow',.275+.16*(j+(idx in row)), (.103,.118,.791,.16,.122)[c-2]) for idx,c in zip(ids,cols)]
            ring,last=row,v
        pt=Vector(path[-1][:3])
        if i in (1,2):ring=ring[-2:]+ring[:-2]
        s.end(ring,pt,'birch',.948,.994)
        leaves.append((pt,(pt-Vector(path[-2][:3])).normalized(),[.381,.382,.358,.351][i],[-.3,-.47,-.34,-.7][i]))
    for i,(p,dir_,L,t) in enumerate(leaves):
        d=Vector(dir_).normalized()
        a=Vector((t,1,.24)).cross(d).normalized()
        b=d.cross(a).normalized()
        for k,angle in enumerate((-.94,.05,1.066) if i==0 else (-.543,.605)):
            aim=(d*cos(angle)+a*sin(angle)+[-.23,.12,-.05][k]*b).normalized()
            side=b.cross(aim).normalized()
            thick=aim.cross(side).normalized()
            length=L*[.82,1.032,.88][k]
            hub=p+aim*.507*length
            # Four ridges keep both halves of a folded autumn leaf.
            row=s.loop(4,lambda ang:hub+side*sin(ang)*length*.302-thick*cos(ang)*.047)
            s.end(row,p,'leaf',.47,.014,reverse=True)
            s.end(row,p+aim*length+thick*.037,'leaf',.47,.997)
    s.size(4.13,2.68,5)
    return s
