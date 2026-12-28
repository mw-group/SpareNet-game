"""Tongue of the First Scale. Stations in mm (across profile, height, relief).
UV coordinates in atlas pixels measured from the upper left corner.
Every junction shares its boundary, including the inside of the eye.
"""
from math import cos, sin, pi
import numpy as np
from collections import defaultdict
from itertools import pairwise

def bend(h):
    t=(h-90)/1450
    return -2+136*t-140*t*(1-t)
def width(h):
    return 75-15*(h-90)/1450
def bow(h):
    return -h*(h+240)/12900
def grind(h):
    return np.interp(h,[1443,1467,1513,1540],[0,.176,.674,1])
def blade_panel(front,high):
    return (6 if front else 108)+(190 if high else 0)
def blade_y(h,high):
    return 505-(h-(815 if high else 90))*498/725
notch=161.
cut=[(notch+15*sin(a),15*cos(a)) for a in np.linspace(-pi/2,pi/2,11)]
def depth(h):
    return np.interp(h,*zip(*cut),left=0,right=0)
def section(h):
    return 6.5
heights=[90,124,161,201,312,442,570,694,815,940,1068,1194,1320,1443,1467,1513]
# The ferrule is compressed between finger and thumb and flares asymmetrically.
ferrule=[(0,0,0),(61,39,24),(65,44,29),(83,45,30),(88,41.3,25.5)]
# Left half of the socket, from throat to keel (outer and inner rails)
eye=[(-17,-300,0,-307,5,13.7,10.7),(-21.8,-309,-7.1,-309.2,4.2,8.8,4.6),
     (-24.0,-319,-11.9,-316,3.3,7.5,3.3),(-20.6,-330.4,-10.35,-323,3.3,7.1,3.2),
     (-11.2,-337.7,-5.4,-327,3.1,7.05,3.0),(0,-340,0,-328,3.2,7.1,3.1)]
eye=eye+[(-s,z,-i,j,a,b,c) for s,z,i,j,a,b,c in reversed(eye[:-1])]
# Frayed cord. Path goes up through the bore and back out. Last two
# columns give the half width of the laid thread and its accumulated twist.
thread=[(-24,-424,-4,6,-.55),(-22,-404,-7,6.5,-.32),(-18,-389,-10,6.3,.12),
        (-15,-372,-7.5,6.2,.09),(-4,-358,-7.6,6.6,.11),(2,-347,-10,7,0),
        (1,-337,-15.5,6.1,0),(-1,-327,-15.5,6.1,0),(-1.5,-318.7,-9.5,6,0),
        (-1.7,-318.7,0,6,0),(-1.8,-318.7,9.5,6,0),(-2,-327,15.5,6.2,0),
        (-3,-337,15,6.4,.03),(-4,-348,10,7.7,-.07),(3,-359,7.6,7.1,-.04),
        (9,-378,8,6.7,-.22),(9,-413,5.4,6.1,-.32),(16,-445,5,7.4,.14),(15,-471,3,6.2,.38)]

