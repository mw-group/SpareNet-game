import numpy as np,json,math
def arrays(o,idx):
    m=o.data;m.calc_loop_triangles()
    v=np.array([v.co[:] for v in m.vertices],np.float32)
    normals=np.array([v.vector[:] for v in m.corner_normals],np.float32)
    faces=np.array([t.vertices[:] for t in m.loop_triangles])
    loops=np.array([t.loops[:] for t in m.loop_triangles])
    return v,faces,loops,normals[loops]
def highdata(pieces):
    hi=[]
    for i,o in enumerate(pieces):
        v,f,l,n=arrays(o,i)
        k=i if i<14 else 2+(i-14)//2
        hi.append(np.c_[np.full(len(f),k),v[f].reshape(-1,9),n.reshape(-1,9)])
    np.vstack(hi).astype('f').tofile('tmp/hi.bin')
def game(pieces):
    charts=[];data=[]
    for i,o in enumerate(pieces):
        v,f,l,n=arrays(o,i)
        t=v[f];fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
        axis=np.abs(fn).argmax(1)
        face=axis*2+(fn[np.arange(len(f)),axis]<0)
        adj=[[] for _ in f];edges={}
        for j,tri in enumerate(f):
            for a,b in zip(tri,np.roll(tri,1)):
                j2=edges.get((b,a))
                if j2 is not None and face[j2]==face[j]:adj[j].append(j2);adj[j2].append(j)
                edges[a,b]=j
        done=set()
        for j in range(len(f)):
            if j in done:continue
            island=[j];done.add(j)
            for k in island:
                for j2 in adj[k]:
                    if j2 not in done:island.append(j2);done.add(j2)
            d=axis[j];axes=[(d+1)%3,(d+2)%3]
            if face[j]%2:axes.reverse()
            coords=t[island][:,:,axes].copy()
            coords-=coords.min((0,1));size=coords.max((0,1))
            scale=1.0
            if i in (2,3,4,6,7,8):scale=1.14
            if i==13:scale=.82
            if i in (2,3) and ((face[j]==0 and i==2) or (face[j]==1 and i==3)):scale=.68
            charts.append((size*scale,coords*scale,i,island))
        data.append([v,f,l,n,np.zeros((*f.shape,2),np.float32),np.zeros(len(f),int)])
    charts.sort(key=lambda x:-max(x[0]))
    print('charts',len(charts),'size',sum(np.prod(a[0]) for a in charts),flush=True)
    def pack(density):
        skyline=np.zeros(4096,dtype=int)
        for id,(size,coords,i,island) in enumerate(charts):
            w,h=np.ceil(size*density).astype(int)+19
            best=(5000,0,0,0,0)
            for rot in range(2):
                # candidate positions along the skyline
                x=np.r_[0,np.flatnonzero(np.diff(skyline))+1,4096-w]
                x=x[x<=4096-w]
                if len(x):
                    yy=np.array([skyline[a:a+w].max() for a in x])
                    k=yy.argmin();best=min(best,(yy[k]+h,x[k],rot,w,h))
                w,h=h,w
            top,x,rot,w,h=best
            if top>4096:return False
            skyline[x:x+w]=top
            uv=coords*density
            if rot:uv=np.stack([w-19-uv[:,:,1],uv[:,:,0]],axis=-1)
            data[i][4][island]=uv+[x+9.5,top-h+9.5];data[i][5][island]=id
        return True
    density=13.5
    while not pack(density):density-=.25
    print('density',density,flush=True)
    out=[];info=[]
    for i,o in enumerate(pieces):
        v,f,l,n,uv,ci=data[i]
        # nonplanar and bevel faces may have different charts inside a polygon, use explicit triangles in output
        out.append(np.c_[np.full(len(f),i),v[f].reshape(-1,9),n.reshape(-1,9),uv.reshape(-1,6),ci,f])
        info.append([o.name,o['joint'],o['mat']])
    np.vstack(out).astype('f').tofile('tmp/low.bin')
    json.dump(info,open('tmp/names.json','w'))
