"""Decode the GLB with no Blender or rig evaluation. Inspect original, indexed triangles."""
from touch import *
from PIL import Image,ImageDraw,ImageFont
import io
out='out/sw-moves-gatherer2.glb'
doc,data=read(out)
for k in ref.keys()-{'animations','buffers','bufferViews','accessors'}:assert ref[k]==doc[k],k
for k,N in [('accessors',13),('bufferViews',14)]:assert doc[k][:N]==ref[k][:N]
assert buf[:804420]==data[:804420]
assert list(clips)==[a['name'] for a in doc['animations']]
assert Image.open(io.BytesIO(view(6,doc,data))).size==(1024,1024)
A={a['name']:decode(a,doc,data) for a in doc['animations']}
T={a['name']:channels(a,doc,data) for a in doc['animations']}
def verify():
 allposes={**{k:[d] for k,d in starts.items()},**A}
 joins=[('sits','grasp'),('grasp','sits'),('sits','glance'),('glance','sits'),('sits','gather'),('gather','sits2'),('sits','hurt'),('hurt','sits'),('sits2','hurt2'),('hurt2','sits2'),('sits','open'),('open','killed'),('killed','rise'),('rise','sits'),('sits2','ties'),('ties','tied'),('tied','tied'),('ties','die')]
 for x,y in joins:
  err=abs(allposes[x][-1]-allposes[y][0]).max()
  assert err<1.e-5,(x,y,err)
 # Weld UV duplicates to count components. No changes to the asset.
 def shells(g):
  _,i=np.unique(g.p,axis=0,return_inverse=True)
  graph=defaultdict(set)
  for face in i[g.f]:
   for j in face:graph[j].update(face)
  seen=set();count=0
  for q in graph:
   if q not in seen:
    count+=1;queue=[q];seen.add(q)
    for j in queue:queue.extend(graph[j]-seen);seen.update(graph[j])
  return count
 assert (shells(m),shells(b))==(22,1)
 assert len(m.f)+len(b.f)==6039
 stats=[];limb_hits=0;top=0;sliding=0;switch=0
 for x,y in joins:
  switch=max(switch,1000*np.linalg.norm(skin(allposes[x][-1])-skin(allposes[y][0]),axis=1).max())
 assert switch<.01
 for n,L in clips.items():
  M=A[n]
  assert M.shape==(L+1,28,3,4) and np.isfinite(M).all()
  assert abs(M[:,0]-np.eye(4)[:3]).max()<2.e-6
  assert len(T[n])==84
  P=np.array([skin(D) for D in M])
  drum=np.unique(m.f[:640])
  slip=np.linalg.norm(P[:,drum]-P[:1,drum],axis=2).max()
  anchor_miss=np.linalg.norm(point(M,'bundle3',anchor)-anchor,axis=1).max()
  print(n,'lowest',round(P[:,:,2].min()*1000,2),'slip',slip,'anchor mm',round(anchor_miss*1000,3),flush=True)
  if n not in ('ties','tied','die'):top=max(top,1000*anchor_miss)
  sliding=max(sliding,slip*1000)
  assert P[:,:,2].min()>=-.015 and slip<.02
  minimum=180;maximum=0;raised=180;wrist=plane=0
  for k,s in sides.items():
   a,e,w=[point(M,q+k) for q in ('arm','fore','hand')]
   bend=np.degrees(np.arccos((norm(e-a)*norm(w-e)).sum(1)))
   high=bend[w[:,2]>a[:,2]]
   print(k,'elbow',bend.min().round(2),bend.max().round(2),'high',high.min(initial=180.).round(2),end=' ')
   assert np.all((bend>5)&(bend<145)) and np.all(high>=25)
   # The bend plane must be continuous, including the swivel.
   normal=norm(np.cross(e-a,w-e))
   shift=np.degrees(np.arccos(np.clip((normal[1:]*normal[:-1]).sum(1),-1,1)))
   direction=M[:,names.index('hand'+k),:,:3]@r.t['hand'+k][1]@hands[k][0]
   theta=np.degrees(np.arccos(np.clip((norm(w-e)*norm(direction)).sum(1),-1,1)))
   wrist=max(wrist,theta.max());plane=max(plane,shift.max())
   minimum=min(minimum,bend.min());maximum=max(maximum,bend.max());raised=min(raised,high.min(initial=180.))
   assert wrist<90 and plane<45
   print('plane',round(shift.max(),2),end=' ')
  stats.append((n,L,max(0.,-1000*P[:,:,2].min()),minimum,maximum,raised,wrist,plane))
  print()
  if n=='tied':
   speed=1000*np.linalg.norm(P[1]+P[-2]-P[0]-P[-1],axis=1).max()
   travel=1000*np.ptp(point(M,'chest',v(0,.56,2.52))[:,2])
   assert speed<.001 and abs(travel-20)<.01
  if n=='die':
   end_eye=P[150,np.unique(m.f[3912:4512]),2].min()*1000
   assert abs(end_eye)<1 and np.array_equal(P[150:],np.broadcast_to(P[150],P[150:].shape))
   for k in sides:
    idx=joints[names.index('wind'+k)]
    q=T[n][idx,'rotation'];phi=np.degrees(np.unwrap(2*np.arctan2(q[:,1],q[:,3])))
    assert abs(abs(phi[-1]-phi[0])-180)<.001
    assert np.allclose(T[n][idx,'scale'][-1],[.8,1,.8],atol=2e-6)
  if n=='glance':
   assert np.all(abs(np.delete(M-M[:1],5,axis=1))<.00001)
  if n=='ties':
   assert np.allclose(M[-1,names.index('chest'),:,:3],rot(Z,180)@rot(X,46),atol=2e-6)
  if n=='open':
   for k in sides:
    assert np.linalg.norm(point(M[18:],'hand'+k)-point(M[18],'hand'+k),axis=1).max()<1.e-5
  # All non-neighbour triangle pairs, exact edge tests after AABB rejection.
  inter=defaultdict(list)
  for t,p in enumerate(P):
   for pair,z in hits(p).items():
    inter[pair].append((t,len(z)))
  for key,nums in inter.items():
   if 'mantle-arm' in key or 'mantle-hand' in key or 'drum-arm' in key or 'handR-handL'==key or 'mantle-sleeve' in key:
    print(key,nums[:25])
    limb_hits+=len(nums)
  print('contacts', {k:len(v) for k,v in inter.items()},flush=True)
 assert limb_hits==0 and top<.01
 surface=v(0,-.97,2.47)
 impact=point(A['killed'],'chest',surface)
 speed_mps=15*np.linalg.norm(impact[2:]-impact[:-2],axis=1)
 contact=1+int(speed_mps.argmax())
 assert contact==18
 xyz=point(A['open'][18],'chest',surface)
 rows=[]
 for n,L,floor,lo,hi,high,w,pn in stats:
  rows.append(f"| {n} | {L/30:.2f} | {floor:.2f} | {lo:.1f}–{hi:.1f} | {f'{high:.1f}' if high<180 else '—'} |")
 notes=f"""# The Rope-Gatherer · Motion II

The original 6,039 triangles, 1,024 × 1,024 JPEG, weights, inverse binds and rest hierarchy are unchanged. There are 23 connected shells after joining UV splits for counting, 22 in the body mesh and one bundle. The new GLB contains only the eleven requested actions.

## Playback checks

I decoded every joint and skinned both meshes at all 932 samples, including endpoints. All 28 bones have linear translation, rotation and scale tracks at 30 fps. The table shows maximum depth below the floor and elbow bend from straight. The last column covers wrists above their shoulders.

| Clip | Seconds | Depth (mm) | Bend (°) | Raised minimum (°) |
| --- | ---: | ---: | ---: | ---: |
{chr(10).join(rows)}

- Root translation stayed at zero. Drum slip was {sliding:.3f} mm. There are no steps. Maximum overhead anchor error before release was {top:.3f} mm.
- All {len(joins)} specified pose joins matched within 0.01 mm. In `tied` the back rose {travel:.2f} mm and the seam velocity mismatch was {speed:.3f} mm/frame.
- No arm or hand crossed the trunk in the triangle tests. The elbow plane changed by at most {max(x[7] for x in stats):.1f}° per frame with no flips. Maximum wrist deflection was {max(x[6] for x in stats):.1f}°.
- At 0.60 s in `open`, the breast landmark was {-xyz[1]:.2f} m forward and {xyz[2]:.2f} m high. The hands stayed planted through the hold.
- There are no outgoing blows or attack warnings. The sheet shows held poses in black. In `killed` the breast response to the incoming thrust peaked at frame {contact} ({contact/30:.2f} s, {speed_mps.max():.2f} m/s by centred difference). The sword belongs to the player.
- Both spools unwind 180° to 0.80 radial scale. The knot reaches {end_eye:.2f} mm above the floor at 5.00 s. No vertex moves in the last second.

## Limitations

The six knots are acted with one continuous bundle. Its lower rings are bound to the left hand, so the rope stays across the open palm. The four fingers share curl controls. At close range there is some clipping at the rope grips and shoulder trim, and the soft sack compresses into the drum rim during the collapse.

## Rebuild

Run `node blender.mjs make.py` followed by `python3 proof.py` from this directory. The second command verifies the GLB, writes this report and the sheet, and saves the front, side and elevated game views in `tmp/reel-*.png`.
"""
 open('out/notes.md','w').write(notes)
