"""Loft the drawing in sheet coordinates. Positive depth goes towards the back.
The next station shares the preceding loop, including through the forks of the
fingers, crotch, nape and sleeves. UV numbers are in texels, origin upper left.
"""
import numpy as np
from math import sin,cos,pi
from collections import Counter,defaultdict
def v(*a):return np.array(a,float)
def mix(a,b,t):return (1-t)*a+t*b
def sat(t):return np.clip(t,0.,1.)
def sm(t):
    t=sat(t);return t*t*(3-2*t)
def unit(d):return d/np.maximum(1e-10,np.linalg.norm(d,axis=-1,keepdims=True))
def norm(d):return np.linalg.norm(d,axis=-1)
def wt(a,b,t):return {a:1-t,b:t}
def world(x,y,h):return (np.array([x,y,h])-v(273,771,1005))*v(1,1,-1)*scale
scale=1.75/990
sides={'L':1,'R':-1}
class Skin:
 def __init__(m):
    m.p=[];m.w=[];m.f=[];m.tags=[];m.uv=[];m.attrs=[];m.zone='';m.attr={}
 def pt(m,p,w):
    m.p.append(np.array(p,float));m.w.append(w)
    return len(m.p)-1
 def tag(m,name):
    m.zone=name;m.attr={}
 def attrset(m,i,*k):m.attr[i]=v(*k)
 def face(m,idx,uv):
    if len(idx)==4:
        a,b,c,d=[m.p[q] for q in idx]
        # pick the less distorted diagonal
        if norm(d-b)<norm(c-a):
            idx=idx[1:]+idx[:1];uv=uv[1:]+uv[:1]
    for j in range(2,len(idx)):
        t=[0,j-1,j]
        f=[idx[k] for k in t]
        m.f.append(f);m.tags.append(m.zone);m.uv.append([uv[k] for k in t])
        m.attrs.append([m.attr.get(i,v(0,0,0,0,0,0)) for i in f])
 def strip(m,a,b,x,X,y,Y,start=0,n=None,skip=(),xs=None):
    if n is None:n=len(a)
    if xs is None:xs=np.linspace(x,X,n+1)
    for j in range(n):
        i=(j+start)%len(a);ii=(i+1)%len(a)
        if i in skip:continue
        m.face([a[i],a[ii],b[ii],b[i]],[(xs[j],y),(xs[j+1],y),(xs[j+1],Y),(xs[j],Y)])
 def cap(m,a,x,y,r,h=None):
    if h==None:h=r
    # zip across the cap instead of many long slivers
    uv=[(x+r*cos(i*2*pi/len(a)), y+h*sin(i*2*pi/len(a))) for i in range(len(a))]
    u,l=0,len(a)-1
    while l-u>=2:
        if (l-u)%2:t=[u,l,l-1];l-=1
        else:t=[u,u+1,l];u+=1
        m.face([a[i] for i in t],[uv[i] for i in t])
 def finish(m,body=True):
    # Remove unused stations inside branch openings, orient the manifold.
    keep,m.f=np.unique(np.array(m.f),return_inverse=True);m.f=m.f.reshape(-1,3)
    m.p=np.array(m.p)[keep]
    m.w=[{n:float(w) for n,w in m.w[i].items() if w>1.e-6} for i in keep]
    m.uv=np.array(m.uv);m.attrs=np.array(m.attrs);m.tags=np.array(m.tags)
    m.xyz=np.array([world(*p) for p in m.p]) if body else m.p
    edge=defaultdict(list);adj=defaultdict(list)
    for j,f in enumerate(m.f):
        for a,b in zip(f,f[[1,2,0]]):edge[min(a,b),max(a,b)].append((a<b,j))
    for e,u in edge.items():
        assert len(u)==2 or (len(u)==1 and not body),(e,u,m.p[list(e)])
        if len(u)<2:continue
        (a,i),(b,j)=u;adj[i].append((a==b,j));adj[j].append((a==b,i))
    todo=[0];rev={0:False}
    for i in todo:
        for s,j in adj[i]:
            r=rev[i]^s
            if j not in rev:rev[j]=r;todo.append(j)
            else:assert rev[j]==r
    assert len(rev)==len(m.f)
    flip=np.array([rev[i] for i in range(len(m.f))],bool)
    a,b,c=m.xyz[m.f].transpose(1,0,2);n=np.cross(b-a,c-a)
    if np.sum((np.sum(n*a,1) if body else n[:,2])*np.where(flip,-1,1))<0:flip=~flip
    for arr in (m.f,m.uv,m.attrs):arr[flip]=arr[flip,::-1]
    m.n=m.normals(m.xyz)
    e=np.array(list(edge));print('verts',len(m.xyz),'tris',len(m.f),Counter(m.tags.tolist()),'min edge (mm)',round(1000*norm(m.xyz[e[:,0]]-m.xyz[e[:,1]]).min(),2))
    return m
 def normals(m,xyz):
    a,b,c=xyz[m.f].transpose(1,0,2);n=unit(np.cross(b-a,c-a))
    N=np.zeros_like(xyz)
    for j in range(3):np.add.at(N,m.f[:,j],n)
    return unit(N)

