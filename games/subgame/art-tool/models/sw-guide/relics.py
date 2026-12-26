from rig import *

def lantern(m):
    # Spun iron with a bellied glass, a vent and a bail
    last=None
    for i,(z,r,y) in enumerate([(0,35,362),(7,50,354),(17,53,345),(22,45,337),(60,56,300),(99,45,265),(102,55,260),(110,55,252),(123,34,240),(133,37,230),(140,8,222)]):
        ring=[]
        for j in range(10):
            a=j*pi/5
            ring.append(m.add(lamp+v(r*sin(a),r*cos(a),z),'lamp'))
        A=remap(ring,816,y,194)
        if i:m.band(last,A)
        else:m.face(*disc(A[:-1],30,754,14))
        last=A
    m.face(*disc(A[:-1],70,754,14))
    for i in range(9):
        a=i*pi/4
        ring=[]
        for j in range(3):
            b=j*2*pi/3;r=14+6*cos(b)
            ring.append(m.add(lamp+v(r*sin(a),6*sin(b),160-r*cos(a)),'lamp'))
        if i==0:first=ring
        A=remap(ring if i<8 else first,697,716+i*8.75,74)
        if i:m.band(last,A)
        last=A
def seal(m):
    # Flatten two coils into a common crossing. Split its last section for the V.
    origin=v(-52,-101,1067)
    def place(x,y,z):return origin+rot(Z,-23)@v(x,y,z)
    ring=[(-1,0),(-.64,1),(.63,1),(1,0),(.62,-1),(-.64,-1)]
    for i,(x,h,r) in enumerate([(-18,10,6),(-11,15,9),(-5,16,10),(0,13,8),(9,16,10),(16,12,8)]):
        A=[]
        for y,z in ring:
            A.append(m.add(place(x-3.4*z,-8+y*r,z*h),'knot'))
        q=remap(A[3:]+A[:3],847,802+i*25,160)
        if i:m.band(prev,q)
        else:m.face(*disc(q[:-1],110,754,14))
        prev=q
    for s in [-1,1]:
        start=[A[j] for j in ([0,1,2,3] if s>0 else [0,5,4,3])]
        end=[m.add(place(42-5*z*s,-9+6*y,s*(16+5*z)),'knot') for y,z in [(-1,-1),(-1,1),(1,1),(1,-1)]]
        q=remap(end,536,771,62)
        m.band(remap(start,536,709,62),q)
        m.face(*disc(q[:-1],150,754,14))
    for i in range(2):
        A=[m.add(place(x,-10+y,-16.04-30*i),'knot') for x,y in [(-9,-4),(9,-4),(9,4),(-9,4)]]
        row=remap(A,611,709+67*i,52)
        if i:m.band(prev,row)
        prev=row
    m.face(*disc(A,190,754,14))
