import numpy as np
import form
from PIL import Image,ImageDraw
def report(m):
    v=m.v*1000
    pts=v[m.indices()]
    def det(uv):
        d=uv[:,1:]-uv[:,0:1]
        return d[:,0,0]*d[:,1,1]-d[:,0,1]*d[:,1,0]
    u=m.uv()*512
    stats={}
    cross=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
    ns=cross/np.linalg.norm(cross,axis=1)[:,None]
    for i,(title,f) in enumerate(m.faces):
        a,b,c=[k[0] for k in f]
        if title not in stats:stats[title]=[]
        stats[title].append(det(u)[i])
    for title,q in stats.items():
        print(title,'faces',len(q),'UV signs',(np.array(q)>0).sum(),(np.array(q)<0).sum(),'min',round(float(min(abs(np.array(q)))),2))
    print('total painted area',abs(det(u)).sum()/512**2*.5)
    img=Image.new('RGB',(1024,1024),'#222222');d=ImageDraw.Draw(img)
    for i,tri in enumerate(u): d.polygon([tuple(t*2) for t in tri],fill=('#777766' if det(u)[i]>0 else '#556677'),outline='#ffddcc')
    img.save('tmp/'+m.name+'-uv.png')
    e={}
    for i,(title,f) in enumerate(m.faces):
        for a,b in zip(f,f[1:]+f[:1]):
            k=tuple(sorted((a[0],b[0])))
            if k in e:
                j=e[k]; dot=ns[i]@ns[j]
                if dot<-.12:print('sharp',round(float(dot),2),i,j,title,m.faces[j][0],k,pts[i].mean(axis=0).round(1),ns[i].round(1),ns[j].round(1))
            else:e[k]=i
if __name__=='__main__':
    for m in [form.needle(),form.axe()]:report(m)
