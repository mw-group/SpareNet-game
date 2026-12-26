from acting import *
from pigment import *
import sys
def scan(m,name,count=10):
    fs=[stress(name)] if name in hard else [load_pose(name,t*clips[name]/count) for t in range(count)]
    collisions=Counter();err=Counter();z=1;seen=[]
    for p in fs:
        P=posed(m,p)
        z=min(z,P[:,2].min())
        i,j=hits(m,P)
        seen.append(len(i))
        for a,b in zip(i,j):
            k=tuple(sorted([(m.labels[a].item(),int(m.U[a,:,1].min())),(m.labels[b].item(),int(m.U[b,:,1].min()))]))
            collisions[k]+=1
        for n,a in p.excess.items():err[n]=max(err[n],abs(a))
    print(name,seen,'minz',round(z,4),'IK reach (mm)',{k:round(v*1e3) for k,v in err.items() if v>.0001},'cup',fs[0].p('bowl').round(3))
    print(collisions.most_common(8))
    return fs
if __name__=='__main__':
    models=[body(),milk()]
    tex=np.asarray(Image.open('tmp/ink.jpg').convert('L'),float)
    uv=np.vstack(list(map(mapping,models)));_,T=geom(models)
    out=Image.new('L',(1800,1530),168)
    for row,name in enumerate(list(clips)+hard):
        fs=scan(models[0],name,10)
        for j in range(5 if row<4 else 1):
            p=fs[2*j] if row<4 else fs[0]
            angle=[0,45,90,131,180][j] if row<4 else [19,76,88,90,90][row-4]
            P=np.vstack([posed(m,p) for m in models])
            pic=draw(P,T,uv,tex,angle,9,(360,306),[166,115,36,188,107][j])
            out.paste(pic,(j*360,row*306) if row<4 else ((row-4)*360,1224))
    out.save('tmp/poses.png')