if __name__=='__main__' and 'images' not in sys.argv:verify()

paper=(234,228,216);ink=(31,33,33);brick=(153,60,40);chalk=(251,247,236)
def font(size,kind='text'):
 name,index={'bold':('Avenir Next',2),'text':('Avenir',0),'display':('Baskerville',0),'italic':('Baskerville',2),'mono':('Menlo',0),'heavy':('Avenir',2)}[kind]
 return ImageFont.truetype(name+'.ttc',size,index=index)
def label(im,x,y,text,size=14,style='text',color=ink,anchor='lm'):
 ImageDraw.Draw(im).text((x,y),text,font=font(size,style),fill=color,anchor=anchor)
def rect(im,x,y,w,h,col):
 ImageDraw.Draw(im).rectangle((x,y,x+w-1,y+h-1),fill=col)
def snake(n):
 return [skin(A[n][t]) for t in np.rint(np.linspace(0,clips[n],12)).astype(int)]
def compose(Ps,w,h,az,el=0,dist=None,full=False,pad=.045):
 # Fixed camera throughout a take. Framing follows the group, never the frame.
 P=np.concatenate(Ps if full else [P[:len(m.p)] for P in Ps],axis=0)
 R=rot(Z,az)@rot(X,-el)
 Q=P@R;mid=R@((Q.min(0)+Q.max(0))/2)
 if dist:
  mid=v(0,-.42,2.12)
  U=(P-mid)@R
  Q=U*dist/(dist+U[:,1:2]);Q=np.vstack((Q,-Q))
 span=max(np.ptp(Q[:,0]),np.ptp(Q[:,2])*w/h)/(1-2*pad)
 return dict(angle=az,el=el,dist=dist,mid=mid,span=span)
