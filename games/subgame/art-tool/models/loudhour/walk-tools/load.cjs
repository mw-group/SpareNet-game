const {createCanvas,loadImage}=require('./canvas.cjs');
for(const file of ['map','terrain','game','combat','render','data/common'])require('../out/'+file);
Walk.data={};
const images={};
async function load(id) {
  require('../out/data/level-'+id);
  const level=Walk.decode(Walk.data[id]);
  if(level.errors.length) throw Error(level.errors.join('\n'));
  const files=[...Walk.common.files,...level.files];
  await Promise.all(files.filter(f=>!images[f]).map(async f=>images[f]=await loadImage('out/data/'+f)));
  return level;
}
module.exports={load,images,createCanvas};
