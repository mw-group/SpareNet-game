from show import *
def contact():
 page=Image.new('RGB',(1380,722),paper(202))
 art=Image.open('concept.png')
 for k in range(2):
  bg=[paper(205),(0,0,0)][k]
  ox=690*k
  page.paste(bg,(ox,0,ox+690,722))
  if k==0:
   im=art.crop((990,0,1424,1024)).resize((291,689),Image.Resampling.LANCZOS)
   page.paste(im,(10,18))
  else:
   pose('run',2)
   place(page,S.view(303,683,172,15,1.96,(0,.9,0),distance=5,aa=3),ox+160,17)
  S.pose()
  place(page,S.view(347,686,180,13,1.95,(0,.91,0),distance=5,aa=3),ox+494,15)
 for j,(clip,idx) in enumerate([(None,0),('run',2),('run',4),('pole-light2',3),('climb',2),('guard',1)]):
  if clip:pose(clip,idx)
  else:S.pose()
  if j==0:
   mini=Image.new('RGB',(1380,325),paper(128))
  place(mini,S.view(220,320,180,20,5*27/46,(0,.9,0),distance=5,aa=3),115+230*j,0)
 dest=Image.new('RGB',(1380,1047));dest.paste(page);dest.paste(mini,(0,722));dest.save('tmp/beside.png')
if __name__=='__main__':contact()
