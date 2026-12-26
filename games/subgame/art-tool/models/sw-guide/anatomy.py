from rig import *

def hands(m,k,s,inner):
    m.tag='hands';m.hands[k]=len(m.p)
    # Radial edge, back of hand, little finger edge, palm
    def ring(d,height,width,shift,off):
        A=[]
        for i in range(10):
            t=i*pi/5
            h=height*np.cos(t);p=-width*np.sin(t)
            if i in (0,5):p=0
            P=palm(k,d,h+shift,p+off)
            A.append(m.add(P,pair('fore'+k,'hand'+k,smooth((d+32)/42))))
        return A
    prev=remap(inner,813,10,194)
    # start both loops at the same corner of the wrist
    for i,(d,h,w,c,o) in enumerate([(0,25,17,0,0),(19,31,18,3,0),(48,37,17,0,-1)]):
        A=ring(d,h,w,c,o)
        row=remap(A,813,21+d,194)
        if i==0:
            # sleeve starts on outer arm, angular zero on the hand is the thumb
            prev=remap(inner[:1]+inner[:0:-1],813,10,194)
        m.band(prev,row,skip=([9,0] if i==2 else []))
        if i==1:base=A
        prev=row
    thumb=[base[-1],base[0],base[1],A[1],A[0],A[-1]]
    # transverse pairs on either side of the four finger webs
    knuckles=[]
    for d in [64,78]:
        ringA=[]
        for i in range(10):
            h=[34,34,17,0,-17,-34,-34,-17,0,17][i]
            b=[1,-1,-1,-1,-1,-1,1,1,1,1][i]
            x=d-5*(h<0)-6*(h<-22)+3*(h==0)
            ringA.append(m.add(palm(k,x,h,b*(8.8 if d==78 else 12)-3), 'hand'+k))
        row=remap(ringA,813,21+d,194)
        m.band(prev,row);prev=row
    for f in range(5):
        n=('index' if f==0 else 'fingers' if f<4 else 'thumb')+k
        if f==4:pts=[(35,34,21,10),(36,40,37,9),(33,42,55,8),(29,40,67,6)]
        else:
            h=25.5-f*17
            length=[.902,.99,.924,.784][f]
            pts=[(78+length*(d-78)-(f==3)*9,h*(.99-.0021*(d-87))+b+[-1,-.4,.4,1.2][f],-3+length*inset+[2,5.8,1.9,4.7][f]*smooth((d-80)/41),r*(.94 if f==3 else 1)) for d,b,inset,r in [(87,0,1,8.4),(108,-1,5,7.5),(129,-1,15,7),(139,-1,26,5.85)]]
        if f==4:P=thumb
        else:P=[ringA[i%10] for i in (1+f,2+f,9-f,10-f)]
        x0=812+f*41
        prev=remap(P,x0,111,32)
        for i,(d,h,off,r) in enumerate(pts):
            T=unit(np.subtract(pts[min(i+1,3)][:3],pts[max(i-1,0)][:3]))
            u=unit(np.cross(T,Y));b=np.cross(u,T)
            A=[]
            for j in range(6):
                t=(j+.75)*pi/3
                if f==4:t+=pi*1.12
                q=v(d,h,off)+r*(cos(t)*b-sin(t)*u)
                p=palm(k,*q)
                a=m.add(p,pair('hand'+k,n,[.52,.97,1,1][i]))
                A.append(a)
            row=remap(A,x0,[123,153,182,193][i],32)
            m.band(prev,row);prev=row
        m.fan(row[:-1],m.add(palm(k,*(v(d,h,off)+2.1*T)),n,(x0+16,201)))
def feet(m,k,s):
    m.tag='feet';m.feet[k]=len(m.p)
    hip=bones['foot'+k][1]
    # Cross sections from the shin above the hem to the pointed toes
    prev=None
    for i,(distance,width,depth,top,bottom) in enumerate([
        (-48,29,0,0,0),(-24,25,0,0,0),(3,27,0,0,0),
        (-27,26,0,19,-49),(-12,29,0,22,-56),(19,30,0,21,-56),(57,31,3,4,-49),(92,39,3,-9,-56),(119,40,1,-20,-56),(145,36,-3,-25,-55),(164,28,-11,-30,-53)]):
        if i==1:continue
        A=[]
        for j in range(8):
            a=j*pi/4;u=sin(a);b=cos(a)
            if i<3:
                r=width*(.84 if i==0 else .80)
                p=hip+v(s*r*u,-b*(r+2),[250,126,44][i]*foot_scale)
                if i==0:p+=s*8*X
                w='shin'+k
            else:
                d=distance
                if i==3:d-=15*(1-b)
                if i<6:d+=max(0,b)*[35,30,14][i-3]
                if i>=9:d-=max(0,u)*15
                p=hip+foot_scale*ankle_rot@v(s*(width*u+depth),-d,mix(bottom,top,.5+.5*b))
                w='foot'+k
            A.append(m.add(p,w))
        q=remap(A[4:]+A[:4],747,[9,31,48,58,71,84,102,122,142,160,174][i],52)
        if i:m.band(prev,q)
        prev=q
    m.fan(prev[:-1],m.add(hip+foot_scale*ankle_rot@v(-21*s,-171,-42),'foot'+k,(773,178)))

