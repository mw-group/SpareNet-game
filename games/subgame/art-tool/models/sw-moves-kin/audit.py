from export_moves import *
from mathutils.bvhtree import BVHTree
from collections import Counter
from itertools import groupby
def norm(v):return np.linalg.norm(v,axis=-1)
def along(a,b):return (a*b).sum(-1)
def poseworld(f,t,name):
    if name.startswith('fling'):
        j=c.roles.index(name[6:])
        A=np.array([c.stage(s,j)[0] for s in t]);M=np.array([c.stage(s,j)[1] for s in t])
    else:
        n=int(name[0]);r=.75/sin(pi/n)
        angle=np.zeros_like(t);A=np.outer(t*0+1,-r*Y)
        if 'ring' in name:
            back='back' in name
            x=np.clip((t-(.8 if back else .95))/(.55 if back else .65),0,1)
            angle=x*rad(-370 if back else 370)
        if 'close' in name:A-=np.outer(8*np.clip(t-.6,0,.5),Y)
        M=np.array([rot(Z,s) for s in angle])
        A=np.einsum('ijk,ik->ij',M,A)
    return {k:(A+np.einsum('ijk,ik->ij',M,h),M@r) for k,(h,r) in f.items()}
def knot(f,k,marks):
    h,r=f['knot'+k]
    return np.concatenate([h[:,None],marks[k]@r.transpose(0,2,1)+h[:,None]],axis=1)
def error(a,b):
    return norm(a-b).max()*1000
def sliptest(t,p,r,k):
    # Entire sole must be horizontal for a planted foot.
    shoe=p[:,None]+c.sole[k]@r.transpose(0,2,1)
    land=np.max(abs(shoe[:,:,2]),axis=1)<.00025
    drift=0;where=0
    for val,grp in groupby(range(len(t)),lambda i:land[i]):
        if not val:continue
        ids=list(grp)
        if len(ids)<2:continue
        d=error(shoe[ids],shoe[ids[0]])
        if d>drift:drift=d;where=t[ids[0]]
    return drift,where
def charge_offsets(f,t,n):
    """Check game-side stance steering when the whole circle translates rigidly."""
    slots=[('L',.60,.6+1.25/30,.6),('R',23/30,.85,24.25/30),('L',28/30,30.5/30,29.25/30)]
    worst=0
    for k,a,b,origin in slots:
        p,r=f['foot'+k]
        sel=(t>=a-1e-7)&(t<=b+1e-7)
        pts=p[sel,None]+c.sole[k]@r[sel].transpose(0,2,1)
        for i in range(n):
            Q=rot(Z,i*2*pi/n)
            local=-Q[:,1];forward=-Y
            placed=pts@Q.T+8*(t[sel,None,None]-.6)*forward
            placed+=8*(t[sel,None,None]-origin)*(local-forward)
            worst=max(worst,error(placed,placed[0]))
    return worst

