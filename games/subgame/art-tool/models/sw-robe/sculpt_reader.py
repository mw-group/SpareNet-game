"""Make the reader. Use node blender.mjs make.py [check | test | motion | sheet]."""
import os,sys
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
sys.dont_write_bytecode=True
def sourcepart(path,first=None,last=None):
    txt=open('refs/'+path+'.py').read()
    if first:txt=txt[txt.index(first):]
    if last:txt=txt[:txt.index(last)]
    exec(compile(txt,'refs/'+path+'.py','exec'),globals())
sourcepart('make',None,'from rig import')
sourcepart('make','args=sys.argv','def tube')
sourcepart('bind',None,'g,source=')
sourcepart('audit',None,'def library')
X,Y,Z=np.eye(3)
sides={'R':1,'L':-1}
smooth=lambda x:clamp(x)**2*(3-2*clamp(x))
unit=lambda p:p/np.linalg.norm(p)
ref,source=readgl('refs/sw-hero.glb')
nodes=ref['nodes']
skin=ref['skins'][0]
allbones=[nodes[i]['name'] for i in skin['joints']]
ids={n['name']:i for i,n in enumerate(nodes)}
world=worldmat(ref)
ibm=fetch(ref,source,skin['inverseBindMatrices'])
home={k:world[ids[k]][:3,3]@GL for k in allbones}
bones={name:(None,home[name],home[to+k]) for k in sides for frm,to in [('arm','fore'),('fore','hand'),('hand','grip')] for name in [frm+k]}
sourcepart('sculpt','def limb','def sleeve')
def original():
    global old
    old={}
    view=ref['bufferViews'][ref['images'][0]['bufferView']]
    start=view['byteOffset']
    open('tmp/original.jpg','wb').write(source[start:start+view['byteLength']])
    for i,s in enumerate(('head','body','arms','legs')):
        q=ref['meshes'][i]['primitives'][0]
        d={name:fetch(ref,source,ac) for name,ac in q['attributes'].items()}
        n=old[s]=Model('source-'+s)
        n.p=(d['POSITION']@GL)*1000
        n.w=[{allbones[j]:float(w) for j,w in zip(js,ws) if w>0} for js,ws in zip(d['JOINTS_0'],d['WEIGHTS_0'])]
        n.f=fetch(ref,source,q['indices']).reshape(-1,3).tolist()
        n.group=[s]*len(n.f)
        n.uv=d['TEXCOORD_0'][n.f]*[1024,-1024]+[0,1024]
        n.tex=n.uv/1024
original()
def clipsamples():
    parents={c:i for i,nd in enumerate(nodes) for c in nd.get('children',[])}
    clips={}
    for clip in ref['animations']:
        if clip['name'] not in ('ready','run','roll','heavy','climb','sit-down','idle'):continue
        samples=clip['samplers']
        ts=np.linspace(0,clip['samplers'] and ref['accessors'][samples[0]['input']]['max'][0],int(round(ref['accessors'][samples[0]['input']]['max'][0]*60))+1)
        local=[np.repeat(trs(n)[None,:,:],len(ts),axis=0) for n in nodes]
        for ch in clip['channels']:
            smp=samples[ch['sampler']];tg=ch['target'];mat=local[tg['node']]
            times=fetch(ref,source,smp['input'])[:,0];vs=fetch(ref,source,smp['output'])
            assert smp.get('interpolation','LINEAR')=='LINEAR'
            if tg['path']=='translation':
                mat[:,:3,3]=np.stack([np.interp(ts,times,a) for a in vs.T],1)
            else:
                assert tg['path']=='rotation'
                qs=[Quaternion((w,x,y,z)) for x,y,z,w in vs]
                for j,t in enumerate(ts):
                    i=min(len(qs)-2,max(0,np.searchsorted(times,t)-1))
                    mat[j,:3,:3]=np.array(qs[i].slerp(qs[i+1],clamp((t-times[i])/(times[i+1]-times[i]))).to_matrix())
        def rec(i):return rec(parents[i])@local[i] if i in parents else local[i]
        clips[clip['name']]=ts*30,{b:rec(ids[b])@ibm[i].reshape(4,4).T for i,b in enumerate(allbones)}
    return clips
clips=clipsamples()
def coords(name,t=0):
    ts,trans=clips[name];i=abs(ts-t).argmin()
    return {k:trans[k][i] for k in allbones}
def inspect():
    for k in ('armR','foreR','handR','gripR','armL','foreL','handL','gripL'):print(k,home[k]*1000)
    for k,m in old.items():
        print(k,np.min(m.p,axis=0),np.max(m.p,axis=0))
        for q in [0,1,11,12,29,48,140,179,191,212,280,350,499]:
            if q>=len(m.p):continue
            print(q,np.round(m.p[q],2),m.w[q],np.round(m.tex[np.array(m.f)==q]*1024,2)[0])
    for name,(ts,tr) in clips.items():
        print(name,'leg,shin,leg,shin,skirtF,skirtB,cape1,cape2 per hips')
        for j in range(0,len(ts),max(1,len(ts)//9)):
            def angle(k):
                r=GL.T@tr['hips'][j,:3,:3].T@tr[k][j,:3,:3]@GL
                return round(np.degrees(np.arctan2(-r[1,2],r[2,2])))
            print(round(ts[j],1),*(angle(k) for k in ('legL','shinL','legR','shinR','skirtF','skirtB','cape1','cape2')))
    quit()
if 'inspect' in args:inspect()
models={s:Model('robe-'+s) for s in old}
run('cut.py')
models={k:m for k,m in models.items() if len(m.f)}
for m in models.values():m.make()
# Set both sleeve insets below the hero's old sleeve hems, retaining
# the original cloth normals for painting. These two rings are hidden.
for side,base in [(1,0),(-1,216)]:
    for row in (0,1):
        for pos,amount in enumerate((1.5,2.25,1.5),2):
            idx=base+12*row+pos
            arms=models['arms']
            arms.p[idx]-=v(.642788*side,0,.766044)*amount
            arms.obj.data.vertices[idx].co=arms.p[idx]@MIR*.001
sourcepart('checks',None,'def distances')
run('testfit.py')
if 'check' not in args:
    run('wash.py')
    run('bind.py')
    run('plate.py')
    if not args or 'sheet' in args:
        with open('out/notes.md','w') as output_file:output_file.write(open('notes.md.in').read())
    if 'verify' in args:run('verify.py')
