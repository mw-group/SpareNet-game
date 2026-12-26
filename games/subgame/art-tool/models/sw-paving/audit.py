from check import *
from examine import collision
gl=Read()
B=body();S=stone()
def lookup(m,n):
    return [np.linalg.norm(m.v-p,axis=1).argmin() for p in n.v]
ib=lookup(gl.meshes['body'],B);isl=lookup(gl.meshes['slab'],S)
for i in range(10):
    (_,a),(_,b)=gl.model('rise',i)
    v=a[ib];w=b[isl]
    hits=collision(B,va=v)
    print('rise',i,'folds',len(hits),'block',len(collision(B,S,v,w)),len(collision(S,B,w,v)))
    if hits:print(hits[:2])
for m in [B,S]:
    # Check across hard creases and UV seams, filtered by incident surface normal
    a,b,c=m.v[m.f].transpose(1,0,2)
    nf=np.cross(b-a,c-a);nf/=np.linalg.norm(nf,axis=1)[:,None]
    nv=np.zeros_like(m.v)
    for i in range(3):np.add.at(nv,m.f[:,i],nf)
    nv/=np.linalg.norm(nv,axis=1)[:,None]
    close=[]
    for i,p in enumerate(m.v):
        sel=(((np.minimum(np.minimum(a,b),c)-6<p)&(np.maximum(np.maximum(a,b),c)+6>p)).all(1))&((nf@nv[i])>.65)
        adj=np.unique(m.f[(m.f==i).any(1)])
        for j in np.where(sel)[0]:
            if np.isin(m.f[j],adj).any():continue
            t=(p-a[j])@nf[j]
            if abs(t)>6:continue
            A,Bb,C=m.v[m.f[j]]
            dist=[]
            for x,y in [(A,Bb),(Bb,C),(C,A)]:
                d=y-x
                dist.append(norm(p-x-np.clip((p-x)@d/(d@d),0,1)*d))
            if min(dist)<6 or min(np.cross(y-x,p-x)@nf[j] for x,y in [(A,Bb),(Bb,C),(C,A)])>=0:close.append((i,j,round(t,2)))
    print('near',len(close),close[:10])
im=Image.new('L',(1600,1400))
for i,(a,el,bg) in enumerate([(0,1,0),(180,1,0),(30,4,192),(-55,6,59)]):
    im.paste(view(gl.model('stoops',4),a,el,(800,700),zoom=.318,tex=gl.tex,aa=2,bg=bg),((i%2)*800,(i//2)*700))
im.save('tmp/details.png')
