# Ease the weights over the high-flexion areas. Solve for a blend which
# preserves nearby edge directions in the most compressed poses.
def at(key,frames):return poses[key][frames]
def fit():
 M=np.concatenate([at(k,fs) for k,fs in [
 ('run',[0,5,10]),('idle',[3,11,57]),('dodge',[7,10]),('knead',[6,20]),('up',[16]),('up-front',[18]),('sad',[42]),('aim',[0]),('throw',[5,9,14]),('hit',[6,9]),('glad',[0,7,11]),('walk',[3,14]),('slide',[14]),('fall-front',[19]),('dizzy',[5]),('carry',[28])]])
 # Smooth transitions onto the chest and the pelvis
 G=mark('torso foot paw scarf tail saddle')|(mark('skull')&(xyz[:,2]<.771))
 relax(wt,.53*G,4)
 for sg in [-1,1]:
  su=side(sg)
  # apply some weight of upper leg to the wide hips, lower leg to the underside
  x,y,z=xyz.T
  def sm(a,b,x):
   t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
  def weight(b,w):
   wt[:]*=(1-w[:,None]);wt[:,bones.index(b)]+=w
  weight('leg1'+su,.21*sm(.34,.22,z)*sm(.13,.19,z)*sm(0,.068,x*sg)*mark('torso'))
  weight('hips',.1*mark('foot')*(sg*x>0))
  weight('arm1'+su,.08*sm(.11,.21,x*sg)*sm(.35,.46,z)*mark('torso'))
  weight('chest',.13*mark('paw'+su)*sm(.33,.264,sg*x))
 limit()
 mask=np.where(G)[0]
 keep=np.argsort(-wt[mask],axis=1)[:,:4]
 base=np.take_along_axis(wt[mask],keep,1)
 avail=base>1e-5
 active=mask[avail.sum(1)>1]
 loop=np.unique(np.sort(np.concatenate((tr[:,[0,1]],tr[:,[1,2]],tr[:,[0,2]])),axis=1),axis=0)
 loop=loop[G[loop].any(1)]
 edge=loop[np.isin(loop,active).any(1)]
 a,b=edge.T
 dist=xyz[a]-xyz[b]
 length=np.linalg.norm(dist,axis=1)
 Q=wt.copy()
 blendmat=(wt@M.transpose(1,0,2,3).reshape(len(bones),-1)).reshape(len(xyz),len(M),4,4)
 R=(blendmat[a,:,:3,:3]+blendmat[b,:,:3,:3])*.5
 # normalized target directions
 dl=normalized(np.einsum('epij,ej->epi',R,dist)).astype('f')
 lens=length[:,None,None].astype('f')
 target=dl*lens
 def points(w):
  A=(w@M.transpose(1,0,2,3).reshape(len(bones),-1)).reshape(len(xyz),len(M),4,4)
  return np.einsum('npij,nj->npi',A[:,:,:3,:],np.c_[xyz,np.ones(len(xyz))]).astype('f')
 p0=points(wt)
 pp=p0.copy()
 J=np.einsum('nkpij,nj->npik',M.transpose(1,0,2,3)[keep,:,:3,:],np.c_[xyz[mask],np.ones(len(mask))])
 J=(J-J[:,:,:,0:1])[:,:,:,1:]*avail[:,None,None,1:]
 J=J.reshape(len(mask),-1,3)
 invj=(np.linalg.inv(J.transpose(0,2,1)@J+np.eye(3)*.016)@J.transpose(0,2,1)).astype('f')
 d=np.zeros_like(base[:,1:])
 spring=np.clip(.028/length,.44,3.0).astype('f')
 den=np.bincount(a,spring,minlength=len(xyz))+np.bincount(b,spring,minlength=len(xyz))
 weight0=(mark('foot')*(xyz[:,2]<.055)*.85+mark('paw')*.15+.13).astype('f')
 def project(d):
  # independent coordinates against largest weight
  return np.maximum(-base[:,1:],d)
 dev=np.zeros_like(d)
 for it in range(52):
  err=pp[a]-pp[b]
  compress=np.maximum(0,.38*lens-(dl*err).sum(2,keepdims=True))
  dd=(.13*(target-err)+compress*dl)*spring[:,None,None]
  out=np.zeros_like(pp)
  np.add.at(out,a,dd);np.add.at(out,b,-dd)
  out+=weight0[:,None,None]*(p0-pp)
  q=(out[mask]/(den[mask]+weight0[mask])[:,None,None]).astype('f')
  step=np.einsum('nki,ni->nk',invj,q.reshape(len(mask),-1))
  dev=.69*dev+1.37*step
  d=project(d+dev)
  w=np.maximum(0,base+np.c_[-d.sum(1),d])
  w/=w.sum(1,keepdims=True)
  d=w[:,1:]-base[:,1:]
  pp[mask]=p0[mask]+np.einsum('nik,nk->ni',J,d).reshape(len(mask),len(M),3)
  if it in [0,10,51]:print('fit',it,round(float(compress.max()),4),int((compress>.01).sum()),np.percentile(abs(d),[25,75,95,100]))
 wt[mask]=0;wt[mask[:,None],keep]=w
 limit()
if 'nofit' not in args:
 if 'usefit' in args:wt[:]=np.load('tmp/fit.npy')
 else:fit();np.save('tmp/fit.npy',wt)
