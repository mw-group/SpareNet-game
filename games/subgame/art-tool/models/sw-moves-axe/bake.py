from inspect_pose import *
from copy import deepcopy
from prop import basis
from functools import lru_cache
output='out/sw-moves-axe.glb'
cloth=('cape1','cape2','skirtF','skirtB')
stride=['walk','jog','run','strafeL','strafeR','back','guard-walk']
low=['hips']+[k+s for k in ('leg','shin','foot','toe') for s in sides]
def times(n):
    d=duration[n]
    if n in stride:return walk.clips[n][0].copy()
    if n in loops:return np.unique(np.round(np.r_[0,.001667,np.arange(1,d*30)/30,d-.001667,d],6))
    add={'light1':[.16,.27,.395,.44,.62,.68],'light2':[.18,.26,.42,.7],
     'light3':[.30,.4,.6,.8,.9],'heavy':[.44,.54,.72,.82,1.04,1.08],
     'run-hit':[.26,.406,.425],'roll-hit':[.086,.305,.58],'fall-hit':[.05,.55],
     'kill':[.34,.6,1.05],'backstab':[.55,1],'toss':[.3]}
    a,b=windows.get(n,(.22,.35))
    return np.unique(np.round(np.r_[np.arange(0,d,1/60),d,np.arange(max(0,a-.055),b+.056,1/180),add[n],steps.get(n,(0,0,0))[1:]],6))
def arrayunit(m):
    return m/np.maximum(1e-8,np.linalg.norm(m,axis=-1,keepdims=True))
def poles(n,fs,ts):
    # Round the elbow path on the IK swivel circle, preserving both hand pins.
    for k in sides:
        g,e,u=['grip'+k,'fore'+k,'arm'+k]
        a,b,c=[np.array([f.pos(j) for f in fs]) for j in (u,g,e)]
        axis=arrayunit(b-a)
        def projected(m):return m-axis*(m*axis).sum(1)[:,None]
        p=arrayunit(projected(c-a))
        delta=ts[None,:]-ts[:,None]
        w=np.exp(-.5*(delta/.024)**2)*np.gradient(ts)
        target=arrayunit(projected(w@p))
        fade=np.minimum(1,np.minimum(ts,duration[n]-ts)/.066)
        if n in ('light1','light2'):
            fade*=np.minimum(1,abs(ts-(.68 if n=='light1' else .7))/.05)
        pole=arrayunit(mix(p,target,.84*fade[:,None]))
        for f,d in zip(fs,pole):
            U,V=f.rot(u),f.rot(e)
            _c,_b,ru,rv=ik(f.pos(u),f.pos(g),d,.315,.359,142)
            Xf=f.d['gripR']
            f.move(u,f.pos(u),ru)
            f.move(e,_c,rv)
            f.move('hand'+k,_c+.267*rv[:,0],axes(rv[:,0],-rv[:,1]))
            f.attached('fingers'+k);f.attached(g)
            f.d['gripR']=Xf
def heading(r):return degrees(atan2(r[0,1],r[1,1]))
def dress(n,fs,ts):
    # World-space pendulum directions. The lower cape receives the older
    # motion sample. Deflect the hem forward over the faster knee.
    def history(vals,lag):
        vals=np.array(vals)
        return np.array([np.interp(ts-lag/30,ts,v,period=duration[n] if n in loops else None) for v in vals.T]).T
    chest=np.array([f.pos('back') for f in fs])
    hip=np.array([f.pos('hips') for f in fs])
    rot=np.array([[heading(f.rot('chest')),heading(f.rot('hips'))] for f in fs])
    body=history(rot,2.45);tip=history(rot,3.8)
    pulls=history(chest,3.8)-history(chest,1.65)
    rock=history(hip,3)-history(hip,1)
    run={'run':.64,'jog':.41,'walk':.15,'guard-walk':.23,'back':-.09}.get(n,0)
    def follow(f,k,az,angle,side):
        f.attached(k)
        ob=yaw(az)@pitch(angle)@lean(side)
        f.d[k]=(f.pos(k),ob)
    lifts=[]
    for f in fs:
        local=yaw(-heading(f.rot('hips')))
        demand=[]
        for k in sides:
            x,y,z=local@(f.pos('shin'+k)-f.pos('leg'+k))
            demand.append(max(0,degrees(atan2(y-.055,max(.005,-z))))*sat(1.6-2.55*abs(x)))
        lifts.append((max(demand),))
    swing=history(lifts,2.4)[:,0]
    for i,(t,f) in enumerate(zip(ts,fs)):
        cp,hh=rot[i]
        back=yaw(-cp)@pulls[i];step=yaw(-hh)@rock[i]
        dash=travel(n,t-.06)-travel(n,t-.14)
        air=run+.87*dash
        bias=np.clip(air-back[1],-.23,.98)
        # Deflect in the chest's sagittal plane. Turning the shoulders through
        # a steep bend changes the plane, even at fixed forward inclination.
        chestpitch=degrees(atan2(-f.rot('chest')[2,1],np.hypot(*f.rot('chest')[:2,1])))
        hiptip=degrees(atan2(-f.rot('hips')[2,1],np.hypot(*f.rot('hips')[:2,1])))
        cp=degrees(atan2(-f.rot('chest')[1,0],f.rot('chest')[0,0])) if chestpitch<30 else degrees(atan2(f.rot('chest')[0,2],f.rot('chest')[1,2]))
        delta=(body[i,0]-cp+180)%360-180
        cap=max(13+42*bias,chestpitch+16)
        follow(f,'cape1',cp+np.clip(delta*.25,-9,9),cap,np.clip(-37*back[0],-11,11))
        follow(f,'cape2',cp+np.clip((tip[i,0]-cp+180)%360-180,-31,31),max(15,cap*.62+9+back[2]*17),np.clip(-63*back[0],-17,17))
        # Front panel lifts during deep lunges, rear panel streams through the step.
        front=max(9,lifts[i][0]*.87+7,swing[i]*.74+10)
        follow(f,'skirtF',mix(hh,body[i,1],.57),-front,np.clip(-44*step[0],-12,12))
        follow(f,'skirtB',mix(hh,body[i,1],.72),max(hiptip+14,22+air*37-step[1]*36+step[2]*28),np.clip(-54*step[0],-15,15))
