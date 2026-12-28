from build import *
def model(s):
 s.part='soft'
 # Deliberately staggered edge loops follow the pendant tips, shoulder and skirt.
 cols=[0,.043,.095,.145,.193,.231,.302,.376,.468,.54,.593,.676,.766,.856,.928,.965,1]
 tips=[.63,.67,.57,.59,.49,.56,.855,.78,.72,.684,.578,.59,.692,.84,.782,.637,.62]
 rings=[];UV=[]
 for j in range(14):
  row=[];st=[]
  for i in range(40):
   back=i>=20
   k=i%20
   u=cols[min(16,k)];x=u*2-1;h=tips[min(16,k)]
   # Take a little more of each edge in the profile for the rolled corners.
   ys=[0,.022,.081,.182,.29,.37,h*.55+.17,h-.062,h-.014,h+.019,.864,.919,.976,1]
   if ys[6]>h-.10:ys[6]=lerp(.37,h-.062,.50)
   if h>=.78:ys[10]=lerp(h+.019,.919,.52)
   v=ys[j]
   if j in (7,8,9) and h<.54:v+=.028
   D=[.156,.225,.241,.205,.19,.186,.189,.20,.196,.158,.19,.353,.394,.328][j]
   R=[.868,.929,.942,.93,.91,.903,.921,.918,.919,.923,.947,1.061,1.088,1.045][j]
   # High points of wax tongues. Give the two sides a different twist.
   phi=1.15 if back else 0
   z=3.040-3.151*v
   z+=.021*cos(16*u+.53)+.014*sin(23*u+v*4+phi)
   if j>10:z-=.02*sin(19*u+phi)
   if j<2:z+=.009*cos(u*37)
   X=x*R+.014*sin(4*v+phi+u*12)
   drips=[(.091+.027*(.34-v),.56,.072,.11),(.185,.35,.031,.079),(.301+.04*(.55-v),.852,.091,.128),(.462+.013*cos(v*8),.713,.09,.151),(.675,.58,.074,.137),(.831+.057*max(v-.45,0),.823,.082,.096),(.823,.36,.06,.065)]
   for pos,end,width,r in drips:
    if j<11:
     D+=r*math.exp(-((u-pos)/width)**2*1.53)*min(1,max(0,(end-v+.012)*27))*min(1,max(0,(v-end+.51)*5))*(1+.15*cos(v*26))
   D+=sin(25*u+3*v+phi)*.024+cos(11*u+phi)*.015
   if k in [0,16]:D*=.68
   if k>16:
    X=R+[.033,.049,.027][k-17]
    D*=.31*(18-k)
    z=3.039-3.151*v+.009*sin(k*3+j*.8)
   row.append((X*(-1 if back else 1),D*(-1 if back else 1),z))
   st.append((u,v))
  rings.append(row);UV.append(st)
 # normalize to surveyed space including part of the wax puddle under floor
 a=np.array(rings)
 d=a[:,:,1]
 for k in (0,20):
  strip=d[:11,k:k+17]
  strip[:,1:-1]=.63*strip[:,1:-1]+.185*(strip[:,2:]+strip[:,:-2])
  strip[2:-1]=.79*strip[2:-1]+.105*(strip[1:-2]+strip[3:])
 a=(a-a.min((0,1)))/np.ptp(a,axis=(0,1))
 rings=(a*[2.187746, .877168,3.203888]+[-1.090558,-.43894,-.140756]).tolist()
 for j in range(13):
  for i,n in edges(40):
   st=[(j,i),(j,n),(j+1,n),(j+1,i)]
   if i%20<16:uvs=[uv('honey',*UV[y][x]) for y,x in st]
   else:uvs=[uv('wside',(i%20-16+(x==n))/4,UV[y][x][1]) for y,x in st]
   s.face([rings[y][x] for y,x in st],uvs)
 for j in [0,13]:
  # transverse seam of melted ridges closes the rim
  row=rings[j]
  for k in range(16):
   s.quad(row[k],row[k+1],row[35-k],row[36-k],'honey',cols[k],.925 if j else .0,cols[k+1],.993 if j else .065)
  for i in [16,36]:s.cap([row[(i+k)%40] for k in range(5)],'tear',0,.14,.18)
