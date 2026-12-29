def sweep():
    # Upper-arm circular end, including the closure on the shared sleeve mesh
    ends=[]
    for k,(ob,v,j,w) in enumerate(arms):
        z=(ibm[[2,20][k]]@v.T)[1]
        print('upper range',z.min(),z.max(),np.percentile(z,3))
        ends.append(z<z.min()+.035)
    sw,sh=256,144
    scn.cycles.samples=1
    a=[]
    for name,n in animations.items():
        maxocc=0;fail=[];sample=[]
        for f in range(n+1):
            skin=animate(name,f)
            for q,idx in zip(skin,ends):
                h=q[idx]
                if np.any((abs(h[:,0])<-h[:,1]*1.134)&(abs(h[:,2])<-h[:,1]*.639)):fail.append(f)
            if f%max(1,round(n/9))==0 or f==n or "allframes" in argv:
                pix=firstperson(sw,sh)
                maxocc=max(maxocc,pix[:,:,3].mean())
                if (name=="draw" and f==0) or (name=="away" and f==n):assert pix[:,:,3].max()==0
                if name=="idle":assert pix[sh//2,sw//2,3]==0
                assert maxocc<1/3
                sample.append(comp(pix,[173,166,153]))
        print(name,'%.2f'%maxocc,'cuts',fail,flush=True)
        assert not fail,(name,fail)
        a.append(np.hstack([sample[i] for i in np.rint(np.linspace(0,len(sample)-1,7)).astype(int)]))
    saveimage('tmp/sweep.jpg',np.vstack(a))
sweep()