def body():
 m=Skin();T=[];m.tag('shirt')
 # Waist pinches above the waistband then spills over it. The near shoulder sags.
 for k,(h,x,y,w,d,tilt,slant,Y) in enumerate([
    (486,273,769,95,78,-3,0,174),(425,275,774,82,74,1,-3,146),
    (366,277,786,65,64,8,-4,120),(349,276,794,82,74,12,-3,110),
    (320,273,797,76,71,7,-5,94),(269,272,791,81,75,-5,-6,73),
    (218,272,782,88,79,-13,-9,50),(175,267,766,89,63,-19,-16,29),
    (190,258,731,57,30,-12,-46,15),(180,250,696,34,5,-7,-32,5)]):
    row=[]
    for j in range(12):
        t=j*pi/6;u,b=cos(t),sin(t)
        xx=x+w*u;yy=y+d*b;hh=h+tilt*u+slant*b
        if k in (2,3,4,5):
            xx-=u**3*[4,11,9,13][k-2]
            if k==5:hh-=abs(u)**5*15
        if k in (6,7) and b<0:
            yy-=b*(25 if k==7 else 14)
            hh-=b*(21 if k==7 else 19)
        if k==8:
            xx-=9*u;hh-=max(-b,0)*20+9*(1-abs(u))
        if k==9:yy-=5
        if k==0:hh+=29*abs(b)**6
        if k in (2,3,4):hh+=4*sin(5*t+1.7*k)
        if k<7 and k>2:yy+=4*sin(4*t+.7*k)
        if k==7:hh+=11*u**4+10*u**10;xx-=u**7*8
        if k==7 and u<0:hh-=max(0,-u-.77)*37
        if k==8:yy-=9*max(-b,0)**4
        if k<5:q=wt('hips','spine',sm((431-hh)/100))
        elif k==5:q=wt('spine','chest',.84)
        elif k<=7:q=wt('chest','shoulder'+('L' if u>0 else 'R'),float(sm((abs(u)-.36)/.60)*(.48 if k==7 else .34)))
        else:q=wt('chest','neck',.23 if k==8 else .83)
        a=m.pt([xx,yy,hh],q);row.append(a)
        m.attrset(a,xx,yy,hh,u,b,k)
    if k:
        skip=([11,0,5,6] if k in (6,7) else [])+([1,2,3] if k in (7,8) else [])
        m.strip(T[-1],row,279,507,last,Y,6,skip=skip)
    last=Y;T.append(row)
 # Layered shoulder: ten edges out of the shirt, turning into two lips
 m.tag('shelf')
 base=T[6][1:5]+[T[7][4]]+T[8][4:0:-1]+[T[7][1]]
 for i in base:
    x,y,h=m.p[i];m.attrset(i,x,y,h,0,0,0)
 for k,(Y,points) in enumerate([
 (236,[(364,851,204),(341,876,215),(299,885,211),(252,862,189),(252,827,148),(260,775,129),(283,769,118),(326,777,134),(358,792,145),(371,816,167)]),
 (225,[(398,856,204),(371,883,206),(323,896,196),(275,869,175),(272,842,136),(276,791,110),(298,787,101),(346,786,118),(372,795,130),(403,812,175)]),
 (217,[(438,853,186),(392,885,194),(330,896,182),(279,864,165),(281,847,122),(286,816,104),(309,798,91),(352,798,110),(388,802,117),(414,819,159)]),
 (203,[(383,848,172),(367,865,165),(327,877,159),(306,853,152),(297,846,135),(304,826,116),(321,811,114),(344,809,121),(359,818,130),(380,830,146)]),
 (195,[(397,853,125),(377,867,134),(354,874,124),(329,864,116),(318,846,108),(320,828,99),(333,820,96),(353,817,97),(378,823,106),(400,837,111)])]):
    row=[]
    for j,p in enumerate(points):
        a=m.pt(p,wt('chest','shoulderL',.08*sm((p[0]-275)/80)));row.append(a);m.attrset(a,*p,j,0,k+1)
    m.strip(base,row,279,385,247 if not k else last,Y,3);last=Y;base=row
 # end of the lip is a narrow run of quads
 m.cap(base,443,241,32,6)
 bridge=m.pt((273,766,544),{'hips':1.})
 for sgn,s in sides.items():
    def idx(j):return (j if s>0 else 6-j)%12
    leg(m,sgn,s,[T[0][idx(j)] for j in range(-3,4)]+[bridge])
    # arm aperture from outer top through the posterior pit to the front
    arm(m,sgn,s,[T[7][idx(0)],T[7][idx(1)],T[6][idx(1)],T[5][idx(1)],T[5][idx(0)],T[5][idx(-1)],T[6][idx(-1)],T[7][idx(-1)]])
 head(m,T[9])
 for j,p in enumerate(m.p):
    x,y,h=p
    if h>345 and abs(x-273)>120 and h<605:
        p[2]+=sm((h-357)/112)*(22 if x>273 else 34)
        p[1]-=sm((h-357)/114)*(14 if x>273 else 31)
        p[0]+=sm((h-357)/114)*(14 if x>273 else -2)
    if h<221 and y<693 and m.w[j].get('head',0)>0:
        p[0]=240+1.055*(x-240)
        p[1]+=9;p[2]-=3*sm((92-h)/70)
        # Pinch the two breaks in the lead away from the crown
        p[0]+=sm((x-274)/40)*14
        p[2]+=sm((x-274)/42)*5
    if 810<h<938:
        p[0]+=sm((h-810)/40)*sm((938-h)/22)*.12*(x-273-54*np.sign(x-273))
    if h>800:
        p[0]+=np.sign(x-273)*sm((h-896)/60)*max(0,774-y)*.14
 m.finish()
 neigh=[set() for i in m.p]
 for a,b,c in m.f:
    neigh[a].update((b,c));neigh[b].update((a,c));neigh[c].update((a,b))
 for it in range(3):
    w=[]
    for i,q in enumerate(m.w):
        x,y,h=m.p[i];r=defaultdict(float)
        if (abs(x-273)>49 and 159<h<280 and y>705) or (abs(x-273)>100 and 285<h<377):
            for a,k in [(i,.65)]+[(j,.35/len(neigh[i])) for j in neigh[i]]:
                for name,t in m.w[a].items():r[name]+=k*t
            q=dict(sorted(r.items(),key=lambda a:-a[1])[:4]);q={k:a/sum(q.values()) for k,a in q.items()}
        w.append(q)
    m.w=w
 return m

