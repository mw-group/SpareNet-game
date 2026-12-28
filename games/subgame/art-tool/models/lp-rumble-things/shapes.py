"""Construction is in millimetres in Z up. UV placement is in atlas pixels from the top left."""
from math import *
import bpy
from mathutils import Vector, geometry
import numpy as np

class Part:
    def __init__(self, name, material):
        self.name,self.material=name,material
        self.points=[]; self.faces=[]; self.coords=[]
    def v(self,x,y,z):
        i=len(self.points)
        self.points.append((x,y,z))
        return i
    def face(self,ids,uvs):
        assert len(ids)==len(uvs) and len(set(ids))==len(ids)
        self.faces.append(tuple(ids)); self.coords.extend(uvs)
    def object(self, mats):
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata([[i/1000 for i in v] for v in self.points],[],self.faces)
        mesh.update()
        assert not mesh.validate(verbose=True)
        uv=mesh.uv_layers.new(name="UVMap")
        uv.uv.foreach_set("vector",np.array([(u/1024,1-v/1024) for u,v in self.coords],dtype='f').ravel())
        mesh.materials.append(mats[self.material])
        obj=bpy.data.objects.new(self.name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        for p in mesh.polygons: p.use_smooth=True
        mesh.set_sharp_from_angle(angle=radians(44))
        mesh.calc_loop_triangles()
        print(obj.name,len(mesh.loop_triangles),'tris')
        return obj

R=108.5
# Latitudes run across the alley. More pixels go to the paw and the three drills.
AZ0=radians(-120)
PEAK=radians(39)
def advance(t):
    return t-AZ0+.355*(np.sin(t-PEAK)-sin(AZ0-PEAK))
def polaruv(t,p):
    return 8+496*advance(t)/tau,150-284*(p+.22*np.sin(p))/ (pi+.44)
grips=[(-18.25,-10.75,11.7),(18.25,-10.75,11.7),(0,22.5,12.1)]
cup_sides=14

def ball():
    ball=Part('ball','all_shine')
    cup=Part('hard','all_shine.001')
    grid={}; uv={}
    for i in range(-9,10):
        phi=i*pi/20
        for j in range(37):
            if -3<i<3 and 18<j<24: continue
            ang=AZ0+j*tau/36
            x=R*sin(phi);y=-R*cos(phi)*cos(ang);z=R*cos(phi)*sin(ang)
            grid[i,j]=ball.v(x,y,z) if j!=36 else grid[i,0]
            uv[i,j]=polaruv(ang,phi)
    for i in [-10,10]:
        idx=ball.v(copysign(R,i),0,0)
        for j in range(36):
            grid[i,j]=idx
            uv[i,j]=polaruv(AZ0+(j+.5)*tau/36,i*pi/20)
    for i in range(-10,10):
        for j in range(36):
            if -3<=i<3 and 18<=j<24: continue
            order=[(i,j),(i+1,j)]
            if i<9:order.append((i+1,j+1))
            if i>-10:order.append((i,j+1))
            ball.face([grid[k] for k in order],[uv[k] for k in order])

    # Turn the crown into a constrained patch. The three cup rims and the shell
    # have common boundaries. No sphere faces continue behind the finger sockets.
    border=([(i,18) for i in range(-3,3)]+[(3,j) for j in range(18,24)]+
            [(i,24) for i in range(3,-3,-1)]+[(-3,j) for j in range(24,18,-1)])
    ids=[grid[k] for k in border]
    coords=[uv[k] for k in border]
    loops=[list(range(len(border)))]
    def drill_uv(x,y):
        return polaruv(acos(-y/sqrt(R*R-x*x)),asin(x/R))
    # Gently support the contour where it rolls into the sockets.
    for a in range(12):
        t=a*tau/12
        x,y=41*cos(t),41*sin(t)
        ids.append(ball.v(x,y,sqrt(R*R-x*x-y*y)));coords.append(drill_uv(x,y))
    for cx,cy,r in grips:
        rings=[]; tex=[]
        for level in range(2):
            ring=[]; row=[]
            for j in range(cup_sides):
                a=tau*j/cup_sides
                x,y=cx+r*cos(a),cy+r*sin(a)
                z=sqrt(R*R-x*x-y*y)+1.48
                if not level:
                    ids.append(ball.v(x,y,z));coords.append(drill_uv(x,y))
                else:
                    x,y=cx+.77*r*cos(a),cy+.77*r*sin(a)
                    z=102.1+.31*(z-103.9)
                ring.append(cup.v(x,y,z));row.append(drill_uv(x,y))
            if not level:loops.append(list(range(len(ids)-cup_sides,len(ids))))
            rings.append(ring);tex.append(row)
        ctr=cup.v(cx,cy,101.98)
        for j in range(cup_sides):
            n=(j+1)%cup_sides
            cup.face([rings[0][j],rings[0][n],rings[1][n],rings[1][j]],
                     [tex[0][j],tex[0][n],tex[1][n],tex[1][j]])
            cup.face([rings[1][j],rings[1][n],ctr],[tex[1][j],tex[1][n],drill_uv(cx,cy)])
    vertices=[Vector(ball.points[k][:2]) for k in ids]
    ret=geometry.delaunay_2d_cdt(vertices,[],loops,1,1e-5)
    for f in ret[2]:
        ix=[ret[3][k][0] for k in f]
        x,y=sum((vertices[k] for k in ix),Vector((0,0)))/3
        if any(hypot(x-cx,y-cy)<r*.978 for cx,cy,r in grips):continue
        ball.face([ids[k] for k in ix],[coords[k] for k in ix])
    return [ball,cup]

# Turned maple blank. Wide heel roll, high shoulder, small waist and a full crown.
pin_profile=[(28,-147),(32,-140),(39,-122),(48,-99),(56,-74),(59.6,-55),
             (60.5,-37),(58.4,-14),(52.5,10),(43,33),(32.5,56),(25.2,79),
             (23.5,98),(26.4,119),(33.9,145),(36.8,165),(35.0,178),
             (29.3,190),(19.6,198),(10,202),(0,203.8)]
# Extend the upper neck and crown to the specified overall height.
pin_profile=[(r,z+max(0,min(1,(z-49)/106))*30.2) for r,z in pin_profile]
# arclength unwrapping
pin_length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pin_profile,axis=0),axis=1))]
pin_v=1016-408*pin_length/pin_length[-1]
def pin_u(a):return 168+160*(a+.51*np.sin(a))/pi

