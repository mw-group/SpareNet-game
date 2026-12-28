from design import *
from math import radians,sin,cos,pi,sqrt
import numpy as np
import bpy, bmesh
from studio import glb

class Skin:
    def __init__(self,name,i=0):
        self.name=name
        self.i=i
        self.P=[]; self.F=[]; self.T=[]
    def p(self,*v):
        self.P.append(v)
        return len(self.P)-1
    def face(self,ids,key,coords):
        if key not in panels:key+=str(self.i)
        self.F.append(ids)
        self.T.append([uv(key,*c) for c in coords])
    def strip(self,a,b,ua,ub,key,omit=()):
        n=len(a)
        for k in range(n):
            if k in omit:continue
            j=(k+1)%n
            self.face([a[k],a[j],b[j],b[k]],key,[ua[k],ua[j],ub[j],ub[k]])
    def disk(self,ring,pt,key,u):
        for k in range(len(ring)):
            self.face([ring[k-1],ring[k],pt],key,[u[k-1],u[k],(.5,.5)])
    def finish(self,mat):
        # The hull datum is the original local pivot. Fit the six support planes.
        j,access,_=glb('refs/'+self.name+'.glb')
        ref=access(0)[:,[0,2,1]]*[1,-1,1]
        p=np.asarray(self.P)
        if self.name.startswith('prop'):
            # Keep the mechanical centre on the shaft at (0,0,0).
            off=p.copy()
            p=p*np.ptp(ref,axis=0)/np.ptp(p,axis=0)
            err=ref.min(0)-p.min(0)
            p+=np.clip((np.linalg.norm(off[:,[0,2]],axis=1)-.14)/.43,0,1)[:,None]*err
        else:
            p=(p-p.min(0))*np.ptp(ref,axis=0)/np.ptp(p,axis=0)+ref.min(0)
            if self.name=='bit-walnut-tail':
                p[:,0]-=.5*(ref.min(0)[0]+ref.max(0)[0])*np.clip(1.45-abs(p[:,0])*.72,0,1)
        m=bpy.data.meshes.new('hull')
        m.from_pydata(p.tolist(),[],self.F)
        layer=m.uv_layers.new(name='Livery')
        for poly,texture in zip(m.polygons,self.T):
            for idx,t in zip(poly.loop_indices,texture):layer.data[idx].uv=t
        bm=bmesh.new();bm.from_mesh(m)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
        assert all(e.is_manifold for e in bm.edges),[str(e) for e in bm.edges if not e.is_manifold]
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
        for f in bm.faces:f.smooth=True
        if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        bm.to_mesh(m);bm.free();m.update();m.materials.append(mat)
        m.set_sharp_from_angle(angle=radians(62))
        print(self.name,len(m.vertices),len(m.polygons))
        return m

def radial(ang,r=1):
    return [(.5+.5*r*sin(t),.5-.5*r*cos(t)) for t in ang]

def nose(i):
    b=Skin('bit-'+families[i]+'-nose',i)
    angles=[j*pi/7 for j in range(14)]
    tip=b.p(0,0,-.06)
    # Spinner, recessed retaining lip, flaring cheeks, cowl, rolled aft rim
    for k,(u,y,r,h,d) in enumerate([
        (.052,.060,.187,.181,-.06),(.108,.173,.302,.289,-.06),
        (.146,.277,.337,.323,-.06),(.173,.300,.428,.393,-.06),
        (.241,.370,.665,.615,-.059),(.317,.519,.844,.786,-.051),
        (.545,1.161,.974,.946,-.027),
        (.975,2.444,1,1,0),(1,2.5,.94,.94,0)]):
        pts=[]
        # Keep the prop axis 6 cm below the fuselage datum in every size.
        d*=.61/[.609375,.4521484375,1.1796875][i]
        for t in angles:
            power=.94 if k>=6 else 1
            def oval(x):return np.sign(x)*abs(x)**power
            pts.append(b.p(.56*r*oval(sin(t)),y,.61*h*oval(cos(t))+d))
        coords=[(u,min(j,14-j)/7) for j in range(14)]
        if not k:
            for j in range(14):
                b.face([pts[j-1],pts[j],tip],'nose',[coords[j-1],coords[j],(0,(coords[j-1][1]+coords[j][1])*.5)])
        else:b.strip(old,pts,last,coords,'nose')
        old,last=pts,coords
    b.face(pts,'bulk',radial(angles))
    return b