def leg(m,k,s,base):
 m.tag('leg'+k);L,S,F=[a+k for a in ('leg','shin','foot')]
 x0=5 if s<0 else 142
 # lateral distance to line of weight, knee offset, radius, front/back, raking hem
 for j,a in enumerate(base):
    x,y,h=m.p[a];t=(j-3)*pi/4
    m.attrset(a,x,y,h,cos(t),sin(t),-1)
 for i,(h,c,y,w,d,b,rake,uv) in enumerate([
 (548,56,763,53,77,75,-14,29),(610,59,747,43,69,78,6,53),
 (652,59,743,51,67,72,18,72),(677,58,741,42,59,65,4,83),
 (710,57,747,45,53,61,-8,97),(743,55,758,38,48,57,-20,112),
 (774,54,764,40,45,45,-14,125),(794,53,766,28,37,37,-1,136),
 (819,54,769,30,32,32,-8,147),(842,54,771,18,23,23,0,157),
 (903,55,777,15,20,19,1,180),(921,56,776,24,33,29,-5,190),
 (940,57,772,22,28,34,-4,199),(965,58,755,28,65,62,1,216),
 (979,58,742,31,85,72,-1,230),(993,58,741,32,85,74,0,239),(1005,58,741,30,83,72,0,247)]):
    row=[]
    for j in range(8):
        t=(j-3)*pi/4;u,l=cos(t),sin(t)
        xx=c+w*u;yy=y+(d if l<0 else b)*l;hh=h+rake*u
        if i<9:
            f=sin(3*t+i*1.91+s*.99)
            yy+=6*f;xx+=3.4*f+(-1 if s>0 else 1)*(i*.81)
            hh+=f*(6 if i<6 else 2)+(-9 if s>0 else 6)*sin(pi*i/9)
            if i==0:hh+=(.5-.5*u)*21;xx=max(4,xx)
            if i==1 and s<0 and j==3:xx+=11
        elif i<13:hh+=-4*s*cos(h*.25)+3.2*l
        else:
            xx+=max(0,772-yy)*(.35 if s>0 else .19)
            if j in (0,2):yy-=13;xx+=u*4
            if j in (4,6):yy+=8
            if i==13:hh+=max(0,-l)*9
        xx=273+s*xx
        if i<3:q=wt('hips',L,[.51,.86,.98][i])
        elif i<=9:q=wt(L,S,sm((h-660)/107))
        else:q=wt(S,F,sm((h-898)/57))
        a=m.pt((xx,yy,hh),q);row.append(a)
        m.attrset(a,xx,yy,hh,u,l,i)
    m.strip(base,row,x0,x0+127,5 if not i else last,uv,7)
    last=uv;base=row
 m.cap(row,174,454 if s<0 else 492,37,15)