def pin():
    obj=Part('hard','all_shine')
    rows=[]
    for k,(r,z) in enumerate(pin_profile[:-1]):
        n=20 if 2<=k<=11 else 16
        rows.append([obj.v(r*sin(tau*i/n-pi),-r*cos(tau*i/n-pi),z) for i in range(n)])
    top=obj.v(0,0,234)
    heel=obj.v(0,0,-147)
    for k,row in enumerate(rows):
        n=len(row)
        def tex(i,k,n):return pin_u(tau*i/n-pi),pin_v[k]
        if k==0:
            def foot(i):return 991+24*sin(tau*i/n),990-24*cos(tau*i/n)
            for i in range(n):
                obj.face([row[(i+1)%n],row[i],heel],[foot(i+1),foot(i),(991,990)])
        if k==len(rows)-1:
            for i in range(n):
                obj.face([row[i],row[(i+1)%n],top],[tex(i,k,n),tex(i+1,k,n),tex(i+.5,k+1,n)])
            break
        other=rows[k+1];m=len(other)
        i=j=0
        while i<n or j<m:
            t=(i+1)/n-(j+1)/m
            adv_i=t<.024;adv_j=t>-.024
            face=[row[i%n]];uv=[tex(i,k,n)]
            if adv_i:
                i+=1; face.append(row[i%n]);uv.append(tex(i,k,n))
            if adv_j:
                face.append(other[(j+1)%m]);uv.append(tex(j+1,k+1,m))
            face.append(other[j%m]);uv.append(tex(j,k+1,m))
            if adv_j:j+=1
            obj.face(face,uv)
    return [obj]

