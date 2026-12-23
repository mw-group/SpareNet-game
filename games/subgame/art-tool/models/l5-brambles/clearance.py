from measure import *
def section(file,z,axis=2,output=0):
 v,f,*_=glb(file)
 a=v[f].reshape(-1,3);b=np.roll(v[f],1,axis=1).reshape(-1,3)
 ok=(a[:,axis]<z)&(b[:,axis]>=z)
 p=a[ok];r=b[ok]
 return (p+(r-p)*((z-p[:,axis])/(r[:,axis]-p[:,axis]))[:,None])[:,output]
if __name__=='__main__':
 for z in np.arange(0,6.7,.25):
    row=[]
    for file in ['refs/m5-root-a.glb','out/m5-root-a.glb','out/m5-root-a-far.glb']:
        try:
            q=section(file,z)
            row.append([q[q<0].max(),q[q>0].min()])
        except (FileNotFoundError,ValueError):pass
    print(round(z,2),np.round(np.array(row).flatten(),2))
 for x in np.arange(-3.5,3.75,.5):
    a=[]
    for file in ['refs/m5-root-a.glb','out/m5-root-a.glb']:
        q=section(file,x,0,2)
        a.append([q.min(),q.max()])
    print(x,np.round(np.ravel(a),2))