def arm(m,k,s,base):
 m.tag('arm'+k);U,F,H=[a+k for a in ('arm','fore','hand')]
 x0=5 if s<0 else 113
 for j,a in enumerate(base):
    x,y,h=m.p[a];t=j*pi/4
    m.attrset(a,x,y,h,cos(t),sin(t),-1)
 for i,(h,c,y,w,d,rake,uv) in enumerate([
 (213,89,784,34,47,-24,282),(249,99,800,33,45,-10,300),
 (285,105,814,37,43,-10,318),(303,105,815,29,33,4,327),
 (327,108,813,39,42,-12,340),(351,110,810,35,40,-13,352),
 (360,111,802,21,26,-8,358),(386,122,791,23,26,-8,372),
 (423,143,773,18,21,-7,394),(461,164,752,14,16,-7,418),(478,174,744,15,14,-6,430)]):
    row=[]
    for j in range(8):
        t=j*pi/4;u,l=cos(t),sin(t)
        xx=c+w*u;yy=y+d*l;hh=h+rake*u
        f=sin(3*t+s+i*2.35)
        if i<=5:
            xx+=f*2.9;hh+=f*4.4;yy+=f*3.7
            if i==0:
                xx+=11*max(-u,0);hh+=32*max(-u,0)
            if i==1:hh+=16*max(-u,0)
        if s>0:hh-=max(0,14-1.7*i)
        if i<3:q=wt('shoulder'+k,U,[.49,.85,1][i])
        elif i<9:q=wt(U,F,sm((h-304)/90))
        else:q=wt(F,H,[.21,.66][i-9])
        xx=273+s*xx
        if i<=5:
            hh+=max(-u,0)*[-9,7,-4,8,0,0][i]
            if i==0:hh-=max(l,0)*11;hh+=max(u,0)*10
        off=[12,20,20,19,20,19,18,14,10,4,0][i]
        a=m.pt((xx+s*off,yy-[11,10,5,3,0,0,0,0,0,0,0][i],hh),q);row.append(a)
        m.attrset(a,xx,yy,hh,u,l,i)
    m.strip(base,row,x0,x0+98,257 if not i else last,uv,4)
    last=uv;base=row
 hand(m,k,s,base)
