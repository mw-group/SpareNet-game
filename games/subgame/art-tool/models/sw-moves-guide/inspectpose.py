from motion import *
from render import *
from collections import Counter
def parts(m):
    lab=[None]*len(m.f);a=0
    for name,tx,f in m.parts:
        for tri in f:
            labels=list(m.labels[tri]);dom=Counter(labels).most_common(1)[0][0]
            if name=='body':
                for tag,group in dict(robe=['hips','shoulder','chest','spine'],face=['head','neck','smile','jaw','brow','lid'],sleeve=['arm','fore','sleeve'],hands=['hand','index','thumb','fingers'],feet=['foot','shin'],skirt=['skirt'],sash=['sash']).items():
                    if any(dom.startswith(c) for c in group):
                        lab[a]=tag;break
            else:lab[a]=name
            a+=1
    return np.array(lab)
class Check:
    def __init__(self,m):
        self.m=m;lab=self.lab=parts(m)
        self.id=np.where(~np.isin(lab,['cord','eyes']))[0]
        self.src=self.m.f[self.id]
        self.data={};self.ext=[];self.limits=[]
    def add(self,p,t):
        if isinstance(p,Pose):p=self.m.skin(p)
        x=self.id[self.m.pairs(p,self.src)]
        i,j=x.T
        mask=~((self.lab[i]=='hair')&(self.lab[j]=='hair'))
        for i,j in x[mask]:
            a,b=self.lab[[i,j]]
            key=a+'-'+b
            rows=self.data.setdefault(key,[])
            rows.append((round(float(t),3),int(i),int(j),p[self.m.f[[i,j]]].mean((0,1)).round().astype(int).tolist()))
        self.ext.append(min(p[:,2]))
        self.limits.append([np.linalg.norm(p[self.m.labels=='foot'+k][(self.m.p[self.m.labels=='foot'+k,2]).argmin()]) for k in sides])
    def report(self,name):
        print(name,'min',round(float(min(self.ext)),3),'toe',np.max(self.limits,0).round(1),'mm',flush=True)
        for k,l in self.data.items():print(k,len(l),l[0],l[len(l)//2],l[-1],flush=True)
        json.dump(self.data,open('tmp/hits-'+name+'.json','w'))
if __name__=='__main__':
    m=Model()
    for n in sys.argv[1:] or durations:
        a=Check(m)
        for t in np.arange(0,durations[n]+.001,float(os.getenv('BY','.133333333333'))):
            p=key(n,t);a.add(p,t)
        a.report(n)
