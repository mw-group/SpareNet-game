// Node-only acceptance tests. Drive the same Game.step input API as the page.
const assert=require('node:assert/strict'), fs=require('node:fs');
const {load,images,createCanvas}=require('./load.cjs');
const W=Walk;
const entrances=[null,1488,1952,2432,2276,1536,2048,2264,720];
const jumps={4:[3323,3516,5163,5380,5600],7:[2433],8:[751,987,1230,1511,1830]};
const fork=[null,[1600,3040],[2100,3750],[2450,3940],[2310,6440],[1590,3100],
  [2112,3990],[2300,4000],[820,2080]];
function player(g,high,plan) {
  const {hero:h,level:{id}}=g,k={right:true};
  if(high && (h.ladder || Math.abs(h.x-entrances[id])<1.31 && h.y>205))
    return {up:true};
  if(high&&h.x>=plan[0]) {k.jump=true;plan.shift();}
  if(!high&&id===8&&h.x>600&&h.x<630) k.down=true;
  return k;
}
function checkOpaque(ctx) {
  const data=ctx.getImageData(0,0,640,360).data;
  for(let i=3;i<data.length;i+=4) if(data[i]!==255) throw Error('transparent screen pixel '+(i-3)/4);
}
function route(l,high,draw,scene,sheet,fast=false) {
  const g=new W.Game(l),h=g.hero,id=l.id;
  g.fast=fast;
  let frames=0,target=0,highX=0,samples=0,water=0,flight=0,passed=0;
  const [a,b]=fork[id],plan=(jumps[id]||[]).slice();
  const context=scene.getContext('2d'), s=sheet.getContext('2d');
  while(!g.finished && frames<4000) {
    if(!fast && (h.x>=target || frames===0)) {
      context.clearRect(0,0,640,360);
      draw(g);checkOpaque(context);
      if(samples%5===2 && samples<60) {
        const col=Math.floor(samples/5)%4, row=Math.floor(samples/20)+(high?3:0);
        s.drawImage(scene,col*320,row*180,320,180);
      }
      ++samples; target=g.start+samples*(g.end-g.start)/60;
    }
    const input=player(g,high,plan);
    // Every run includes live opposition. The quick pass also exercises continuous fire.
    if(fast) { input.fire=true;input.weapon=2; }
    g.step(1/60,input);frames++;
    if(h.x>a && h.x<b) {
      if(h.y<235)highX++;
      if(id===8 && !fast) assert.equal(g.cellar,!high);
      passed++;
    }
    if(h.floor?.kind==='swim') water++;
    if(h.floor?.kind==='flight') flight++;
    assert(Number.isFinite(h.x+h.y+g.camera.x));
    assert(g.camera.x>=0&&g.camera.x<=l.width-640);
  }
  const line=[id,high?'upper':fast?'fast':'lower',g.elapsed.toFixed(3),
    'upper '+Math.round(100*highX/passed)+'%', 'rescues '+h.rescues,'swim '+water].join('  ');
  console.log(line);
  assert(g.finished && h.x===g.end && g.camera.x===l.width-640,line);
  assert.equal(h.rescues,0,line);
  if(!fast) {
    assert(passed>200);
    assert(high?highX/passed>.96:highX/passed<.2,line);
    if(id===6)assert(flight>380);
    if(!high&&[1,3,7].includes(id))assert(water>80);
  }
  return g.elapsed;
}
function fight(l,scene) {
  const g=new W.Game(l), count=g.enemies.filter(e=>e.type==='soldier').length;
  assert(count>=20&&count<=40);
  const draw=W.renderer(scene,images,createCanvas);
  const stages=g.enemies.filter(e=>e.type==='boss').map(e=>({e,seen:new Set()}));
  let flinches=0;
  for(let i=0;i<3600&&!g.finished;i++) {
    g.step(1/60,{right:true,fire:true,weapon:1+(i/50|0)%8});
    for(const b of stages)b.seen.add(b.e.stage);
    if(i%13===0) draw(g);
    if(g.hero.hurt>0)flinches++;
  }
  assert(g.finished);
  assert.equal(g.hero.rescues,0);
  assert(g.broken.size>0);
  assert.equal(stages.length,2);
  for(const b of stages)assert(b.seen.has(1)&&b.seen.has(2),b.e.key);
  return count;
}
function smooth(l,hz) {
  const g=new W.Game(l),h=g.hero;
  const snap=x=>Math.round(x*3);
  let before=0,prev=0,lastDraw=0;
  const deltas=[],pan=[],relative=[],heads=[];
  for(let i=0;i<hz*4;i++) {
    g.step(1/hz,{right:true});
    const cam=g.camera.x,world=snap(h.x),screen=snap(h.x-cam);
    if(i>0) deltas.push(world-before);
    if(i>hz*3.15) {pan.push(snap(cam)-prev);relative.push(screen);}
    if(i>0&&i<hz*.86) {assert(screen>lastDraw);const p=W.pose(h,g.time);heads.push(p.y+p.head[1]);}
    before=world;prev=snap(cam);lastDraw=screen;
  }
  const span=arr=>[Math.min(...arr),Math.max(...arr)];
  const stats={hz,step:span(deltas),pan:span(pan),screen:span(relative),bob:Math.max(...heads)-Math.min(...heads)};
  for(const [lo,hi] of [stats.step,stats.pan]) assert(lo>0&&hi-lo<=1,JSON.stringify(stats));
  assert(stats.bob<=2&&stats.screen[1]-stats.screen[0]<=1);
  assert(Math.abs(h.x-g.start-600)<.0001);
  console.log(stats);
  return stats;
}
function ladders(l) {
  const total=new W.Game(l).ladders.length;
  for(let i=0;i<total;i++) {
    const g=new W.Game(l),r=g.ladders[i];
    assert(r.topLine&&r.bottomLine,'unconnected ladder '+r.x);
    g.cellar=r.route==='cellar';
    Object.assign(g.hero,{x:r.bottomX,y:r.bottom,drawY:r.bottom,floor:r.bottomLine});
    for(let k=0;k<125;k++)g.step(1/60,{up:true});
    assert(g.hero.y<=r.top+3,'could not climb at '+r.x);
    for(let k=0;k<125;k++)g.step(1/60,{down:true});
    assert(g.hero.y>=r.bottom-3,'could not descend at '+r.x);
  }
  return total;
}
function controls(l) {
  const source=W.data[l.id];
  const bad={...source,map:{...source.map,pieces:[{asset:'missing-test',x:77,y:33}]}};
  assert(W.decode(bad).errors[0].includes('piece #0 missing-test (77,33)'));
  const g=new W.Game(l),h=g.hero;
  const step=(k,n=1)=>{for(let i=0;i<n;i++)g.step(1/60,k);};
  step({right:true},254); // x 719, under the first roof
  step({jump:true});step({},20);step({jump:true});step({},55);
  assert(h.floor?.thin&&h.y===144);
  step({down:true,jump:true});step({},45);
  assert.equal(h.y,288);
  step({up:true});assert.equal(h.aim,-90);
  step({up:true,right:true});assert.equal(h.aim,-45);
  step({down:true});assert.equal(h.aim,90);assert(!h.crouch);
  step({down:true,right:true});assert.equal(h.aim,45);
  step({crouch:true});assert(h.crouch);assert.equal(h.aim,0);
  step({crouch:true,up:true});assert(h.crouch);assert.equal(h.aim,-90);
  step({crouch:true,down:true});assert(h.crouch);assert.equal(h.aim,90);
  step({throw:true});step({},19);assert(g.shots.some(b=>b.kind==='bounce'));
  step({},45);step({strike:true});step({},10);assert(g.effects.some(e=>e.name==='melee_straight'));
  step({},30);const x=h.x;
  step({dash:true},12);assert(h.x>x+75);
  step({},45);step({left:true},15);assert.equal(h.face,-1);
  step({right:true},90);step({},150);
  assert(h.immune>0||g.shots.some(b=>b.kind==='foe')||g.enemies.some(e=>e.mode==='shoot'));
}
function recovery(l) {
  const g=new W.Game(l), h=g.hero;
  // Leave a bomb bay ledge deliberately, releasing right over the hole.
  for(let i=0;i<1800 && h.x<3630;i++) g.step(1/60,{right:true});
  for(let i=0;i<95;i++)g.step(1/60,{});
  assert(h.rescues===1 && h.floor && h.x<3536);
}
(async()=>{
  const results=[],motion=[];
  const scene=createCanvas(640,360);
  for(let id=1;id<=8;id++) {
    const l=await load(id);
    const sheet=createCanvas(1280,1080);
    const draw=W.renderer(scene,images,createCanvas);
    const row={level:id,name:l.name,pixels:l.width};
    row.lower=route(l,false,draw,scene,sheet);
    row.upper=route(l,true,draw,scene,sheet);
    row.fast=route(l,false,draw,scene,sheet,true);
    row.soldiers=fight(l,scene);
    row.ladders=ladders(l);
    if(id===6) recovery(l);
    fs.writeFileSync('check/routes-'+id+'.jpg',sheet.toBuffer('image/jpeg',92));
    results.push(row);
    if(id===1) {
      controls(l);
      for(const rate of [60,90,120,144])motion.push(smooth(l,rate));
    }
  }
  fs.writeFileSync('check/results.json',JSON.stringify({results,motion},null,2));
})();