def paste(im,P,x,y,w,h,cam,aa=2,sil=False):
 tile=drawpose(P,w,h,aa=aa,sil=sil,**cam)
 im.paste(tile,(x,y),tile.getchannel('A'))
def contacts():
 for n in clips:
  Ps=snake(n);w,h=230,206
  sheet=Image.new('RGB',(w*12,3*h+36),paper)
  rect(sheet,0,0,w*12,36,ink);label(sheet,12,18,n,22,'bold',chalk)
  for j,(az,el,dist) in enumerate([(0,0,None),(90,0,None),(0,15,7.8)]):
   cam=compose(Ps,w,h,az,el,dist,pad=.04)
   if j==1:rect(sheet,0,h+36,12*w,h,(211,206,196))
   for i,P in enumerate(Ps):
    paste(sheet,P,i*w,36+h*j,w,h,cam)
  sheet.save('tmp/reel-'+n+'.png')
 for j,gp in enumerate([['grasp','glance','gather'],['hurt','hurt2','open','killed','rise'],['ties','tied','die']]):
  width=1752;height=411
  tile=Image.new('RGB',(width,len(gp)*height))
  for i,n in enumerate(gp):tile.paste(Image.open('tmp/reel-'+n+'.png').resize((width,height),Image.Resampling.LANCZOS),(0,i*height))
  tile.save('tmp/reel%d.png'%j)
if __name__=='__main__' and 'check' not in sys.argv:
 contacts()
 import subprocess
 subprocess.run([sys.executable,'plate.py'],check=True)
