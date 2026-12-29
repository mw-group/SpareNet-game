// Compare the demo's real actor buffer with the artist's drawParts function.
// Keep this separate from the page so material/ is never needed at runtime.
const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const {load,images,createCanvas}=require('./load.cjs');
const source=require('../material/rosa/frames.json');
const {movements:motions,guns}=source;
const angles=[-90,-45,0,45,90],names=['up','up-slant','forward','down-slant','down'];
const kinds=['pistol','hmg','shotgun','flame','rocket','laser','grenade','sniper'];
const save=(name,canvas)=>fs.writeFileSync('check/rosa-'+name+'.png',canvas.toBuffer('image/png'));
const pixels=ctx=>Buffer.from(ctx.getImageData(0,0,160,128).data.buffer);
function reference(){
  const viewer=fs.readFileSync('material/rosa/viewer.html','utf8');
  const packed=fs.readFileSync('material/rosa/test.html','utf8');
  const files=JSON.parse(packed.match(/const files=(\{.*?\}), config=/)[1]);
  const atlas={};
  for(const file of [...Object.keys(source.files),'angles.png','contact.png']) {
    const key=file.slice(0,-4);
    assert.deepEqual(fs.readFileSync('out/data/rosa/'+file),Buffer.from(files[key].split(',')[1],'base64'));
    atlas[key]=images['rosa/'+file];
  }
  const ctx=canvas=>{
    const c=canvas.getContext('2d');
    c.imageSmoothingEnabled=false;
    return c;
  };
  const drawing=viewer.slice(viewer.indexOf('function duration('),viewer.indexOf('function paint('));
  return vm.runInNewContext(drawing+';({drawParts,pen})',{
    images:atlas,angles:JSON.parse(packed.match(/, angles=(\{.*?\});/)[1]),
    ctx,canvas:createCanvas,motions,guns
  });
}
function midway(clip,i) {
  return clip.frames.slice(0,i).reduce((t,f)=>t+f.ms,0)+clip.frames[i].ms/2;
}
function poses(level) {
  const ref=reference(),g=new Walk.Game(level),h=g.hero,ground=h.floor;
  const scene=createCanvas(640,360),actor=createCanvas(160,128);
  const draw=Walk.renderer(scene,images,()=>actor),pen=actor.getContext('2d');
  const sheets={stand:0,run:3,air:1,crouch:0};
  let count=0,bob=0;
  const braces=new Set();
  for(const legs of ['stand','run','jump-up','air','fall','crouch','crouch-walk']) {
    const crouch=legs.startsWith('crouch'),moving=legs==='run'||legs==='crouch-walk';
    const airborne=['jump-up','air','fall'].includes(legs);
    const sheet=createCanvas(10*148,8*112),s=sheet.getContext('2d');
    for(const [weapon,gun] of guns.entries()) for(const [col,aim] of angles.entries()) {
      const dir=crouch&&!aim?'crouch':names[col];
      for(let recoil=-1;recoil<3;recoil++) {
        const upper=gun.hold+(recoil>=0?'-fire-'+dir:!aim&&legs==='stand'?'-calm-breath':'-aim-'+dir);
        const frame=Math.max(0,recoil),u=motions[upper].frames[frame],heights=[];
        for(const [i,leg] of motions[legs].frames.entries()) {
          // Sample the middle of the cel, off the 1/150 s boot boundaries.
          const ms=midway(motions[legs],i)+.5;
          Object.assign(h,{weapon,crouch,dir:+moving,aim,floor:airborne?null:ground,
            vy:legs==='jump-up'?-300:legs==='fall'?200:0,stride:ms/1000,air:ms/1000,
            fire:recoil<0?1:midway(motions[upper],frame)/1000});
          draw(g);
          ref.pen.clearRect(0,0,160,128);
          ref.drawParts(legs,i,upper,frame,weapon,false,ms);
          const label=[gun.name,legs,i,upper,frame].join(' ');
          assert(pixels(pen).equals(pixels(ref.pen)),label);
          const p=Walk.pose(h,g.time),base=leg.braces?.[u.brace]||leg;
          if(base!==leg) braces.add(u.brace);
          const offset=legs==='run'&&u.runRects?u.runOffset:u.follow?.[legs]?.[i].offset||[0,0];
          const expected=u.muzzles[gun.name].map((v,j)=>v+offset[j]+base.hip[j]-u.hip[j]-source.origin[j]);
          assert.deepEqual([p.mx,p.my],expected,label);
          heights.push(p.y+p.head[1]);
          if(sheets[legs]===i && recoil<1) {
            const x=(col*2+recoil+1)*148,y=weapon*112;
            s.fillStyle=recoil<0?'#94b1b7':'#abc1c0';s.fillRect(x,y,147,111);
            if(!airborne) {s.fillStyle='#625371';s.fillRect(x,y+100,147,11);}
            s.drawImage(actor,8,16,147,111,x,y,147,111);
          }
          count++;
        }
        if(legs==='run') bob=Math.max(bob,Math.max(...heights)-Math.min(...heights));
      }
    }
    if(legs in sheets) save(legs,sheet);
  }
  assert.deepEqual([...braces].sort(),[1,2,3]);
  assert(bob<=2);
  console.log(count,'aim and recoil composites match viewer pixels and muzzle points. Run bob',bob);
}
// Live inputs only. Each row is a weapon, columns rotate clockwise from right.
function directions(level) {
  const scene=createCanvas(640,360),draw=Walk.renderer(scene,images,createCanvas);
  const sheet=createCanvas(8*194,8*148),s=sheet.getContext('2d');
  let checked=0;
  for(const [weapon,kind] of kinds.entries()) for(let row=0;row<8;row++) {
    const g=new Walk.Game(level),h=g.hero;
    h.x=154; // Leave space between the longest gun and the first rifleman.
    const dx=Math.round(Math.cos(row*Math.PI/4)),dy=Math.round(Math.sin(row*Math.PI/4));
    const input={weapon:weapon+1,right:dx>0,left:dx<0,up:dy<0,down:dy>0};
    if(dy>0) {
      g.step(1/60,{jump:true});
      for(let i=0;i<16;i++) g.step(1/60,{});
    }
    for(let i=0;i<5;i++) g.step(1/60,input);
    for(let i=0;i<8;i++) {
      g.step(1/60,{...input,fire:i===0});
      const p=Walk.pose(h,g.time),m=g.effects.find(e=>e.name===kind+'_muzzle');
      assert(m,kind+' '+row);
      assert.deepEqual([m.row,m.x,m.y],[row,h.x+p.mx,h.drawY+p.my]);
      if(kind==='laser') {
        const start=g.effects.find(e=>e.name==='laser_start');
        assert.deepEqual([start.x,start.y,start.row],[m.x,m.y,row]);
      } else if(i===0) {
        const b=g.shots.find(b=>b.kind===kind);
        assert.equal(b.row,row);
        assert(b.vx*dx+b.vy*dy>0);
      }
      draw(g);
      if(i===1) s.drawImage(scene,Math.round(h.x-g.camera.x)-96,Math.round(h.drawY)-108,
        192,146,row*194,weapon*148,192,146);
      checked++;
    }
  }
  save('directions',sheet);
  console.log(checked,'live frames with all eight weapon effects in eight directions.');
}
function stride(level) {
  const actor=createCanvas(160,128),pen=actor.getContext('2d');
  const draw=Walk.renderer(createCanvas(1920,1080),images,()=>actor);
  const spreads=[];
  for(const dir of [-1,1]) {
    const g=new Walk.Game(level),h=g.hero;
    h.x=170;
    const feet=[[],[]];
    for(let ms=5;ms<560;ms+=5) {
      g.step(.005,{left:dir<0,right:dir>0,up:true});
      if(ms%280>=180) continue;
      draw(g);
      // Find the front of the planted boot on the last row above the floor.
      const row=pen.getImageData(0,115,160,1).data;
      let toe=159;
      while(toe>=0&&!row[4*toe+3]) toe--;
      assert(toe>=0);
      feet[Math.floor(ms/280)].push(Math.round(h.x*3)+dir*(toe-72)*3);
    }
    for(const samples of feet) spreads.push(Math.max(...samples)-Math.min(...samples));
  }
  assert(Math.max(...spreads)<=2,spreads.join(','));
  console.log('Planted boot spread at 3x, left and right:',spreads);
}
function transitions(level) {
  for(const [weapon,gun] of guns.entries()) for(const sign of [-1,1]) {
    const g=new Walk.Game(level);
    const held={weapon:weapon+1,up:sign<0,down:sign>0};
    for(const moving of [true,false]) {
      const keys={...held,right:moving};
      g.step(.01,keys);
      const mid=Walk.pose(g.hero,g.time);
      assert.equal(mid.u.angle,sign*(moving?22.5:67.5));
      assert.equal(mid.u.hold,gun.hold);
      assert.equal(mid.atlas,moving?'travel':'upper');
      assert(Number.isInteger(Walk.common.angles[weapon+'/'+mid.u.angle]));
      g.step(.06,keys);
      assert.equal(Walk.pose(g.hero,g.time).u.angle,sign*(moving?45:90));
    }
  }
}
(async()=>{
  const level=await load(1);
  assert.deepEqual(Walk.common.rosa,source);
  poses(level);
  directions(level);
  stride(level);
  transitions(level);
})();
