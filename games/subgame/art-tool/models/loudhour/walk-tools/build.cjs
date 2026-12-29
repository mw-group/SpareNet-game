// Package only the PNGs the loader requests. Never resample the source art.
const fs=require('node:fs'),path=require('node:path');
require('../out/map.js');
const dir='out/data/';
const read=name=>JSON.parse(fs.readFileSync('material/'+name+'.json'));
const save=(file,content)=>{
  fs.mkdirSync(dir,{recursive:true});
  fs.writeFileSync(dir+file+'.js',content+';\n');
};
function copy(file,bytes) {
  fs.mkdirSync(path.dirname(dir+file),{recursive:true});
  if(bytes) fs.writeFileSync(dir+file,bytes);
  else fs.copyFileSync('material/'+file,dir+file);
  return file;
}
function maps(id) {
  const root='level-'+id+'/',map=read(root+'map');
  delete map.shots;
  const sizes={};
  for (const file of fs.readdirSync('material/'+root,{recursive:true})) {
    if (!file.endsWith('.png') || /^(overview|shot|palette)/.test(file)) continue;
    const data=fs.readFileSync('material/'+root+file);
    sizes[file]=[data.readUInt32BE(16),data.readUInt32BE(20)];
  }
  const source={id,map,sizes,tiles:read(root+'tiles')};
  if([6,7].includes(id)) source.assets=read(root+'assets');
  if([1,3].includes(id)) source.animations=read(root+(id===1?'animations':'sheets'));
  const level=Walk.decode(source);
  if(level.errors.length) {
    console.error(level.errors.slice(0,15).join('\n'),level.errors.length);
    process.exitCode=1;
  }
  level.files.forEach(file=>copy(file));
  console.log(id,level.pieces.length,'placements,',level.files.length,'images');
  return source;
}
const cast=require("./cast.cjs")(read,save,copy);
for(let id=1;id<=8;id++) {
  const source=maps(id);cast(source);
  save('level-'+id,'Walk.data['+id+']='+JSON.stringify(source));
}