def wing(i):
    b=Skin('bit-'+families[i]+'-wing',i)
    # Elliptical tip, upswept span with subtly reflexed trailing edge
    foil=[(0,0),(.049,.661),(.253,1),(.56,.792),(.918,.176),(1,-.026),
          (.927,-.22),(.53,-.54),(.21,-.696),(.045,-.443)]
    for k,(u,le,te,z,thick) in enumerate([
             (0,.019,.983,0,.88),(.012,0,1,0,1),(.29,.027,.975,.044,.967),
             (.62,.056,.947,.082,.90),(.814,.078,.931,.105,.86),
             (.918,.122,.898,.116,.771),(.974,.206,.823,.118,.61),(.991,.326,.714,.111,.52)]):
        row=[];coords=[]
        for a,h in foil:
            q=le+(te-le)*a
            row.append(b.p(u*4.8,1.45*q,z+.148*thick*h))
            coords.append((u,q))
        if k==0:
            # Plywood end rib
            mid=b.p(0,.711,.01)
            for j in range(10):
                b.face([row[j-1],row[j],mid],'rib',[(a,.58-.55*h) for a,h in (foil[j-1],foil[j])]+[(.49,.52)])
        else:
            b.strip(old,row,last,coords,'wing',range(5,10))
            b.strip(old,row,last,coords,'under',range(5))
        old,last=row,coords
    tip=b.p(4.8,1.45*.51,.096)
    for j in range(10):
        l=(j+1)%10
        b.face([row[j],row[l],tip],'wing' if j<5 else 'under',[coords[j],coords[l],(1,.51)])
    return b

