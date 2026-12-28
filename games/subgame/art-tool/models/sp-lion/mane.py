chart('mane',945,248)
# bottom -> right -> crown. Lateral sweeps of 12 differently sized locks.
rings=[border]
def angle(p):return atan2(p[0],916-p[2])%(2*pi)
for i in border:tex(i,angle(P[i])/(2*pi),0)
# inner roll, knitted band, crown, outer edge and back
data=[(282,236,229,156),(303,253,239,202),(324,275,245,223),(343,296,249,192),(375,325,263,172),(420,365,264,126),(452,390,268,57),(460,403,272,-18),(447,395,270,-103),(416,365,264,-174),(376,328,252,-232),(324,284,231,-275)]
levels=[0,.076,.155,.212,.26,.323,.42,.52,.61,.708,.803,.90,1]
def lobes(j,k):
    l=j/5
    ph=(l+.06+.105*sin(k*.74+l*1.25)+.12*cos(l*2.09)+.12*sin(l*1.047))*(2*pi)
    return .5+.5*cos(ph)
for k,(rw,rh,rd,deep) in enumerate(data,1):
    r=[]
    for j in range(60):
        a=j*pi/30; b=lobes(j,k)
        f=[0,.27,.44,.35,.38,.8,1,1,1,.96,.8,.63,.44][k]
        bulge=(b-.42)*f*(54+14*sin(3*a+1))
        shift=(.032*sin(k*.62+a*3)+.026*sin(k*.77)+.018*cos(6*a))*f
        a+=shift
        x=(rw+bulge+12*sin(3*a)*f)*sin(a)
        z=916-(mix(rd,rh,smooth(.5-cos(a)))+bulge)*cos(a)
        d=deep+bulge*cos((k-1)*pi/14)*1.55
        # forelock sweeping over forehead
        fringe=exp(-((j-30-.63*sin(k*1.08))/2.15)**2)
        d+=fringe*[0,105,101,40,7,0,0,0,0,0,0,0,0][k]
        z-=fringe*[0,75,15,3,0,0,0,0,0,0,0,0,0][k]
        if k<6:
            z+=19*exp(-((j-30)/6)**2)
        # curve underside over shoulders, leaving an oval for the scarf
        s=j if j<30 else j-60
        soft=(1-smooth((abs(s)-3.5)/5.5))
        if soft>0:
            w=[0,165,176,185,194,199,204,201,188,154,129,106,94][k]
            x=mix(x,w*s/4,soft*.82)
            z=mix(z,[0,680,680,676,673,671,670,675,682,687,699,713,731][k]+.9*s*s,soft*.85)
            d=mix(d,[0,182,157,131,98,57,5,-57,-120,-165,-201,-236,-278][k],soft)
        if 1<k<9 and abs(s)<4 or 1<k<5 and abs(abs(s)-15)<3:r.append(-1);continue
        i=v([x,-d,z],tw('head',1-.32*soft,'neck',.32*soft))
        r.append(i)
    mark(r,levels[k])
    if k==1:
        # triangulate irregular cheek boundary by polar angle
        aa=[uv[i][0] for i in border]+[1];bb=[uv[i][0] for i in r]+[1]
        m=n=0
        while m<len(border) or n<60:
            if n>=60 or m<len(border) and aa[m+1]+aa[m]<bb[n+1]+bb[n]:
                face(border[m%len(border)],border[(m+1)%len(border)],r[n%60],wrap=True);m+=1
            else:
                face(r[n%60],r[(n+1)%60],border[m%len(border)],wrap=True);n+=1
    else:
        skip=[j for j in range(60) if (j<4 or j>=56) and k<=9 or (12<=j<18 or 42<=j<48) and k<=5]
        join(rings[-1],r,skip)
    rings.append(r)
neckloop=blockhole(rings[1:10],-4,4)
neckloop=neckloop[4:]+neckloop[:4]
chart('back',305,296)
def backmap(r,t):
    for j,i in enumerate(r):
        a=2*pi*j/len(r)
        tex(i,.5+.5*t*sin(a),.5-.5*t*cos(a))
last=rings[-1];backmap(last,1)
for n,t in [(48,.80),(36,.60),(24,.39),(12,.195)]:
    r=[]
    for j in range(n):
        a=2*pi*j/n
        d=277+78*(1-t*t)+12*sin(6*a+4*t)*t
        i=v([324*t*sin(a),d,930-t*(267-22*cos(a))*cos(a)],'head');r.append(i)
    backmap(r,t);join(last,r);last=r
c=tex(v([0,354,930],'head'),.5,.5)
for j,i in enumerate(last):face(i,last[j-1],c)
# Puffs are sewn into sockets in the arc
for sign in (-1,1):
    chart('puff'+str(sign),144,77,1)
    r=blockhole(rings[1:6],(15*sign-3)%60,(15*sign+3)%60)
    if sign==-1:r=r[6::-1]+r[:6:-1]
    last=mark(r,0)
    for idx,(dx,d,rx,rz) in enumerate([(318,234,80,97),(330,270,76,94),(344,302,53,63)]):
        r=[]
        for j in range(20):
            a=2*pi*(j-8)/20
            t=1+.044*cos(a*6+idx)
            r.append(v([sign*(dx+rx*t*.87*sin(a)),-d+.49*rx*t*sin(a),923+rz*t*cos(a)],'head'))
        mark(r,(idx+1)*.248);join(last,r);last=r
    cap(last,[sign*355,-321,923],'head',1)
