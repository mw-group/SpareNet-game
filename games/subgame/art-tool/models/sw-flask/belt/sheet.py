import json,sys; from PIL import Image
j=json.load(open('job.json')); n=len(j['shots']); R=[]
for v in range(len(j['views'])):
    R.append(Image.open('v-%d.png'%v).convert('RGB'))
    if j.get('near'):
        s=Image.new('RGB',(n*400,400)); [s.paste(Image.open('n-%d-%d.png'%(v,i)).convert('RGB'),(i*400,0)) for i in range(n)]; R.append(s)
o=Image.new('RGB',(n*400,sum(r.height for r in R))); y=0
for r in R: o.paste(r,(0,y)); y+=r.height
if len(sys.argv)>1: o.save(sys.argv[1])
o.thumbnail((2000,2000)); o.save('v-a.jpg',quality=85)