class Skin:
    def __init__(self):
        self.pts=[];self.tris=[];self.uv=[];self.group=[]
    def point(self,*p):
        self.pts.append(p)
        return len(self.pts)-1
    def poly(self,ids,uv,group):
        assert len(set(ids))==len(ids)
        for i in range(2,len(ids)):
            self.tris.append((ids[0],ids[i-1],ids[i]))
            self.uv.append([uv[0],uv[i-1],uv[i]])
            self.group.append(group)
    def strip(self,A,B,group):
        # Merge ordered rails without adding subdivisions to a straight edge.
        i=j=0
        while i+1<len(A) or j+1<len(B):
            ta=A[i+1][0] if i+1<len(A) else 1e9
            tb=B[j+1][0] if j+1<len(B) else 1e9
            face=[A[i]]
            if ta<=tb+.00001:
                i+=1;face.append(A[i])
            if tb<=ta+.00001:
                j+=1;face.append(B[j])
            face.append(B[j-1] if tb<=ta+.00001 else B[j])
            self.poly([x[1] for x in face],[x[2:] for x in face],group)
    def orient(self):
        edges=defaultdict(list)
        for i,t in enumerate(self.tris):
            for a,b in zip(t,t[1:]+t[:1]):edges[min(a,b),max(a,b)].append((i,a<b))
        graph=defaultdict(list)
        for k,ls in edges.items():
            assert len(ls)==2,(k,ls)
            (a,u),(b,v)=ls
            graph[a].append((b,u==v));graph[b].append((a,u==v))
        flip={}
        p=np.array(self.pts)
        self.shells=[]
        for i in range(len(self.tris)):
            if i in flip:continue
            flip[i]=False;order=[i]
            for j in order:
                for k,s in graph[j]:
                    if k not in flip:
                        flip[k]=flip[j]^s;order.append(k)
                    else: assert flip[k]==flip[j]^s
            a,b,c=p[[self.tris[j] for j in order]].transpose(1,0,2)
            vol=(np.cross(a,b)*c*np.array([(-1 if flip[j] else 1) for j in order])[:,None]).sum()/6
            self.shells.append((len(order),abs(vol)))
            if vol<0:
                for j in order:flip[j]=not flip[j]
        for i,f in flip.items():
            if f:
                self.tris[i]=self.tris[i][::-1];self.uv[i]=self.uv[i][::-1]
        self.pts=np.array(self.pts);self.uv=np.array(self.uv);self.tris=np.array(self.tris)
        assert len(self.tris)<=760,len(self.tris)
        return self
def blade(m):
    rows={}
    for h in heights:
        r=width(h)
        g=grind(h)
        # A shallow fuller shoulder and a much steeper primary bevel.
        rows[h]=[]
        for j,(u,w) in enumerate([(0,0),(.195,5.25),(.665,6.95),(1,6.5),(1,-6.5),(.665,-6.95),(.195,-5.25)]):
            s=bend(h)+r*((u-.5)+g*(1-u))
            if j in (3,4):s-=depth(h)
            if h>1467 and j in (1,6):w*=.76
            rows[h].append(m.point(s,h,w))
    tip=m.point(164,1540,0)
    for j in (3,4):
        for h,a in cut:
            if h not in rows:rows[h]={}
            if h!=notch:rows[h][j]=m.point(bend(h)+width(h)*.5-a,h,6.5 if j==3 else -6.5)
    def rail(j,front,high):
        path=[]
        for h in sorted(rows):
            if high and h<815 or not high and h>815:continue
            if h not in heights and j not in (3,4):continue
            idx=rows[h][j]
            u=78*((m.pts[idx][0]-bend(h))/width(h)+.5)
            if j==4 and front: u=92
            path.append((h,idx,blade_panel(front,high)+u,blade_y(h,high)))
        return path
    for j in range(7):
        for high in [False,True]:
            A=rail(j,j<4,high);B=rail((j+1)%7,j<4,high)
            # Advance the inner rail above the notch before fanning to the upper lip.
            if j in (2,4) and not high:
                short=A if j==2 else B
                for k,(h,*rest) in enumerate(short):
                    short[k]=({161:153,201:168}.get(h,h),*rest)
            m.strip(A,B,'spine'  if j==3 else 'blade')
            if high:
                m.poly([A[-1][1],B[-1][1],tip],[A[-1][2:],B[-1][2:],(blade_panel(j<4,high)+78,7)],'point')
    return rows[90]
def loop(m):
    base=bow(-300)
    rings=[]
    for i,(s,z,u,h,a,b,c) in enumerate(eye):
        # shared arch across the top of the opening
        ring=[]
        for j,(x,y,w) in enumerate([(s,z,-a),(s,z,a),((s+u)*.5,(z+h)*.5,b),(u,h,c),(u,h,-c),((s+u)*.5,(z+h)*.5,-b)]):
            if i==10 and j in (3,4):ring.append(rings[0][j]);continue
            ring.append(m.point(x+base,y,w))
        rings.append(ring)
    for i,(a,b) in enumerate(pairwise(rings)):
        def path(j,row):return [(k,row[k%6],396+j*11,324+k*5.25) for k in range(7)]
        m.strip(path(i,a),path(i+1,b),'brass')
    a,b=rings[0],rings[-1]
    return a[:4]+[b[2],b[1],b[0],b[5],a[4],a[5]]