rail_x=670
def bar():
    obj=Part('hard','solid')
    cross=[]
    for r,y in [(27,-45),(43,-29),(43,24),(27,40)]:
        row=[]
        for quarter,(cx,cz) in enumerate(((707,177),(-707,177),(-707,63),(707,63))):
            for j in range(4):
                a=tau*(quarter+j/3)/4
                row.append(obj.v(cx+r*cos(a),y,cz+r*sin(a)))
            if quarter==0:
                row.extend([obj.v(620,y,177+r),obj.v(-620,y,177+r)])
        cross.append(row)
    # front inlay and bevel on a single chart, with the painted area enlarged
    for front in [True,False]:
        row,lip=cross[:2] if front else cross[3:1:-1]
        def chart(ix,edge):
            x,y,z=obj.points[ix]
            return 680+(.448 if edge else 322/734)*x, (674 if front else 806)-(z-120)*((.66 if edge else 51/84) if front else (.52 if edge else 41/84))
        def face(v,uv):obj.face(v if front else v[::-1],uv if front else uv[::-1])
        face(row,[chart(i,0) for i in row])
        for i in range(18):
            j=(i+1)%18
            v=[row[i],lip[i],lip[j],row[j]]
            face(v,[chart(ix,s) for ix,s in zip(v,[0,1,1,0])])
    # side ribbon splits only at the two corners of each long edge
    def top(x,y):return 874+(x/707)*142,883-(y+2.5)*22/53
    for i in range(18):
        if i in [3,5]:continue
        j=(i+1)%18
        v=[cross[1][i],cross[2][i],cross[2][j],cross[1][j]]
        def wall_uv(ix):
            x,y,z=obj.points[ix]
            if i==4:return top(x,y)
            if i==13:return 874+x/707*142,921+(y+2.5)*22/53
            u=abs(x)-707
            arc=min(z-20,220-z)
            d=(z-63)+67.54 if 63<=z<=177 else 43*atan2(u,43-arc)
            if z>177:d=249.09-d
            return (784 if i in range(6,13) else 907)+(d/249.09-.5)*104,960+(y+2.5)*24/53
        obj.face(v,[wall_uv(ix) for ix in v])

    for si,s in enumerate([-1,1]):
        cx=rail_x*s
        rings=[]
        for r,z in [(24,220),(24,1098),(17,1114)]:
            rings.append([obj.v(cx+r*cos(j*tau/10),-2.5+r*sin(j*tau/10),z) for j in range(10)])
        # the two side pillars emerge from the actual holes cut in the top
        a=5 if s<0 else 3
        corners=[cross[1][a],cross[2][a],cross[2][a+1],cross[1][a+1]]
        def topface(v):
            obj.face(v,[top(*obj.points[k][:2]) for k in v])
        ring=rings[0]
        pieces=[(9,11),(1,4),(4,6),(6,9)]
        for j,(lo,hi) in enumerate(pieces):
            mid=(lo+hi)//2
            v1,v2=corners[j],corners[(j+1)%4]
            topface([v1,v2,ring[mid%10]])
            for k in range(lo,hi):
                topface([v1 if k<mid else v2,ring[(k+1)%10],ring[k%10]])
        pole=obj.v(cx,-2.5,1120)
        def tex(i,k):return [344,701,710,718][k],872+80*si+i*6.4
        for i in range(10):
            j=(i+1)%10
            for k in [0,1]:
                obj.face([rings[k][i],rings[k][j],rings[k+1][j],rings[k+1][i]],
                         [tex(i,k),tex(i+1,k),tex(i+1,k+1),tex(i,k+1)])
            obj.face([rings[2][i],rings[2][j],pole],[tex(i,2),tex(i+1,2),tex(i+.5,3)])
    return [obj]
