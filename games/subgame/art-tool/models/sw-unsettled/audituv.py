import numpy as np
def islands(F,UV):
    d={}
    for i,tri in enumerate(UV):
        for a in tri:
            d.setdefault(tuple(a),[]).append(i)
    seen=set()
    for i in range(len(F)):
        if i in seen:continue
        q=[i];seen.add(i)
        for j in q:
            for a in UV[j]:
                for b in d[tuple(a)]:
                    if b not in seen:q.append(b);seen.add(b)
        yield q
def area(t):
    a,b,c=t.transpose(1,0,2)
    return ((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]))/2
if __name__=='__main__':
    from collections import Counter
    import sys
    f=np.load('tmp/cut.npz')
    UV=f['UV']*1024;F=f['ids'][f['F']];S=f['S']
    for q in sorted(islands(F,UV),key=len,reverse=True):
        uv=UV[q].reshape(-1,2)
        print(len(q),S[q[0]],uv.min(0).astype(int),np.ptp(uv,0).astype(int),round(area(UV[q]).sum()),'flips',sum(area(UV[q])<0))

def layout(F,UV,S,source):
    """Locked shelf layout, following the long direction of the section charts.
    Each shelf leaves empty texels for the mip chain. The last 81 px contain the raised lips."""
    groups={}
    for inds in islands(F,UV):
        n=len(inds)
        if n==8 and UV[inds,:,1].min()>.92:continue
        label='face' if n==260 else 'grass' if n==34 else 'coat' if n>=252 else 'face' if n>=230 else 'arm' if n>=170 else 'leg' if n>=140 else 'foot' if n>=40 else 'cap' if n>=18 else 'palm' if n==8 else 'other'
        groups.setdefault(label,[]).append(inds)
    def place(inds,x,y,width,height,stretch=0):
        uv=UV[inds].copy()
        # minimum area box
        costs=[]
        for ang in np.arange(0,180,.5)*np.pi/180:
            co,si=np.cos(ang),np.sin(ang)
            R=np.array([[co,-si],[si,co]])
            q=uv@R;w,h=np.ptp(q,(0,1))
            if (w<h)==(width<height):costs.append((w*h,q))
        q=min(costs,key=lambda a:a[0])[1];q-=q.min((0,1));q/=q.max((0,1))
        if stretch:
            # ease more space into narrow parts of the unwrapped sleeve 
            v=q[:,:,1]
            side=np.linspace(0,1,61)
            left=[];right=[]
            for s in side:
                vals=q[:,:,0][abs(v-s)<.066];left.append(min(vals));right.append(max(vals))
            l=np.interp(v,side,left);r=np.interp(v,side,right)
            u=q[:,:,0];expanded=(u-l)/(r-l+.00001)
            ratio=np.clip((.96-r+l)/.4,0,1)
            for d in range(6):
                t=q.copy()
                t[:,:,0]+=ratio*(expanded-u)*stretch*(.75**d)
                if (area(t)>1.e-7).all():q=t;break
        UV[inds]=(q*[width,height]+[x,y])/1024.
    for j,idx in enumerate(groups['coat']):place(idx,5+236*j,5,226,437)
    # Allow a full strip for the lids, lips and side planes of the nose.
    for idx in groups['face']:
        ids=source[F[idx]]
        if not np.any(ids%20==0):
            place(idx,477,277,245,165)
            continue
        j=(ids+10)%20-10
        row=ids//20-14
        uu=599.376+np.sign(j)*np.array([0,18,39,65,94,122.5])[abs(j)]
        vv=np.array([5,32,52,70,89,108,131,152,178,197,217,237,254,267])[row]
        UV[idx]=np.stack([uu,vv],2)/1024
    for j,idx in enumerate(groups['grass']):place(idx,5+j*192,944,182,75)
    for ind,slot in zip(groups['leg'],[(732,5,138,437),(880,5,138,437),(605,452,137,480),(752,452,137,480)]):place(ind,*slot,.46)
    for j,idx in enumerate(groups['arm']):place(idx,5+150*j,452,140,480,.48)
    for j,idx in enumerate(groups['foot']):place(idx,899,452+j*67,120,57)
    other=sorted(groups['other'],key=lambda i:area(UV[i]).sum(),reverse=True)
    for j,idx in enumerate(other[:2]):place(idx,899,720+48*j,120,38)
    for j,idx in enumerate(other[2:]):place(idx,899+j*43,816,34,56)
    place(groups['cap'][0],899,816,120,56)
    for j,idx in enumerate(groups['palm']):place(idx,968+28*j,882,19,50)
    return UV
