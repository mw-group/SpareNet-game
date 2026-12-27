"""Measurements from the exported glTF. Lengths are in metres except where marked."""
from subframe import *
data=readback(True);fin=File(output)
slip=0;minz=0;cross=0;maxanchor=0;root=0;closure=0;speed=0;count=0;allkeys=0;maxgrip=0
rows=[];elist=[];raised=[];wrists=[];turns=[];wind=[];faces=[]
def peak(arr):return np.linalg.norm(arr,axis=-1).max()
for n,V in data.items():
 T=np.asarray(times(n))
 assert np.all(np.diff(T)>0) and len(T)==len(V)
 t=np.unique(np.r_[T,np.arange(0,duration[n]+.01,.25)])
 S=sample_gltf(fin,n,t)
 P=np.array([geometry(M) for M in S])
 count+=len(t);allkeys+=len(T)
 minz=min(minz,P[:,:,2].min())
 maxanchor=max(maxanchor,peak(place(S,'bundle3',anchor)-anchor))
 foot=np.where(m.key==N('drum'))[0]
 slip=max(slip,peak(P[:,foot]-m.p[foot]))
 root=max(root,peak(place(S,'root')))
 for k in sides:
  h=rest.t['grip'+k][0]
  maxgrip=max(maxgrip,peak(place(S,'hand'+k,h)-place(S,'grip'+k)))
  A,E,W,F0=[place(V,j+k) for j in ('arm','fore','hand','grip')]
  U=norm(E-A);D=norm(W-E)
  fingers=V[:,N('hand'+k),:,:3]@rest.t['hand'+k][1]@hands[k][0]
  angles=np.degrees(np.arccos(np.clip((U*D).sum(1),-1,1)))
  wrists.extend(np.degrees(np.arccos(np.clip((D*norm(fingers)).sum(1),-1,1))))
  elist.extend(angles);raised.extend(angles[F0[:,2]>A[:,2]])
 if n!='snapped':
  closure=max(closure,peak(P[0]-P[-1]))
  speed=max(speed,peak((P[4]-P[0])-(P[-1]-P[-5]))*30)
 masks=np.isin(t,T)
 if n in contacts:
  a,c=contacts[n]
  masks|=(t>a-4)&(t<c+2)
  j,k=warnings[n]
  faces.extend(visibility(p,d)[0] for p in V[(T>=j)&(T<=k)] for d in [0,6])
 for q in P[masks]:cross+=len(crossings(q))
 label=''
 if n in contacts:
  for k in ('RL' if n=='unwind' else 'L' if n in ['spool2','press'] else 'R'):
   g=place(V,'grip'+k)
   vels=30*np.linalg.norm(np.diff(g,axis=0),axis=1)/np.diff(T)
   t0=vels.argmax();a=T[t0]/30;d=T[t0+1]/30
   label+=f'{k} {(a+d)/2:.3f} s ({vels[t0]:.1f} m/s) '
 else:label='—'
 rows.append(f'| {n} | {duration[n]/30:.2f} | {label.strip()} | {abs(min(0,P[:,:,2].min()))*1000:.2f} |')
 tracks=fin.tracks(n,len(T),T,[])
 for side in sides:
  loc,q,s=tracks['wind'+side]
  ang=np.degrees(np.unwrap(2*np.arctan2(q[:,1],q[:,3])))
  if n=='noose' and side=='R':
   phase=ang[99]-ang[57]
   size=s[99,0]/s[57,0]
   assert abs(phase-720)<.01 and abs(size-1.1)<.0001
   ang[57:100]=ang[57];ang[100:]-=phase
  wind.append(np.ptp(ang))
 if n=='press':
  mask=np.isin(m.key,[N(i+'L') for i in ('fore','hand','thumb','fingers','fingers2')])
  q=P[(t>=30)&(t<=54),:len(m.p)][:,mask]
  width=np.ptp(q[0,:,0]);arm_slip=peak(q-q[0])
  print('press',width,arm_slip,'reach',place(S[t==30],'gripL'))
 if n=='unwind':
  look=V[:,N('chest'),:,:3]@(-Y)
  torsion=np.degrees(np.unwrap(np.arctan2(look[:,0],-look[:,1])))
  delta=torsion[-1]-torsion[0]
 print(n,'below',P[:,:,2].min(),'worst',t[P[:,:,2].min(1).argmin()],flush=True)
print('Peak anchor',maxanchor,'slip',slip,'root',root,'seams',closure,speed,'max grip',maxgrip,'wind',wind,'cross',cross,'eye',min(faces),'raised',min(raised),'max wrist',max(wrists))
assert minz>=-.015 and maxanchor<.002 and slip<.001 and root<1e-5 and min(raised)>25 and max(wrists)<90 and cross==0
text=f"""# Rope-gatherer · nine actions

The original mesh, skin, bone hierarchy, bind pose, UVs, normals, material and JPEG are unchanged. The original static buffer matches byte for byte. Only the nine new actions ship. All 28 bones have LINEAR tracks at 30 fps, with extra keys at fast changes and on the end guide.

- {len(m.f)+len(b.f):,} triangles ({len(m.f):,} body and {len(b.f)} bundle), {len(m.shells)+len(b.shells)} connected shells after welding coincident UV splits. One 1024 × 1024 JPEG, unlit.
- The drum stays planted. No steps or game travel. Maximum plant slip {slip*1000:.3f} mm and root displacement {root*1000:.3f} mm. Maximum error at the 6 m anchor {maxanchor*1000:.2f} mm. Both grip sockets stay within {maxgrip*1000:.2f} mm of their palm locations.
- Replayed {sum(duration.values())+9} integer poses and {allkeys-sum(duration.values())-9} additional event poses. Floor and anchor checks include quarter frames ({count:,} samples). Triangle tests found {cross} crossings between the limbs and the mantle or drum on all keyed poses and at quarter frames through each strike. This test covers the spools, forearms and hands, excluding the shared shoulder seams.
- Elbow flexion {min(elist):.1f}° to {max(elist):.1f}° on the IK bend side. Minimum with fist above shoulder {min(raised):.1f}°. Maximum wrist bend {max(wrists):.1f}°. The knot kept {min(faces)*100:.1f}% of its projected pixels across held warnings in the front and 6 m depth tests.
- The eight clips with matching start and end poses close within {1000*closure:.3f} mm in position and {1000*speed:.2f} mm/s in endpoint velocity. Tether uses sits2. Snapped enters from noose at 2.60 s and returns to sits. All other boundaries use sits.

## Timing

Peak speed uses the chord between successive grip keys, divided by elapsed time and dated at the interval midpoint. Throw releases occur at the end of the fastest interval.

| Action | Seconds | Peak at striking grip | Below floor, mm |
| --- | ---: | --- | ---: |
{chr(10).join(rows)}

Noose circles take 10, 8 and 6 frames. The right winch winds {phase:.0f}° from 1.90 to 3.30 s and reaches {size:.2f}× diameter. Outside the haul, winch roll relative to each arm stays locked to within {max(.001,max(wind)):.3f}° of its starting angle. Press spans {width:.2f} m across the grounded forearm and fist, with {arm_slip*1000:.2f} mm of movement during the plant. Unwind ends at {delta:.0f}° of net chest rotation.

## Art review

The fixed rig still pinches a little at the cuff during the double wind. The bundle makes a tight bend over the raised press fist. Both show most clearly in profile.

Rebuild here with `node blender.mjs make.py final`, then `python3 review.py final`, `python3 plate.py` and `python3 report.py`. Review strips and the editable Blender action file stay in `tmp/`.
"""
open('out/notes.md','w').write(text)
