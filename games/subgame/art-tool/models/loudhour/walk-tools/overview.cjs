const {createCanvas,loadImage}=require('./canvas.cjs'), fs=require('fs');
require('../out/map.js');
Walk.data={};
async function compare(id,cellar=false){
  require('../out/data/level-'+id+'.js');
  const l=Walk.decode(Walk.data[id]), images={};
  if(l.errors.length) throw Error(l.errors.join('\n'));
  await Promise.all(l.files.map(async f=>images[f]=await loadImage('out/data/'+f)));
  const ref=await loadImage('material/level-'+id+'/overview'+(cellar?'-cellar':'')+'.png');
  const c=createCanvas(640,360),g=c.getContext('2d'),r=createCanvas(640,360).getContext('2d');
  const sheet=createCanvas(1280,180*Math.ceil(l.width/1280)),s=sheet.getContext('2d');
  g.imageSmoothingEnabled=false;
  let total=0, mismatch=0, holes=0, diffs=[], samples=[];
  for(let x=0;x<l.width;x+=640){
    const n=Math.min(640,l.width-x), i=x/640;
    g.clearRect(0,0,640,360);r.clearRect(0,0,640,360);
    Walk.paintMap(g,images,l,x,0,1,null,false,cellar);
    r.drawImage(ref,-x,0);
    const a=g.getImageData(0,0,n,360).data,b=r.getImageData(0,0,n,360).data;
    let count=0;
    for(let k=0;k<a.length;k+=4){
      if(a[k+3]!==255) holes++;
      if(a[k]!==b[k] || a[k+1]!==b[k+1] || a[k+2]!==b[k+2] || a[k+3]!==b[k+3]){
        if(count===0)samples.push([x+k/4%n,Math.floor(k/4/n)]);
        count++;
      }
    }
    mismatch+=count;total+=n*360;diffs.push(count);
    const dx=i%2*640,dy=Math.floor(i/2)*180;
    s.drawImage(r.canvas,dx,dy,320,180);s.drawImage(c,dx+320,dy,320,180);
  }
  const name=id+(cellar?'-cellar':'');
  console.log(name,mismatch,'/',total,'holes',holes,JSON.stringify(diffs),JSON.stringify(samples));
  fs.writeFileSync('check/compare-'+name+'.png',sheet.toBuffer('image/png'));
  if(mismatch || holes) process.exitCode=1;
}
(async()=>{for(const c of process.argv[2]||'12345678'){await compare(+c);if(c==8)await compare(8,true)}})();
