# Test coverage in texture space at twice atlas resolution.
def overlap(uvs,points,faces):
    counts=np.zeros((2048,2048),np.int32)
    clash=[]
    for i,t in enumerate(np.asarray(uvs)):
        xy=t*2048-.5
        p,d,e=xy[0],xy[1]-xy[0],xy[2]-xy[0]
        det=d[0]*e[1]-e[0]*d[1]
        if abs(det)<1e-9:continue
        x,y=np.ceil(xy.min(0)).astype(int)
        X,Y=np.floor(xy.max(0)).astype(int)+1
        a,b=np.ogrid[y:Y,x:X]
        u=((b-p[0])*e[1]-(a-p[1])*e[0])/det;v=((a-p[1])*d[0]-(b-p[0])*d[1])/det
        mask=(u>1e-6)&(v>1e-6)&(u+v<.999999)
        crop=counts[y:Y,x:X]
        if np.any(crop[mask]):clash.append((int((crop[mask]>0).sum()),np.round(points[faces[i,0]]*1000).astype(int).tolist()))
        crop[mask]+=1
    print('overlap pixels',int((counts>1).sum())/4,len(clash),sorted(clash,reverse=True)[:10])
if __name__=='__main__':
    exec(open("verify.py").read().replace("return len(tris),len(sizes)","overlap(uvs,points,faces)"))
