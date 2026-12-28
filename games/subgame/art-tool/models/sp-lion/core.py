from math import sin,cos,sqrt,pi,atan2,exp
import bmesh,collections,struct,json
P=[]; W=[]; F=[]; T=[]; C=[]; G=[]; sizes={}; location={}
def sat(x):return max(0,min(1,x))
def smooth(x):x=sat(x);return x*x*(3-2*x)
def unit(x):
    x=np.array(x);return x/np.linalg.norm(x)
def mix(a,b,k):return a*(1-k)+b*k
def tw(*pairs):
    w=collections.defaultdict(float)
    for name,k in zip(pairs[::2],pairs[1::2]):
        if type(name)==str:w[name]+=k
        else:
            for n,v in name.items():w[n]+=k*v
    w=dict(sorted([(n,v) for n,v in w.items() if v>1e-5],key=lambda it:-it[1])[:4])
    return {n:v/sum(w.values()) for n,v in w.items()}
def v(p,w):
    P.append(np.array(p,dtype=float)); W.append(tw(w,1));return len(P)-1
def chart(n,x,y,team=0):
    global tag,part,uv
    tag=n;part=team;uv={};sizes[n]=(x,y)
def tex(i,u,t):
    uv[i]=(u,t);return i
def face(*ii,wrap=False):
    ii=list(dict.fromkeys(ii))
    if len(ii)<3:return
    st=np.array([uv.get(i,(-1.,-1.)) for i in ii],float)
    if wrap:
        ok=st[:,0]>=0
        if np.ptp(st[ok,0])>.52:st[(st[:,0]<.5)&ok,0]+=1
        if np.any(~ok):st[~ok,0]=np.mean(st[ok,0])
    if len(ii)==4:
        d=lambda i,j:np.linalg.norm(P[ii[i]]-P[ii[j]])
        if d(0,2)>d(1,3)*1.001:ii=ii[1:]+ii[:1]; st=np.roll(st,-1,axis=0)
    for k in range(1,len(ii)-1):
        F.append([ii[0],ii[k],ii[k+1]]);T.append(st[[0,k,k+1]]);C.append(tag);G.append(part)
def mark(r,t,u0=0):
    for j,i in enumerate(r):tex(i,(j/len(r)+u0)%1,t)
    return r
def join(a,b,skip=()):
    m,n=len(a),len(b);j=k=0
    while j<m or k<n:
        s=(j+1)*n;t=(k+1)*m
        old=j
        ar=[a[j%m],b[k%n]]
        if t<=s:k+=1;ar.append(b[k%n])
        if s<=t:j+=1;ar.append(a[j%m])
        if old not in skip:face(*ar,wrap=True)
def cap(a,p,w,t):
    c=tex(v(p,w),-1,t)
    for j,i in enumerate(a):
        u=uv[i][0];uu=uv[a[j-1]][0]
        if abs(uu-u)>.51:
            if u<uu:uv[i]=(u+1,uv[i][1])
            else:uv[a[j-1]]=(uu+1,uv[a[j-1]][1])
        tex(c,.5,t);face(i,a[j-1],c)
        uv[i]=(u,uv[i][1]);uv[a[j-1]]=(uu,uv[a[j-1]][1])
    return c
def blockhole(rows,start,end):
    return [rows[0][j%len(rows[0])] for j in range(start,end)]+[r[end%len(r)] for r in rows[:-1]]+[rows[-1][j%len(rows[-1])] for j in range(end,start,-1)]+[r[start%len(r)] for r in rows[::-1][:-1]]
def pack():
    # best short-side fit, rotate if needed
    def fit(s,mode):
        bins=[(0,0,1024,1024)];loc={}
        for n,(x,y) in sorted(sizes.items(),key=lambda it:-(max(it[1])**mode[0]*min(it[1])**(1-mode[0]))):
            x=int(s*x)+10;y=int(s*y)+10
            choices=[]
            for bx,by,bw,bh in bins:
                for w,h,flip in [(x,y,0),(y,x,1)]:
                    if w<=bw and h<=bh:
                        a,b=sorted([bw-w,bh-h])
                        choices.append(([(a,b),(b,a),(bw*bh-w*h,a),(by+h,bx)][mode[1]],bx,by,w,h,flip))
            if not choices:return
            _,x,y,w,h,f=min(choices)
            loc[n]=(np.array([x+5,y+5]),np.array([w-10,h-10]),f)
            new=[]
            for i,j,l,k in bins:
                if i>=x+w or j>=y+h or i+l<=x or j+k<=y:new.append((i,j,l,k));continue
                if x>i:new.append((i,j,x-i,k))
                if y>j:new.append((i,j,l,y-j))
                if x+w<i+l:new.append((x+w,j,i+l-x-w,k))
                if y+h<j+k:new.append((i,y+h,l,j+k-y-h))
            bins=[(i,j,l,k) for i,j,l,k in set(new) if not any(q<=i and r<=j and q+e>=i+l and r+f>=j+k and (i,j,l,k)!=(q,r,e,f) for q,r,e,f in new)]
        return loc
    s=1024/sqrt(sum(x*y for x,y in sizes.values()))
    for scale in np.arange(s,.1,-.006):
        for i in [1,.75,.5,.25]:
            for j in range(4):
                r=fit(scale,(i,j))
                if r:
                    location.update(r);print('Atlas',round(scale,3),round(sum(w[0]*w[1] for x,w,f in r.values())/1024**2,3));return
def atlas(tag,st):
    xy,wh,flip=location[tag]
    return (xy+wh*(st[:,::-1] if flip else st))/1024