def tail(i):
    twin=i==2
    b=Skin('bit-'+families[i]+'-tail',i)
    body=[];uvs=[]
    for k,(t,z,r,h) in enumerate([(0,0,.321,.379),(.053,0,.34,.4),(1.11,.083,.225,.294),
                    (1.35,.124,.195,.244),(1.78,.17,.142,.19),(2.04,.192,.11,.164),(2.16,.20,.078,.122)]):
        # Curves open around the roots of the stabilizers
        angles=[[0,25,55,81,108,143,180],[0,25,55,81,108,143,180],
          [0,18,53,69,88,134,180],[0,18,53,72,91,134,180],[0,20,63,82,102,141,180],
          [0,22,70,88,106,143,180],[0,28,61,90,120,150,180]][k]
        A=[radians(a) for a in angles+[-a for a in angles[-2:0:-1]]]
        row=[b.p(r*sin(a),t,z+h*cos(a)) for a in A]
        tex=[(t/2.16,abs(a)/pi) for a in A]
        if k==0:b.disk(row,b.p(0,.009,0),'bulk',radial(A))
        else:
            omit=([2,3,8,9]+([] if twin else [0,11])) if k in (3,4,5) else []
            b.strip(body[-1],row,uvs[-1],tex,'taper',omit)
        body.append(row);uvs.append(tex)
    b.disk(row,b.p(0,2.186,.2),'hub',radial(A))
    # Both the rudder and stabilizers grow from the opened fuselage loops.
    foil=[(0,0),(.112,.71),(.443,1),(.882,.396),(1,0),(.878,-.348),(.435,-.71),(.111,-.577)]
    def cut(c):
        return [body[j][(c+s)%12] for j,s in [(2,0),(2,-1),(3,-1),(4,-1),(5,-1),(5,0),(5,1),(4,1),(3,1),(2,1)]]
    def append(row,pts,ua,ub,upper,lower):
        if len(row)==10:
            for side,key in [(1,upper),(-1,lower)]:
                base=[(a,ua[0][1]) if key=='rudder' else (0,a) for a in [0,.09,.26,.69,.946,1]]
                for k,(l,r) in enumerate([(0,1),(1,2),(2,2),(2,3),(3,4)]):
                    ids=[row[k*side],row[(k+1)*side],pts[r*side]]
                    co=[base[k],base[k+1],ub[r*side]]
                    if l!=r:ids+=[pts[l*side]];co+=[ub[l*side]]
                    b.face(ids,key,co)
        else:
            b.strip(row,pts,ua,ub,upper,range(4,8));b.strip(row,pts,ua,ub,lower,range(4))
        return pts,ub
    def close(row,tip,ua,tx,upper,lower):
        for k in range(8):
            j=(k+1)%8
            b.face([row[k],row[j],tip],upper if k<4 else lower,[ua[k],ua[j],tx])
    def fin(row,x0,s):
        z0=.217 if twin else .35
        high=1.04 if twin else 1.36
        if twin:
            stations=[(.168,1.295,2.112,.064),
                      (.715,1.658,2.277,.055),(.897,1.751,2.302,.038),(.977,1.895,2.243,.025)]
        else:
            stations=[(.056,1.202,2.083,.068),(.213,1.393,2.124,.065),
                      (.698,1.635,2.246,.056),(.888,1.741,2.303,.043),(.963,1.865,2.252,.036)]
        # texture runs chordwise with the changing profile
        ua=[(a,1) for a,h in foil]
        for ht,le,te,th in stations:
            pts=[b.p(x0+s*h*th,le+(te-le)*a,z0+ht*(high-z0)) for a,h in foil]
            ub=[(a,1-ht) for a,h in foil]
            row,ua=append(row,pts,ua,ub,'rudder','rudder')
        close(row,b.p(x0,2.089,high),ua,(.522,0),'rudder','rudder')
    if not twin:fin(cut(0),0,-1)
    for s in [-1,1]:
        row=cut(3*s)
        if s<0:row=row[:1]+row[:0:-1]
        ua=[(0,a) for a,h in foil]
        if twin:
            stations=[(.115,.347,1.203,2.05,.062,.20),(.675,.94,1.352,2.032,.053,.217),
                      (.941,1.217,1.281,2.066,.048,.222)]
        else:
            stations=[(.108,.313,1.205,2.065,.064,.191),(.667,.926,1.413,2.052,.055,.219),
                      (.926,1.224,1.516,2.018,.043,.234),(.981,1.291,1.623,1.946,.041,.238)]
        for u,x,le,te,d,z in stations:
            pts=[b.p(x*s,le+(te-le)*a,z+h*d) for a,h in foil]
            ub=[(u,a) for a,h in foil]
            row,ua=append(row,pts,ua,ub,'plane','low')
        if twin:
            # mitred elbow redirects the foil around the twin endplates
            x=1.286
            pts=[b.p(s*(x-h*.047),1.12+.972*a,.224+h*.037) for a,h in foil]
            row,ua=append(row,pts,ua,[(1,a) for a,h in foil],'plane','low')
            fin(row,x*s,-s)
        else:close(row,b.p(1.326*s,1.78,.23),ua,(1,.5),'plane','low')
    return b

