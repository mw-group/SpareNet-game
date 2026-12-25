from inspectpose import *
def plants(n):
    for side in sides:
        k='foot'+side
        pp=[]
        for t in np.r_[np.arange(0,lengths[n],.25),lengths[n]]:
            f=pose(n,t);b=body(f)
            m=gl.meshes[0]
            ids=(m['W'][:,list(bones).index(k)]+m['W'][:,list(bones).index('toe'+side)]>.9)
            bb=b[ids]
            z=min(bb[:,2])
            xyz=f.pos(k)+game(n,t)
            if z<.015:pp.append((float(t),xyz,bb+game(n,t),z))
        print(n,k)
        i=0
        while i<len(pp):
            j=i
            while j<len(pp)-1 and pp[j+1][0]-pp[j][0]<=.251:j+=1
            z=np.array([w[2] for w in pp[i:j+1]])
            print(' ',pp[i][0],pp[j][0],'ankle',np.round((pp[j][1]-pp[i][1])*1000).astype(int),'best',round(1000*np.min(np.linalg.norm(np.ptp(z,axis=0),axis=1))),'low',np.round([pp[i][3],pp[j][3]],3))
            i=j+1
for n in sys.argv[1:]:plants(n)