def hand(m,k,s,wrist):
 m.tag('hand'+k)
 H,Th,D,E=[a+k for a in ('hand','thumb','fingers','fingers2')]
 # Measured across the palm from little finger towards the thumb.
 def add(x,y,h,q,t=0,thumb=0):
    a=m.pt((273+x*s,y,h-(1 if s>0 else 0)),q)
    m.attrset(a,273+x*s,y,h,t,thumb,x)
    return a
 x0=221 if s<0 else 369
 # finger pads wrap from palm to inner side and from back to outer side
 def face(idx,coords,back):
    m.face(idx,[(x+x0+back*74,y+386) for x,y in coords])
 for a in wrist:
    x,y,h=m.p[a];m.attrset(a,x,y,h,0,0,abs(x-273))
 rows=[]
 for i,(lo,hi,h,dy,z) in enumerate([(165,206,498,-13,13),(171,221,518,-13,11),(177,225,536,-14,8)]):
    R=[[],[]];rows.append(R)
    for j in range(5):
        u=j/4;f=sin(pi*u);x=mix(lo,hi,u)
        for b in range(2):
            y=738-6*i-4*f-4*u+(1 if b else -1)*(z-2+2*f)-5*u**3
            if i==0 and b==0 and j==3:y-=4
            q=wt(H,Th,[.44,.17,0][i]*u**5) if i<2 else wt(H,D,.30)
            R[b].append(add(x,y,h+dy*u+4*f,q))
    for b in range(2):
        prev=rows[i-1][b] if i else [wrist[(4+j*(1 if not b else -1))%8] for j in range(5)]
        y=[14,30,48][i];Y=[0,14,30][i]
        for j in range(4):
            face([prev[j],prev[j+1],R[b][j+1],R[b][j]],[(4+j*10,Y),(14+j*10,Y),(14+j*10,y),(4+j*10,y)],b)
    for a,b in [(0,0),(4,1)]:
        if not i:
            face([wrist[a^4],R[0][a],R[1][a]],[(4+a*10,0),(4+a*10+4*b,14),(0+a*11,14)],b)
        elif a==0 or i!=1:
            r=rows[i-1];x=4+a*10+4*b;xx=a*11
            face([r[0][a],R[0][a],R[1][a],r[1][a]],[(x,Y),(x,y),(xx,y),(xx,Y)],b)
 # Each digit grows from a four-edge hole. Sides taper towards a blunt tip.
 for digit,(tx,ty,th) in enumerate([(176,715,575),(200,704,590),(229,704,586),(251,704,563),(246,692,501)]):
    thumb=digit==4
    if thumb:r=[rows[0][0][4],rows[1][0][4],rows[1][1][4],rows[0][1][4]]
    else:r=[R[0][digit],R[0][digit+1],R[1][digit+1],R[1][digit]]
    rx,ry,rh=np.mean([m.p[a] for a in r],0);rx=(rx-273)*s
    vec=unit(v(th-rh,0,-(tx-rx))) if not thumb else unit(v(501-rh,0,-(tx-rx)))*-1
    for j,t in enumerate([.34,.69,.949]):
        nr=[];p=mix(v(rx,ry,rh),v(tx,ty,th),t)
        p[1]+=(-3 if thumb else 4)*sin(pi*t)
        p[0]+=sin(pi*t)*(-1.8 if digit in (0,1) else 1.65)
        if thumb:p[2]-=4*sin(pi*t)
        d=([6.2,5.3,3.9] if thumb else [5.05,4.33,3.57])[j]
        q=wt(H,Th,[.8,1,1][j]) if thumb else wt(D,E,[.04,.95,1][j])
        for l in range(4):
            pp=p+d*((1 if l in (1,2) else -1)*vec+v(0,1 if l>=2 else -1,0))
            nr.append(add(*pp,q,t,float(thumb)))
        for l in range(4):
            b=int(l>=2)
            if not thumb:
                x=digit*15
                def pos(ll,j):
                    if j==-1:
                        return (4+digit*10+(10 if ll==1 else (mix(14+digit*10,x+10,.22)-4-digit*10 if ll==2 else 0)),48+(3 if ll==2 else 0))
                    return (x+[0,6,10,0][ll] if not b else x+[0,0,7,11][ll],[65,93,115][j])
            else:
                def pos(ll,j):
                    if j==-1:return (44 if ll in (0,1) else 45,14 if ll in (0,3) else 30)
                    return ([49,54,59][j],([14,24,29,14] if not b else [14,14,23,29])[ll])
            ll=(l+1)%4
            # split along diagonally opposed corners, with a little room at the root for the return
            if b:
                def alt(ll,j):
                    if j==-1:
                        if thumb:return (44 if ll in (2,3) else 45,14 if ll in (0,3) else 30)
                        return (mix(4+digit*10,x+1,.22) if ll==0 else 4+digit*10+(10 if ll==2 else 0),48+(3 if ll==0 else 0))
                    if thumb:return ([49,54,59][j],{2:29,3:19,0:14}[ll])
                    return (x+{2:11,3:5,0:1}[ll],[65,93,115][j])
                pos=alt
            face([r[l],r[ll],nr[ll],nr[l]],[pos(l,j-1),pos(ll,j-1),pos(ll,j),pos(l,j)],b)
        r=nr
    # Worn cap on each digit. The pad, not the nail, is foremost.
    apex=add(tx+(1.1 if thumb else 0),ty-1,th+(0 if thumb else .9),q,1,float(thumb))
    uv=[(59,14),(59,24),(64,24),(64,14)] if thumb else [(x,115),(x+6,115),(x+6,121),(x,121)]
    for j in range(4):face([r[j-1],r[j],apex],[uv[j-1],uv[j],np.mean(uv,0)],0)
