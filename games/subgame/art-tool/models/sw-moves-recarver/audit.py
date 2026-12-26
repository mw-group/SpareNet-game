from bake import *
windows={'chisel':[(42,45)],'cross':[(42,45),(54,57)],'peck':[(28.5,31.5)]}
def examine():
    for name,(ts,fs) in read().items():
        c=clips[name]
        print(name)
        for n,(p,_,_) in bones.items():
            if p:
                r=np.stack([f.rot[p].T@f.rot[n] for f in fs])
                a=np.degrees(np.arccos(np.clip((np.einsum('ijk,ijk->i',r[:-1],r[1:])-1)/2,-1,1)))
                if max(a)>44:print(n,int(max(a)),ts[a.argmax()],end=' | ')
        print()
        if name in windows:
            tip=np.array([f.edge() for f in fs]);v=np.linalg.norm(np.diff(tip,axis=0),axis=1)*30/np.diff(ts)
            for x,y in windows[name]:
                idx=np.where((ts[:-1]>=x-4)&(ts[1:]<=y+4))[0]
                j=idx[v[idx].argmax()]
                print('peak',ts[j],ts[j+1],v[j],tip[j].round(2),tip[j+1].round(2))
                j=np.argmin(abs(ts-y))
                print('at end',tip[j].round(3))
            a,b=c.lock;mask=(ts>=a)&(ts<=b)
            print('lock',np.ptp(tip[mask],axis=0).round(5))
            for t in c.taps:
                f=fs[np.argmin(abs(ts-t))]
                diff=f.pos['gripR']+.25*f.rot['gripR']@Y-f.pos['gripL']-.229*f.rot['gripL']@Y
                print('tap',t,norm(diff),diff.round(3),round(abs(unit(diff)@f.rot['gripL']@down['L']),3))
        if c.cut:
            for k in ('R','L'):
                q=np.array([ms[0].pose(f)[ms[0].labels=='foot'+k] for f in fs])
                a=np.min(q[:,:,2],axis=1)+[ground(c,t) for t in ts]
                touch=ts[a<.008];print('contact',k,round(min(a),4),[(z[0].item(),z[-1].item()) for z in np.split(touch,np.where(np.diff(touch)>.51)[0]+1) if len(z)])
if __name__=='__main__':examine()
