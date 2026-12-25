from motion import *
gl=loadfile()
import validate as val
def tests(n,ts,fs,verbose=False):
    for f in fs:
        for j in cloth:f.attached(j)
    piv=ref.ready(0);print('\n',n)
    for k in ['legR','legL','armR','armL']:
        errs=[(round(f.errors[k]*1000),float(t)) for t,f in zip(ts,fs) if k in f.errors and f.errors[k]>.0001]
        if errs:print(k,max(errs),errs if verbose else (min(errs,key=lambda x:x[1]),errs[-1]))
    for i,(a,b) in enumerate(zip(fs,fs[1:])):
        deg,j=val.maxturn(a,b)
        if deg>40:print('turn',ts[i],round(deg),j)
    for i in [0,-1]:
        mx=max((round(angle(fs[i].rot(k).T@piv.rot(k)),3),k) for k in piv.d)
        print('end',mx,round(max(norm(fs[i].pos(k)-piv.pos(k)) for k in piv.d),4))
    for f in fs:
        for j in cloth:f.attached(j)
    body=np.array([points(gl.meshes[0],f) for f in fs])
    sword=np.array([points(gl.meshes[1],f) for f in fs])
    for label,b in [('body',body),('sword',sword)]:
        z=b[:,:,2].min(1)
        print(label,'z min',round(z.min(),4),'at',ts[z.argmin()],'max',round(z.max(),4),[(float(t),round(x*1000)) for t,x in zip(ts,z) if x<-.008][:14])
    if verbose:
        for t,f,b in zip(ts,fs,body):
            print('%5.1f'%t,*(np.round(f.pos(j)*1000).astype(int) for j in ['shinR','footR','shinL','footL','gripR','gripL']),round(b[:,2].min()*1000))
if __name__=='__main__':
    gl=loadfile()
    for n in (sys.argv[1:] or lengths):
        if n.replace('-','_') not in globals():continue
        ts=np.r_[np.arange(0,lengths[n]),lengths[n]]
        tests(n,ts,[pose(n,t) for t in ts],len(sys.argv)>1)
