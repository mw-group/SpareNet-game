from lab import *
def checkall(what=None):
 a,b,c=allskins()
 for name,N in lengths.items():
    err=Counter();peak={};own=Counter();cross=Counter();zmin=[];clash=[]; pairs=Counter()
    for t in range(N):
        f=evaluate(name,t)
        for n,v in f.errors.items():
            if v:
                err[n]+=1;peak[n]=max(peak.get(n,0),v)
        p=f.skin(a);zmin.append(p[:,2].min())
        h=hits(p,a.f);pairs.update(h)
        own.update((str(a.zone[i]),str(a.zone[j])) for i,j in h)
        for o in [b,c]:
            cross.update((o.name,str(a.zone[i])) for i,j in hits(p,a.f,f.skin(o),o.f))
        if h:clash.append(t)
    print(name,err,peak,own,cross,'zmin',round(min(zmin),1),'clash',clash)
    for (i,j),cnt in pairs.most_common(12):print(i,j,cnt,describe(a,i),describe(a,j),a.p[a.f[i]].mean(0).round().astype(int),a.p[a.f[j]].mean(0).round().astype(int))
if __name__=='__main__':checkall()