def head(m,nk):
 # The drawn features follow an oblique line through the brow and nose.
 # Each station gives the profile at ear, temple, cheek, nostril and ridge.
 m.tag('face');rr=[]
 for i,(h,r,profile,bottom,Y) in enumerate([
 (217,20,(621,608,603,599,597),644,376),
 (200,24,(637,612,599,594,591),666,358),
 (186,31,(647,620,602,591,589),675,343),
 (180,34,(650,619,599,587,571),682,333),
 (164,39,(651,617,600,590,582),686,315),
 (150,41,(650,619,604,595,588),689,297),
 (135,42,(651,617,595,591,589),700,280),
 (112,47,(652,611,599,595,594),713,257)]):
    row=[]
    for j in range(12):
        if j<=8:
            l=4-abs(4-j);u=np.sign(j-4)*[1,.85,.44,.17,0][l];y=profile[l]
            
            if i in (3,4) and l==3:u*=1.35
            hh=h
            if i==3:hh+=6 if l==4 else (0 if l==3 else -4)
            if i==4:hh+=-1 if l==4 else 2
            if i==6:hh+=-7 if l==3 else 4 if l==1 else 0
            if i==0 and l==3:u*=1.41
            if l==0 and i in (4,5):u*=1.15;y-=6
            if l==0 and i==6:hh+=4
            if i<3:hh-=max(0,abs(u)-.42)*9
        else:
            u=cos((j-8)*pi/4)*.89;y=bottom-(10 if j!=10 else 0)
            hh=h+(1 if i==0 else -5)
            if i==5:hh-=4
        X=240+(hh-150)*.245+r*u;H=hh-.26*r*u
        x=240+(X-240)*.86;y2=648+(y-648)*.86;z=154+(H-150)*.85
        a=m.pt((x,y2,z),{'head':1});row.append(a)
        m.attrset(a,X,y,H,u,(1 if j>8 else -1)*sin(pi*(j-8)/(4 if j>8 else 8)),i)
    if i:
        m.strip(rr[-1],row,221,353,last,Y,0,8,xs=[221,239,261,277,287,297,313,335,353])
        m.strip(rr[-1],row,395,507,225-(i-1)*41/7,225-i*41/7,8,4,skip=[9,10] if 1<i<=5 else [])
    last=Y;rr.append(row)
 m.cap(rr[0][2:]+rr[0][:2],495,241,12,6)
 p=[rr[i][9] for i in (3,4,5)]+[rr[5][10]]+[rr[i][11] for i in (5,4,3,2,1)]+[rr[1][10]]+[rr[i][9] for i in (1,2)]
 m.tag('neck')
 for j in nk+p:m.attrset(j,*m.p[j],0,0,0)
 m.strip(nk,p,363,507,257,273,8)
 # Wind-bent, doubly breaking wave. The overhang is formed by turning the contour back on itself.
 m.tag('crown')
 prev=rr[-1]
 for j,a in enumerate(prev):
    m.attrset(a,*m.p[a],cos(pi*j/8),-sin(pi*j/8),0)
 for i,(Y,points) in enumerate([
 (298,[(173,646,115),(179,616,98),(196,604,94),(211,603,99),(228,607,112),(246,618,96),(256,632,89),(265,647,88),(276,668,91),(278,698,86),(239,724,97),(190,687,118)]),
 (309,[(179,652,92),(185,625,85),(204,614,71),(215,619,81),(226,616,96),(250,626,79),(273,634,68),(294,659,62),(328,715,75),(308,762,65),(249,746,72),(191,700,99)]),
 (319,[(191,651,84),(197,633,74),(207,624,58),(216,619,67),(228,620,79),(254,634,57),(280,640,50),(308,672,56),(330,722,72),(305,772,58),(251,751,48),(209,709,76)]),
 (330,[(207,666,70),(206,640,62),(209,621,49),(216,620,44),(224,627,57),(248,640,42),(269,654,37),(282,677,40),(284,702,43),(275,722,44),(252,713,40),(220,686,58)]),
 (341,[(216,674,46),(212,648,45),(220,631,34),(231,635,27),(243,637,25),(258,643,22),(278,662,18),(292,686,21),(294,712,24),(280,724,21),(256,712,18),(231,699,33)])]):
    row=[]
    for j,(x,y,h) in enumerate(points):
        a=m.pt([240+(x-240)*.91,648+(y-648)*.88,h+5*sat((h-30)/75)],{'head':1});row.append(a)
        m.attrset(a,x,y,h,-cos(pi*j/6),-sin(pi*j/6),i+1)
    m.strip(prev,row,363,507,283 if not i else last,Y,0);last=Y;prev=row
 m.cap(prev,435,364,72,12)

def pool(name):
 m=Skin();wake=name=='wake';m.tag(name)
 x,y,r,n,d,z=(104,474,25,12,.29,.032) if wake else (38,474,33,16,.4,.070)
 yy=.745 if wake else 0.
 a=m.pt((0,yy,z),{name:1});u=[x,y]
 for i,(rho,high) in enumerate([(.59,.56),(1,0)]):
    P=[];Q=[]
    for j in range(n):
        c,s=cos(2*pi*j/n),sin(2*pi*j/n)
        P.append(m.pt((d*rho*c,yy+d*rho*s*(1.13 if wake else 1),z*high),{name:1}))
        Q.append([x+r*rho*c,y+r*rho*s])
    for j in range(n):
        if i==0:m.face([a,P[j-1],P[j]],[u,Q[j-1],Q[j]])
        else:m.face([A[j-1],P[j-1],P[j],A[j]],[B[j-1],Q[j-1],Q[j],B[j]])
    A,B=P,Q
 return m.finish(False)

def objects():return dict(body=body(),wave=pool('wave'),wake=pool('wake'))
if __name__=='__main__':print(sum(len(m.f) for m in objects().values()))
