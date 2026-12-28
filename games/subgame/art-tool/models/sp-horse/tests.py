if 'review' in args:
    # sample all action frames, log nonadjacent triangle intersections
    out=[]; worst=[]
    with open('tmp/crossings.txt','w') as fp:
        for a in g0['animations']:
            name=a['name']
            l=round(bpy.data.actions[name].frame_range[1])
            ts=[round(l*v) for v in [.08,.32,.54,.82]]
            shots=[]
            counts=Counter()
            for f in range(l+1):
                X=deform(name,f)
                if f in ts:
                    i=ts.index(f)
                    shots.append(matte(view(X,[0,48,135,-17][i],[1,8,27,0][i],220,267,6,aa=1,tint=(.88,.13,.12))))
                tree,hits=inter(X)
                if name in ('knead','sad-2','glad','run','walk'):
                    depths=[round(d,2) for a,b,k,tr,d,n,h in contacts(X,hits,tree) if 'hand' in a and d>20]
                    if depths:print('Hand contact estimate (mm)', name,f,max(depths))
                cnt=Counter((F[i][0],F[k][0]) for i,k in hits)
                if hits:print(name,f,cnt,file=fp)
                counts |= cnt
            out.append(np.hstack(shots))
            print(name,sum(counts.values()),counts.most_common(10))
        for i in range(3):srgb_image('moves',np.vstack(out[i*7:i*7+7]),'tmp/moves%d.png'%i)
    pose()
