# Drafting units follow turn.png, with Y measured on the profile, V down.
S=1.78/968
def world(p):
    return (p[0]*S,(p[1]-770)*S,(1004-p[2])*S)
def sat(x): return min(1,max(0,x))
def smooth(x):
    x=sat(x)
    return x*x*(3-2*x)
def sp(x,a): return math.copysign(abs(x)**a,x)
def gauss(x): return exp(-x*x)
def lerp(a,b,t): return a+(b-a)*t
def mix(a,b,t):
    return {k:w for k,w in ((a,1-t),(b,t)) if w>1e-5}
def chain(t,keys):
    for i,(v,b) in enumerate(keys):
        if t<=v:
            if not i:return {b:1}
            u,a=keys[i-1]
            return {b:1} if a==b else mix(a,b,smooth((t-u)/(v-u)))
    return {keys[-1][1]:1}
def side(d):return '.L' if d>0 else '.R'
verts=[]; meta=[]; weights=[]; polys=[]; tex=[]; regions=[]
def pt(x,y,v,w,*data):
    verts.append((x,y,v))
    weights.append({w:1} if type(w)==str else w)
    meta.append((*data,0,0,0,0)[:4])
    return len(verts)-1
def patch(f,uv,region):
    polys.append(f);tex.append(uv);regions.append(region)
def stitch(r,s,rect,v,w,region,seam=None,ticks=None,skip=()):
    n=len(r)
    assert n==len(s)
    if seam is None:seam=n//2
    l,b=rect
    if ticks is None:ticks=[l+(b-l)*i/n for i in range(n+1)]
    for j in range(n):
        i=(j+seam)%n;k=(i+1)%n
        if i in skip: continue
        a,c=ticks[j:j+2]
        patch((r[i],s[i],s[k],r[k]),((a,v),(a,w),(c,w),(c,v)),region)
def bridge(r,s,rect,v,w,region):
    # Join two different evenly sampled perimeters. Keep cardinal loops aligned.
    n=len(r);m=len(s)
    l,b=rect
    i=j=0
    while i<n or j<m:
        a=r[(i+n//2)%n];h=s[(j+m//2)%m]
        face=[a,h];uv=[(lerp(l,b,i/n),v),(lerp(l,b,j/m),w)]
        if (j+1)/m <= (i+1)/n+1e-6:
            j+=1
            face.append(s[(j+m//2)%m]);uv.append((lerp(l,b,j/m),w))
        if (i+1)/n <= len(face[2:])*j/m+1e-6 or len(face)==2:
            i+=1
            face.append(r[(i+n//2)%n]);uv.append((lerp(l,b,i/n),v))
        patch(tuple(face),tuple(uv),region)
def tip(r,c,rect,v,w,region,seam=0):
    n=len(r)
    for j in range(n):
        i=(j+seam)%n
        a,b=[lerp(*rect,k/n) for k in (j,j+1)]
        patch((r[i],c,r[(i+1)%n]),((a,v),((a+b)/2,w),(b,v)),region)
def circle(n):
    for i in range(n):
        a=i*2*pi/n
        yield i,sin(a),cos(a)
def report(name):print(name,len(verts),sum(len(f)-2 for f in polys),flush=True)
