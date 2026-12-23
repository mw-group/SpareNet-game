# Right-handed pitch measured from the four spars of the reference.
def rotor(s,x,y,z):
    a=radians(-20+90*s)
    return (x*cos(a)+z*sin(a),y,z*cos(a)-x*sin(a))
def hub(r,y):
    return [rotor(0,r*sin((j-.5)*pi/6),y,r*cos((j-.5)*pi/6)) for j in range(12)]
def fan():
    start('sails')
    A=hub(.438,-.127);B=hub(.438,.089)
    for i in range(12):
        if i%3:quad([A[i],A[(i+1)%12],B[(i+1)%12],B[i]],'deep')
    L=A
    for r,y,k in [(.416,-.221,'oak'),(.331,-.256,'gold'),(.282,-.326,'gold')]:
        M=hub(r,y)
        loopbridge(L,M,k,1,0,3);L=M
    for i in range(12):
        P=[M[i-1],M[i],(0,-.355,0)]
        mapped(P,'gold',[(.5+p[0]*1.72,.5-p[2]*1.725) for p in P])
    H=hub(.344,.15);loopbridge(B,H,'oak');planar(H,'deep',(0,2))
    for s in range(4):
        a=s*3;R0=[A[a],A[a+1],B[a+1],B[a]]
        stations=[(.62,.14,.14),(1.41,.114,.112),(1.527,.105,.094),(2.632,.10,.088),(3.64,.094,.083),(4.749,.093,.079),(5.704,.089,.076),(5.899,.098,.092),(6.006,.076,.067)]
        rails=[]
        for j,(z,w,t) in enumerate(stations):
            P=[rotor(s,l*w,y*t,z) for l,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            for i in range(4):
                if i==1 and 3<=j<=6:continue
                k=(i+1)%4
                mapped([R0[i],R0[k],P[k],P[i]],'gold' if j in (0,2,8) else 'deep' if i==2 else 'oak',[(0,0),(0,1),(1,1),(1,0)])
            if 2<=j<=6:rails.append(P)
            R0=P
        quad(P,'gold')
        last=None
        for j,(z,w,t) in enumerate(stations[2:7]):
            H=[]
            for i in (0,1):
                q=[rails[j][1+i]]
                for u in [.358,.726,1.]:
                    d=z+.057*sin(pi*u)*cos(j*.73)
                    x=w+u*(.861+.282*j/4-.108*sin(pi*j/4))
                    h=-.027-.185*sin(pi*u)*(.67+.33*sin(j*pi/4))+.058*(2*i-1)
                    q.append(rotor(s,x,h,d))
                H.append(q)
            if last:
                for f in range(2):
                    for i in range(3):
                        P=[last[f][i],last[f][i+1],H[f][i+1],H[f][i]]
                        quad(P,'canvas',1-(j-1)/4,1-j/4,[0,.358,.726][i],[.358,.726,1][i])
                quad([last[0][-1],last[1][-1],H[1][-1],H[0][-1]],'oak')
            if j in (0,4):loopbridge(H[0],H[1],'oak',closed=False)
            last=H
    end()
fan()
