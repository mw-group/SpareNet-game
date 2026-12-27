"""Read the finished file, including interpolated positions. 
python3 -B review.py also repeats the checks and prints without Blender."""
from motions import *
from preview import *
from collections import Counter
from maker_sheet import sheet
def bend(f,n,m):
    a=f.rot(n)@rest[n][1]
    b=f.rot(m)@rest[m][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
def turn(f,g,k):
    p=bones[k][0]
    R=f.rot(p).T@f.rot(k) if p else f.rot(k)
    T=g.rot(p).T@g.rot(k) if p else g.rot(k)
    return angle(R.T@T)
def shell_count(m):
    P,idx=np.unique(m['P'],axis=0,return_inverse=True)
    adj=[set() for p in P];edges=Counter()
    for a,b,c in idx[m['F']]:
        for x,y in ((a,b),(b,c),(c,a)):
            adj[x].add(y);adj[y].add(x)
            edges[tuple(sorted((x,y)))]+=1
    assert set(edges.values())=={2}
    roots=set(range(len(P)));count=0
    while roots:
        todo=[roots.pop()];count+=1
        for v in todo:
            new=adj[v]&roots;roots-=new;todo.extend(new)
    return count
def point(f,k,d):return f.pos(k)+f.rot(k)@d
def floor_contact(name,ts,fs,P):
    # Track the same physical bottom vertices during flat contact, the toe
    # vertex in heel lift, and the designed point of support under the toes.
    intervals=({'L':[(0,.205,0),(.579,.638,1),(.638,1.28,0)],
        'R':[(0,.315,0),(.315,.439,1),(.662,.942,1),(1.096,1.157,1),(1.157,1.28,0)]}
      if name==IRON else {'L':[(0,.253,0),(.519,.591,1),(.591,1.2,0)],
        'R':[(0,.324,0),(.324,.49,1),(.737,.818,1),(.818,1.2,0)]})
    d=np.array([Y*travel(name,t) for t in ts])
    slips=[];pivots=[]
    for k,ranges in intervals.items():
        bottom=(body.meshes['body']['P'][:,2]<.0001)&(body.meshes['body']['P'][:,0]*sides[k]>0)
        toe=bottom&(body.meshes['body']['P'][:,1]>.187)
        support=np.array([point(f,'foot'+k,v(0,.19,-.08)) for f in fs])+d
        for start,end,roll in ranges:
            ok=(ts>=start-1e-7)&(ts<=end+1e-7)
            world=P[ok][:,toe if roll else bottom]+d[ok,None,:]
            delta=np.linalg.norm(np.ptp(world[:,:,:2],axis=0),axis=1).max()
            pivot=norm(np.ptp(support[ok,:2],axis=0))
            print(k,start,end,'drift mm',round(delta*1000,3),'toe pivot',round(pivot*1000,3))
            slips.append(delta);pivots.append(pivot)
    return max(slips)*1000,max(pivots)*1000
def inspect(gl,name):
    keys,data=gl.clips[name];assert abs(keys[-1]-DUR[name])<1.e-6
    assert all((k,'rotation') in data for k in bones)
    ts=np.unique(np.round(np.r_[keys,(keys[1:]+keys[:-1])/2,np.arange(0,DUR[name],1/30)],7))
    fs=[gl.pose(name,t) for t in ts]
    P=np.stack([gl.skin(f) for f in fs])
    slip,pivot=floor_contact(name,ts,fs,P)
    bends=[[bend(f,a+k,b+k) for f in fs for k in sides] for a,b in [('leg','shin'),('arm','fore')]]
    floor=P[:,:,2].min()*1000
    weapon_low=min(p[:,2].min() for t,f in zip(ts,fs) for p,m in weapon(name,t,f))*1000
    root=max(norm(f.pos('root')) for f in fs)
    assert root==0 and floor>=-10 and weapon_low>=-10
    assert min(map(min,bends))>=0 and max(map(max,bends))<=150
    assert slip<15
    # Measure local geodesic displacement over sliding 1/30 s windows.
    turns=[]
    for t,f in zip(ts,fs):
        if t+1/30>DUR[name]+1e-7:break
        g=gl.pose(name,t+1/30)
        turns.append(max((turn(f,g,k),k,t) for k in bones))
    peak=max(turns)
    quiet=max(a for a in turns if a[2]+1/30<=HIT[name][0] or a[2]>=HIT[name][1])
    print(name,'peak',peak,quiet,'bends',[(min(a),max(a)) for a in bends])
    print('floor',floor,'prop',weapon_low)
    assert quiet[0]<60.01
    ref=body.clips['ready'][1]
    assert all(np.array_equal(data[k][i],arr[0]) for k,arr in ref.items() for i in (0,-1))
    for k in body.joints:
        if (k,'rotation') not in ref:
            assert np.array_equal(np.array(gl.nodes[gl.ids[k]].get('rotation',[0,0,0,1]),'f'),data[k,'rotation'][0])
    assert all(np.allclose(abs(data[k,'rotation'][0]@data[k,'rotation'][-1]),1,atol=.00001) for k in bones)
    a,b=HOLD[name];f0=gl.pose(name,a)
    upper=[n for n in bones if not n.startswith(('leg','shin','foot','toe'))]
    hold=max(norm(f.pos(n)-f0.pos(n)) for f,t in zip(fs,ts) if a<=t<=b for n in upper)
    print('hold',hold)
    assert hold<1.e-6
    assert all(np.array_equal(data[k,'rotation'][0],np.asarray(source.clips['heavy'][1][k,'rotation'][0])) for k in CLOTH)
    assert all(np.allclose(np.abs(data[k,'rotation']@data[k,'rotation'][ts0]),1,atol=2e-6) for k in ['root'] for ts0 in [0])
    def tip(t,f):
        arg=v(0,.17,.16) if name==IRON else (v(0,1.24,.013) if .48-1e-7<=t<=.7+1e-7 else v(0,.611,.479))
        return f.pos('gripR')+grip(f)@arg+travel(name,t)*Y
    track=np.array([tip(t,f) for t,f in zip(ts,fs)])
    speed,when=max((norm(x-y)/(b-a),(b+a)*.5) for a,b,x,y in zip(ts,ts[1:],track,track[1:]) if b-a>.0001 and not(name==SCALE and (a<.48<=b or a<=.70<b)))
    print('fastest continuous sweep',speed,when)
    assert HIT[name][0]<=when<=HIT[name][1]
    if name==IRON:
        print('iron strike',[(t,tip(t,gl.pose(name,t))) for t in (.56,.62,.68,.9)])
        at=ts.searchsorted(.68)
        hold=max(hold,np.max(np.linalg.norm(track[(ts>=.68)&(ts<=.90)]-track[at],axis=1)))
        print('contact variation',hold)
        print('forward error',np.max(abs(track[(ts>=.56)&(ts<=.68),1]-1.6)))
        assert np.max(abs(track[(ts>=.56)&(ts<=.68),1]-1.6))<.002
    else:
        f=gl.pose(name,.57)
        print('rim',tip(.57,f))
        rim=max(p[:,1].max() for p,m in weapon(name,.57,f))+.50
        print('actual',rim)
        assert abs(rim-2.4)<.005
        print('level',max(abs(grip(f)[2,1]) for f,t in zip(fs,ts) if .86<=t<=.957))
    row=f'| {name} | {len(keys)} | {slip:.2f} | {floor:.2f} | {weapon_low:.0f} | '
    row+=' | '.join(f'{min(x):.1f}–{max(x):.1f}' for x in bends)
    row+=f' | {peak[0]:.1f} | {quiet[0]:.1f} |'
    return row,len(ts),when,hold*1000,pivot

def player(gl):
    # Perspective, looking down from over the right shoulder. Match the 5 m game view.
    strip=Image.new('RGB',(1920,500), (33,42,52))
    for j,n in enumerate(DUR):
        M=camera(-14,12)
        for i,t in enumerate(np.linspace(0,DUR[n],12)):
            items=[]
            for p,m,tex in meshes(gl,n,t,gl.pose(n,t)):
                q=(p-Z*.96)@M
                q[:,:2]*=5/(5-q[:,2:])
                items.append((q@M.T,m,tex))
            im=render(items,0,0,160,250,scale=94,floor=.55,center=0,aa=3)
            strip.paste(im,(i*160,j*250))
    strip.save("tmp/game.png")
def review(gl):
    assert gl.image==body.image and gl.bin[:296316]==body.bin[:296316]
    assert set(gl.meshes)=={'body'} and set(gl.clips)==set(DUR)
    assert all(s['interpolation']=='LINEAR' for a in gl.g['animations'] for s in a['samplers'])
    assert np.array_equal(gl.arr(6)[:28],body.arr(6)) and np.array_equal(gl.arr(6),source.arr(6))
    m=gl.meshes['body']
    num=shell_count(m)
    report=json.load(open('tmp/contact.json'))
    rows=[inspect(gl,n) for n in DUR]
    for n,info in report.items():print(n,'contacts',[(k,len(t)) for k,t in info['contacts'].items()])
    print('body',len(m['F']),texture(gl).shape,num)
    for i,n in enumerate(DUR):
        atlas(n,gl,[(-90,2),(180,4),(-41,10),(0,12)],f'tmp/round-{i}.png',w=239,h=307)
        ts=([.30,.48,.53,.56,.58,.60,.62,.64,.665,.68,.78,.90] if i==0 else [.08,.116,.154,.195,.23,.272,.31,.34,.49,.545,.57,.62])
        atlas(n,gl,[(-90,0),(180,3),(-36,9)],f'tmp/active-{i}.png',w=224,h=289,times=ts)
    player(gl)
    sheet(gl)
    if os.path.isfile('write_notes.py'):
        from write_notes import notes
        notes(gl,rows,report,num)
if __name__=='__main__':review(File('out/sw-own-street.glb'))
