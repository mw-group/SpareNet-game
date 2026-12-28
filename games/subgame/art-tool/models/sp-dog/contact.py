"""Sample local support regions on each limb, and add constraints for close approaches in motion."""
import numpy as np
def constraints(pos,parts,rest):
    patches={}
    def patch(name,part,point,radius):
        pick=np.array([bool(t & set(part)) for t in parts])
        pick &= (np.sum((rest-point)**2,axis=1)<radius*radius)
        ids=np.where(pick)[0]
        if len(ids):patches[name]=(ids,pos[:,ids].mean(1))
    for s in (-1,1):
        q=str(s)
        patch('paw'+q,['arm','thumb'],[s*421,-52,283],88)
        patch('palm'+q,['arm','thumb'],[s*370,-55,346],79)
        patch('elbow'+q,['arm'],[s*290,-15,430],82)
        patch('heel'+q,['foot','ankle'],[s*118,10,55],129)
        patch('toes'+q,['foot','ankle'],[s*128,-146,55],121)
        patch('sock'+q,['leg'],[s*112,0,143],113)
        patch('belly'+q,['body'],[s*110,-65,352],155)
        patch('cheek'+q,['face','nape'],[s*185,-101,808],184)
    patch('ear',['flop'],[-360,-192,852],169)
    patch('chin',['face','mouth'],[0,-267,768],130)
    patch('bib',['scarf','leather'],[0,-151,603],227)
    patch('back',['streamer'],[-82,208,510],127)
    for i,pt in enumerate([(44,256,318),(100,390,360),(148,454,450)]):
        patch('tail'+str(i),['tail'],pt,127)
    normals=[];frames=[];one=[];two=[];aim=[]
    def apart(a,b,slack=10):
        if a not in patches or b not in patches:return
        i,pi=patches[a];j,pj=patches[b]
        d=pj-pi; h=np.linalg.norm(d,axis=1)
        mask=np.where(h<313)[0]
        if not len(mask):return
        n=d[mask]/(h[mask,None]+1e-5)
        left=pos[mask][:,i];right=pos[mask][:,j]
        da=np.einsum('fkc,fc->fk',left,n)
        db=np.einsum('fkc,fc->fk',right,n)
        A=np.argsort(-da,axis=1)[:,:7]
        B=np.argsort(db,axis=1)[:,:7]
        ua,ub=np.indices(A.shape)
        a1=i[A];b1=j[B]
        delta=db[ua,B]-da[ua,A]
        hit=delta<-slack
        if np.any(hit):
            frames.extend(mask[ua[hit]])
            normals.extend(n[ua[hit]])
            one.extend(a1[hit]);two.extend(b1[hit]);aim.extend(-slack-delta[hit])
    for s in ('1','-1'):
        for link in ('paw','palm','elbow'):
            for other in ('chin','cheek'+s,'ear','bib','back','heel'+s,'toes'+s,'sock'+s,'tail1','tail2','belly'+s):
                apart(link+s,other,14 if other!='ear' else 11)
        for link in ('heel','sock'):
            for other in ('tail0','tail1','tail2'):
                apart(link+s,other,9)
        apart('toes'+s,'chin',16)
    apart('heel1','heel-1');apart('sock1','sock-1')
    apart('paw1','paw-1',16)
    return np.array(frames),np.array(normals),np.array(one),np.array(two),np.array(aim)