def sampled(n):
    ts=times(n)
    fs=[record(n,t) for t in ts]
    if n not in loops:poles(n,fs,ts)
    dress(n,fs,ts)
    return ts,fs
def template():
    g=deepcopy(walk.g)
    g['meshes']=g['meshes'][:1];g['animations']=[]
    assert g['nodes'][29]['name']=='sword'
    g['nodes'].pop(29)
    def remap(a):return [i-int(i>29) for i in a if i!=29]
    for x in g['nodes']:
        if 'children' in x:x['children']=remap(x['children'])
    g['skins'][0]['joints']=remap(g['skins'][0]['joints'])
    g['scenes'][0]['nodes']=remap(g['scenes'][0]['nodes'])
    g['accessors']=g['accessors'][:7];g['bufferViews']=g['bufferViews'][:8]
    b=g['bufferViews'][-1]
    buf=bytearray(walk.buf[:b['byteOffset']+b['byteLength']])
    g['asset']['generator']='Blender 5.1 / sw-human • Axe'
    return g,buf
def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8')
    s+=b' '*(-len(s)%4)
    buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def bake(emit=None):
    g,buf=template()
    ids={x['name']:i for i,x in enumerate(g['nodes'])}
    def access(a,kind):
        a=np.array(a,dtype='<f4');buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes));buf.extend(a.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    matches={}
    for n in [*blows,*loops,'toss']:
        ts,fs=sampled(n)
        # Taper cloth inertia into an exact boundary at each branch.
        if n not in loops:
            for i,f in enumerate(fs):
                r=smooth((duration[n]-ts[i])/.13)
                if n in ['light2','light3']:
                    l=smooth(ts[i]/.116)
                    start=matches[n]
                else:
                    l=smooth(ts[i]/.1) if n not in ('run-hit','roll-hit','fall-hit') else 1
                    start=None
                for k in cloth:
                    now=quat(f.rot(k))
                    q0=quat(start.rot(k) if start else readycloth[k])
                    f.d[k]=(f.pos(k),orient(slerp(quat(readycloth[k]),slerp(q0,now,l),r)))
            if n=='light1':matches['light2']=fs[list(ts).index(.68)]
            if n=='light2':matches['light3']=fs[list(ts).index(.70)]
        an=dict(name='axe-'+n,channels=[],samplers=[]);g['animations'].append(an)
        source=access(ts,'SCALAR')
        tracks={}
        def channel(b,path,values):
            an['channels'].append(dict(sampler=len(an['samplers']),target=dict(node=ids[b],path=path)))
            an['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
            tracks[b,path]=values
        for k,(p,*_) in bones.items():
            node=g['nodes'][ids[k]];q0=node.get('rotation',[0,0,0,1])
            if n in stride and k in low:
                q=walk.clips[n][1][k,'rotation'].copy()
            elif p is None or k.startswith(('fingers','toe','back','belt','gripL')):
                q=np.tile(q0,(len(fs),1)).astype(float)
            else:
                r1=walk.R[p].T;r2=walk.R[k]
                q=np.array([quat(r1@f.rot(p).T@f.rot(k)@r2) for f in fs])
            if n in loops:
                q[-1]=q[0]
                vel=(q[1]*np.sign(q[1]@q[0])-q[-2]*np.sign(q[-2]@q[0]))*.5
                q[1]=unit(q[0]+vel);q[-2]=unit(q[0]-vel)
            for i in range(1,len(q)):
                if q[i-1]@q[i]<0:q[i]*=-1
            channel(k,'rotation',q)
            if n=='jog' and k=='gripR':
                loc=np.array([walk.R[p].T@f.rot(p).T@(f.pos(k)-f.pos(p)) for f in fs])
                loc[-1]=loc[0];tan=(loc[1]-loc[-2])*.5
                loc[1]=loc[0]+tan;loc[-2]=loc[0]-tan
                channel(k,'translation',loc)
            if k in ('hips','root'):
                loc=np.array([walk.R[p].T@f.pos(k) for f in fs]) if p else np.zeros((len(fs),3))
                if n in stride:loc=walk.clips[n][1][k,'translation'].copy()
                if n in loops:
                    loc[-1]=loc[0];tan=(loc[1]-loc[-2])*.5
                    loc[1]=loc[0]+tan;loc[-2]=loc[0]-tan
                channel(k,'translation',loc)
        if emit:emit(an['name'],ts,tracks)
        print('Baked',n,len(ts),'samples',flush=True)
    pack(g,buf,output)
readycloth={k:f.rot(k) for f in [sampled('ready')[1][0]] for k in cloth}
if __name__=='__main__':bake()