def handle(m,foot):
    rings=[foot]
    for h,r in [(-292,17.6),(-264,16.3),(-118,16.15),(-20,16.55),(44,16.8),(60,17.8)]:
        row=[]
        for i in range(10):
            t=2*pi*(i-.5)/10
            row.append(m.point(bow(h)-r*1.05*cos(t),h,r*.94*sin(t)))
        rings.append(row)
    for a,b in pairwise(rings):
        def path(row):return [(k,row[k%10],396+k*11,6+(60-m.pts[row[k%10]][1])*254/367) for k in range(11)]
        m.strip(path(a),path(b),'binding')
    return rings[-1]
def collar(m,handle,root):
    rows=[handle]
    for j,(h,r,w) in enumerate(ferrule[1:]):
        row=[]
        for i in range(12):
            t=i*2*pi/12
            press=.021*cos(t*3-.1*j)+.023*sin(t*5+.68*j)
            z=h+(1.42*sin(t*3+.42*j)+1.66*cos(t+.95))*(.48 if j in [0,3] else 1)
            row.append(m.point(-2-r*cos(t)*(1+press),z,w*sin(t)*(1+press)+.66*cos(t*2+j*.4)))
        rows.append(row)
    rows.append(root)
    for i,(a,b) in enumerate(pairwise(rows)):
        def path(row,j):
            # Normalized angles for the three unequal loops in the swage.
            params=([0,.078,.18,.28,.39,.47,.563,.667,.775,.88,1] if j==0 else
                    [0,.121,.298,.447,.55,.702,.879,1] if j==5 else np.linspace(0,1,13))
            return [(t,row[k%len(row)],396+110*t,[314,307,303,283,278,270][j]) for k,t in enumerate(params)]
        m.strip(path(a,i),path(b,i+1),'pewter')
def tie(m):
    rows=[]
    for i,(s,h,w,r,angle) in enumerate(thread):
        # Round the fold over the bar, then twist each torn end separately.
        a,b=thread[max(0,i-1)],thread[min(i+1,len(thread)-1)]
        t=np.arctan2(b[2]-a[2],b[1]-a[1])
        row=[]
        for k in range(4):
            u,v=[(-r,-6),(r,-6),(r,6),(-r,6)][k]
            dx=u*cos(angle)-v*sin(angle);dw=u*sin(angle)+v*cos(angle)
            dh=([-9,3,-3,6] if i==0 else [6,-8.75,3,-5] if i==len(thread)-1 else [0]*4)[k]
            row.append(m.point(bow(-300)+s+dx,h-dw*sin(t)+dh,w+dw*cos(t)))
        rows.append(row)
    for i,(a,b) in enumerate(pairwise(rows)):
        def path(row,j):
            x=396 if i<9 else 456
            y=366+abs(j-9)*130/9
            return [(k,row[k%4],x+12.5*k,y) for k in range(5)]
        A,B=path(a,i),path(b,i+1)
        if thread[i+1][-1]>thread[i][-1]:A,B=B,A
        m.strip(A,B,'silk')
    for j,row in enumerate([rows[0],rows[-1]]):
        x=396+j*60
        m.poly(row,[(x,496),(x+12.5,496),(x+12.5,506),(x,506)],'silk')
def build():
    m=Skin()
    root=blade(m)
    foot=loop(m)
    grip=handle(m,foot)
    collar(m,grip,root)
    tie(m)
    return m.orient()
if __name__=='__main__':
    m=build()
    print(len(m.pts),len(m.tris),m.shells)
    for arr in (m.uv,m.pts[m.tris]):
        a,b,c=arr.transpose(1,0,2)
        v=np.linalg.norm(np.cross(b-a,c-a),axis=-1) if a.shape[1]==3 else np.abs(np.linalg.det(np.stack([b-a,c-a],axis=1)))
        print('surface',v.sum()*.5,'min',v.min()*.5)
    print(m.pts.min(0),m.pts.max(0))
