# Additional pattern rows shared with the high surface. Keep armholes and
# branching seams untouched. Insertions run the entire way around each limb.
from collections import defaultdict
def seam_rows():
    rows={'body':{184:[189,196,199],206:[210,217,221,225]},
          'leg':{400:[410],421:[431],448:[460],531:[536,541],547:[554],574:[587],598:[604],931:[943]},
          'sleeve':{424:[432,437],457:[464]},
          'hat':{107:[111]},
          'face':{}}
    if lite:rows={"leg":{531:[538],598:[604]},"body":{184:[191],206:[210,218,224]},"hat":{107:[111]}}
    old=defaultdict(dict)
    for p in range(len(polys)):
        name=regions[p].split('.')[0]
        if name not in rows or len(polys[p])!=4:continue
        st=tex[p]
        if st[0][1]!=st[3][1] or st[1][1]!=st[2][1]:continue
        low=st[0][1];high=st[1][1]
        if low not in rows[name] or high<=low:continue
        a,b,c,d=polys[p]
        def split(a,b,v,t):
            k=(a,b,v)
            if k not in old[name]:
                w={s:lerp(weights[a].get(s,0),weights[b].get(s,0),t) for s in set(weights[a])|set(weights[b])}
                old[name][k]=pt(*[lerp(x,y,t) for x,y in zip(verts[a],verts[b])],w,*[lerp(x,y,t) for x,y in zip(meta[a],meta[b])])
            return old[name][k]
        i,j,u=a,d,low
        for v in rows[name][low]:
            t=(v-low)/(high-low)
            l=split(a,b,v,t);r=split(d,c,v,t)
            patch((i,l,r,j),((st[0][0],u),(st[0][0],v),(st[3][0],v),(st[3][0],u)),regions[p])
            i,j,u=l,r,v
        polys[p]=(i,b,c,j)
        tex[p]=((st[0][0],u),st[1],st[2],(st[3][0],u))
    report('pattern')
# Suede tab on the jaw, more defined chin, fuller cheek transition.
for i in range(len(verts)):
    x,y,v=verts[i]
    if v<185 and abs(x)<47:
        dx=abs(x)/.19; z=(v-36)/.19
        cheek=gauss((z-555)/110)*gauss((dx-145)/50)*gauss((y-731)/28)
        x*=1+.042*cheek
        y-=1.35*cheek
        y-=4.3*gauss((z-601)/86)*gauss((dx-143)/34)*gauss((y-736)/19)
        y+=1.11*gauss((z-388)/37)*gauss((dx-76)/52)*gauss((y-717)/19)
    verts[i]=x,y,v
seam_rows()
# omit unused construction points on the two shield ends
used=sorted(set(k for f in polys for k in f))
remap={x:i for i,x in enumerate(used)}
polys=[tuple(remap[k] for k in f) for f in polys]
verts,weights,meta=[[a[i] for i in used] for a in (verts,weights,meta)]
