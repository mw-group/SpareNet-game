// Check the actual submitted drawing positions at 3x, as well as the simulation.
const fs=require('fs'),assert=require('node:assert/strict');
const {load,images,createCanvas}=require('./load.cjs');
function assembly(boss) {
  const [w,h]=boss.size,ctx=createCanvas(w,h).getContext('2d');
  ctx.drawImage(images[boss.states[0]],0,0);
  const source=ctx.getImageData(0,0,w,h).data;
  ctx.clearRect(0,0,w,h);
  for(const p of boss.parts)
    ctx.drawImage(images[boss.atlas],...p.rect,...p.xy,...p.rect.slice(2));
  const parts=ctx.getImageData(0,0,w,h).data;
  assert(Buffer.from(source).equals(Buffer.from(parts)),boss.key);
}
function renderMotion(l) {
  const scene=createCanvas(1920,1080),c=scene.getContext('2d');
  const g=new Walk.Game(l);
  let hero,ground;
  const draw=c.drawImage.bind(c);
  c.drawImage=function(img,...args) {
    if(img===images['level-1/near-back.png']) ground=args[4]*3;
    if(img.width===160&&img.height===128&&args.length===2)hero=c.getTransform().e;
    draw(img,...args);
  };
  const render=Walk.renderer(scene,images,createCanvas);
  const stride=[],scroll=[],steady=[];
  let previous=0,camera=0;
  for(let i=0;i<250;i++){
    g.step(1/60,{right:true});
    render(g);
    if(i>0&&i<56)stride.push(hero-previous);
    if(i>200) {scroll.push(Math.round(camera-ground));steady.push(hero);}
    previous=hero;camera=ground;
  }
  for (const array of [stride,scroll]) {
    assert.equal(Math.min(...array),7);
    assert.equal(Math.max(...array),8);
  }
  assert.equal(new Set(steady).size,1);
  console.log('1920 × 1080 draw calls at 60 Hz: 7–8 px per tick for sprite and panning layer, settled sprite at',hero);
}
function weapons(l) {
  const scene=createCanvas(640,360),paint=Walk.renderer(scene,images,createCanvas);
  const sheet=createCanvas(1200,640),s=sheet.getContext('2d');
  const fx=['pistol','hmg','shotgun','flame','rocket','laser','grenade','sniper'];
  s.imageSmoothingEnabled=false;
  for(let i=0;i<8;i++) {
    const g=new Walk.Game(l);
    for(let j=0;j<4;j++)g.step(1/60,{weapon:i+1,fire:true});
    assert(g.effects.some(e=>e.name===fx[i]+'_muzzle'));
    paint(g);
    s.drawImage(scene,24,233,300,80,i%2*600,Math.floor(i/2)*160,600,160);
  }
  fs.writeFileSync('check/arms.png',sheet.toBuffer('image/png'));
}
async function damageSheet() {
  const scene=createCanvas(640,360),paint=Walk.renderer(scene,images,createCanvas);
  const sheet=createCanvas(1152,8*216),s=sheet.getContext('2d');
  for(let id=1;id<=8;id++) {
    const l=await load(id),g=new Walk.Game(l);
    l.bosses.forEach(assembly);
    const boss=g.enemies.filter(e=>e.type==='boss')[1];
    for(let stage=0;stage<=2;stage++) {
      // Preview a still in each state, separate from the live shooting test.
      g.camera.x=l.width-640;g.hero.x=l.width-574;
      g.hero.floor=g.nearest(g.hero.x,300);
      g.hero.y=g.hero.drawY=Walk.heightAt(g.hero.floor,g.hero.x);
      boss.stage=stage;paint(g);
      s.drawImage(scene,stage*384,(id-1)*216,384,216);
    }
  }
  fs.writeFileSync('check/damage.jpg',sheet.toBuffer('image/jpeg',93));
  console.log('All 16 resting part atlases matched their intact PNGs.');
}
(async()=>{
  const l=await load(1);
  renderMotion(l);weapons(l);
  await damageSheet();
})();