def prop(i):
    # '4' is the small three-bladed assembly in the reference files too.
    count=2 if i==0 else 3
    b=Skin('prop'+str(i+2),i)
    n=16 if count==2 else 12
    length=1.147 if i==1 else .947
    radius=.107 if i!=1 else .121
    def ang(j):return (j-1.5)*2*pi/n
    A=[ang(j) for j in range(n)]
    rims=[]
    for s in [-1,1]:
        for r,y in [(.811,.0498),(1,.027)]:
            pts=[b.p(radius*r*sin(t),s*y,radius*r*cos(t)) for t in A]
            tx=radial(A,r)
            if r<1:b.disk(pts,b.p(0,s*y,0),'hub',tx)
            else:b.strip(row,pts,ua,tx,'hub')
            row,ua=pts,tx
        rims.append(row)
    for j in range(n):
        if j%(n//count)<3:continue
        nxt=(j+1)%n
        b.face([rims[0][j],rims[0][nxt],rims[1][nxt],rims[1][j]],'cuff',[(0,0),(0,1),(1,1),(1,0)])
    for k in range(count):
        j=k*n//count
        row=rims[0][j:j+4]+rims[1][j:j+4][::-1]
        ua=[(0,t) for t in (0,.28,.73,.998,1,.72,.27,.002)]
        a=k*2*pi/count
        def local(h,x,y):
            return b.p(x*cos(a)+h*sin(a),y,h*cos(a)-x*sin(a))
        stations=[(.153,.059,.0,.026,.005),(.222,.064,.007,.023,.013),
            (.423,.094,.011,.021,.016),(.595,.113,.007,.019,.014),
            (.77,.101,-.001,.017,.013),(.898,.078,-.012,.017,.012),
            (.955,.063,-.014,.018,.008),(.98,.042,-.014,.019,.006)]
        if count==2:stations=stations[:3]+stations[3:4]+stations[5:]
        for d,w,off,h,twist in stations:
            pts=[];ub=[]
            for u,v in [(-1,0),(-.71,.685),(-.123,1),(.773,.489),(1,0),(.695,-.62),(-.21,-.891),(-.757,-.582)]:
                x=(off+w*u)*(1.21 if i==1 else 1)
                pts.append(local(length*d,x,-h*v+twist*u))
                ub.append(((d-.10)/.9,(u+1)*.5))
            b.strip(row,pts,ua,ub,'blade')
            row,ua=pts,ub
        end=local(length,-.014,0)
        for j in range(8):
            b.face([row[j-1],row[j],end],'blade',[ua[j-1],ua[j],(1,.5)])
    return b

def wheel():
    b=Skin('bit-wheel')
    n=16
    A=[2*pi*j/n for j in range(n)]
    for k,(x,r,v) in enumerate([(-.08,.144,.466),(-.070,.25,.776),(-.034,.3,1),
                   (.039,.30,1),(.074,.25,.776),(.081,.144,.466)]):
        pts=[b.p(x,r*sin(a),r*cos(a)) for a in A]
        tx=radial(A,v)
        if k==0:b.disk(pts,b.p(-.08,0,0),'wheel',tx)
        elif k==3:
            for j in range(n):
                t=(j%4)*.25;l=(j+1)%n
                b.face([row[j],row[l],pts[l],pts[j]],'rubber',[(t,0),(t+.25,0),(t+.25,1),(t,1)])
        else:b.strip(row,pts,ua,tx,'wheel')
        row,ua=pts,tx
    A=A[::2]
    pts=[b.p(.089,.060*sin(t),.060*cos(t)) for t in A]
    tx=radial(A,.196)
    for k in range(8):
        j=2*k;l=(k+1)%8
        b.face([row[j],row[j+1],pts[k]],'wheel',[ua[j],ua[j+1],tx[k]])
        b.face([row[j+1],row[(j+2)%n],pts[l],pts[k]],'wheel',[ua[j+1],ua[(j+2)%n],tx[l],tx[k]])
    row=pts
    # Forged elbow turns the 8-sided axle root into the oleo strut
    def loop(d):return [(d,min(j,8-j)/4) for j in range(8)]
    ua=loop(0)
    for u,x,y,z,dx,dy,dz in [(.067,.128,0,.032,-.026,.066,.065),
          (.153,.133,.0,.122,-.032,.055,0),(.433,.131,.014,.348,-.027,.041,0),
          (.918,.10,.048,.761,-.048,.071,0),(1,.1,.052,.81,-.041,.058,0)]:
        pts=[b.p(x+dx*cos(t),y+dy*sin(t),z+dz*cos(t)) for t in A]
        ub=loop(u)
        b.strip(row,pts,ua,ub,'leg')
        row,ua=pts,ub
    b.disk(row,b.p(.1,.052,.81),'hub',radial(A,.69))
    return b

def generate():
    return [f(i) for i in range(3) for f in (nose,tail,wing)]+[wheel()]+[prop(i) for i in range(3)]