def diagnostics(ms):
    sim=Game()
    marks={}
    parts={m.name:m for m in ms};body=parts['body']
    for k in sides:
        m=parts['knot'+k]
        v=np.unique([p for p,w in zip(m.v,m.w) if w.get(m.name)==1],axis=0)-bones[m.name][1]
        assert len(v)==8
        order=np.argsort((np.arctan2(v@radial(sides[k]),v@Z)+pi+.19)%(2*pi))
        marks[k]=v[order]
    def mask(prefix):return np.array([sum(v for j,v in w.items() if j.startswith(prefix)) for w in body.w])
    limb=mask(('arm','fore','leg','shin','foot'))
    T=np.array(body.f)
    trunk=T[(limb[T]<.55).all(1)]
    arm=T[(mask(('arm','fore'))[T]>.68).all(1)]
    leg=T[(mask(('leg','shin','foot'))[T]>.68).all(1)]
    def tree(v,tris):
        return BVHTree.FromPolygons(v.tolist(),tris,all_triangles=True)
    tr,aa,ll=[g.tolist() for g in (trunk,arm,leg)]
    reports={};loops=[];tot=0
    for name,L in c.clips.items():
        n=6 if name.startswith('fling') else int(name[0])
        act=name.split('-')[1]
        t=np.linspace(0,L,round(L*240)+1);tot+=len(t)
        f=sim.at(name,t)
        w=poseworld(f,t,name)
        assert abs(f['root'][0]).max()<1e-6
        report=reports[name]={}
        m=0;when=0
        for k in sides:
            slip,s=sliptest(t,*w['foot'+k],k)
            if slip>m:m=slip;when=s
        report['slip']=m
        if act=='close':report['steered']=charge_offsets(f,t,n)
        seam=0
        if 'fling' in name:
            j=c.roles.index(act)
            if j<2:
                other='fling-'+c.roles[j+1]
                v=poseworld(sim.at(other,t),t,other)
                seam=error(knot(w,'L',marks),knot(v,'R',marks))
        else:
            other=name
            if act=='count2':other=name[:-1]+str((int(name[-1])+1)%n)
            if act=='relink':other=f'{n}-relink'
            for k,s in sides.items():
                if name.endswith('-'+k):continue
                a=knot(w,k,marks)
                b=knot(w if other==name else poseworld(sim.at(other,t),t,other),'L' if k=='R' else 'R',marks)
                # For the charge, compare points in the translating ring frame.
                if act=='close':
                    a+=8*np.clip(t-.6,0,.5)[:,None,None]*Y
                    b+=8*np.clip(t-.6,0,.5)[:,None,None]*Y
                limit=.147 if act=='die' else L
                seam=max(seam,error(a[t<=limit],b[t<=limit]@rot(Z,2*s*pi/n).T))
            if name.endswith(('-L','-R')):
                k=name[-1];cmp=sim.at(other,t)
                seam=max(seam,error(knot(f,k,marks)[t>=1.2],knot(cmp,k,marks)[t>=1.2]))
        report['seam']=seam
        floor=1;which='';contact=Counter();vs={}
        for j,m in parts.items():
            sk=deform(m,f)
            if j in ('body','knotL','knotR','headA'):vs[j]=sk
            z=sk[:,:,2]
            if z.min()<floor:floor=z.min();which=(j,round(float(t[z.min(1).argmin()]),3))
        report['floor']=floor*1000
        crossings=[]
        for i in range(0,len(t),8):
            v=vs['body'][i]
            b=tree(v,tr)
            a=tree(v,aa)
            l=tree(v,ll)
            for part,o in [('arm',a),('leg',l)]:
                if b.overlap(o):
                    crossings.append(i)
                    contact[part]+=1
            if a.overlap(l):contact['arm-leg']+=1
            for k in ('knotL','knotR'):
                kn=tree(vs[k][i],parts[k].f)
                if kn.overlap(b):contact[k]+=1;crossings.append(i)
                if kn.overlap(l):contact[k+'-leg']+=1
        report['cross']=len(set(crossings))
        report['contacts']=dict(contact)
        # rotations and extension of the actual articulated chains
        report['bend']=[];report['stretch']=[]
        report['turn']=0;report['clear']=1000;report['knee']=1000
        for a,b,z in [('arm','fore','knot'),('leg','shin','foot')]:
            angles=[];ext=[]
            for k,s in sides.items():
                A,B,C=[f[j+k][0] for j in (a,b,z)]
                p,q=B-A,C-B
                ang=np.degrees(np.arccos(np.clip(along(p,q)/norm(p)/norm(q),-1,1)))
                angles.append(ang)
                u=(C-A)/norm(C-A)[:,None]
                hinge=p-along(p,u)[:,None]*u
                report['clear']=min(report['clear'],float(norm(hinge).min())*1000)
                pole=hinge/norm(hinge)[:,None]
                turns=np.degrees(np.arccos(np.clip(along(pole[1:],pole[:-1]),-1,1)))
                report['turn']=max(report['turn'],float(turns.max()))
                if a=='leg':
                    q=-Y-.65*f[z+k][1][:,:,1]
                    if act=='die':
                        l=np.array([c.fade(x,1.841,2.242) for x in t])
                        q=q*(1-l)[:,None]+Z*l[:,None]
                    report['knee']=min(report['knee'],float(along(hinge,q/norm(q)[:,None]).min())*1000)
                ext.append((norm(p)+norm(C-B))/(norm(bones[a+k][2]-bones[a+k][1])+norm(bones[b+k][2]-bones[b+k][1])))
            report['bend'].append([float(np.min(angles)),float(np.max(angles))])
            report['stretch'].append((round(float(np.max(ext)),3),round(float(t[np.unravel_index(np.argmax(ext),(2,len(t)))[1]]),3)))
        if act in ('ring','ringback','close','count2','lead','killed'):
            ts=np.linspace(0,L,round(L*240)+1)
            wf=poseworld(sim.at(name,ts),ts,name)
            joint='knotR' if act=='lead' else 'chest' if act=='killed' else 'knotL'
            speed=norm(np.diff(wf[joint][0],axis=0))*240
            report['peak']=round(float((speed.argmax()+.5)/240),4),round(float(speed.max()),2)
        if act in ['open','ring','close','count2','hurt','relink','killed','lead','link','hold']:
            err=max(max(error(h[-1],h[0]),error(r[-1],r[0])) for h,r in f.values())
            report['loop']=err;loops.append(err)
            ts,channels=sim.keys[name]
            report['tangent']=max(float(np.max(abs((v[1]-v[0])/(ts[1]-ts[0])-(v[-1]-v[-2])/(ts[-1]-ts[-2])))) for v in channels.values())
        if act=='count2':
            wait=(t>=2.1)&(t<=3)
            report['wait']=max(error(h[wait],h[wait][0]) for data in f.values() for h in data)
        if act in ('ringback','killed','rise'):
            ref=sim.at(str(n)+('-ring' if act=='ringback' else '-open'),[1.65 if act=='ringback' else 0])
            report['cut']=max(error(f[j][i][0],ref[j][i][0]) for j in bones for i in (0,1))
        report['samples']=len(t)
        print(name,'seam',round(seam,3),'slip',round(report['slip'],2),round(when,3),'floor',round(floor*1000,1),which,
            'peak',report.get('peak','-'),'extension',report['stretch'],dict(contact),
            'cross',([round(float(t[i]),3) for i in sorted(set(crossings))][:4]),flush=True)
    print('loop',max(loops),'samples',tot,flush=True)
    json.dump(reports,open('tmp/checks.json','w'),indent=2)
    return reports
