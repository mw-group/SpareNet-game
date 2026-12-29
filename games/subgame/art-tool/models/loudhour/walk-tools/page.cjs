// Exercise the actual offline bootstrap, lazy script requests and input handlers.
// This is a DOM stub, so it cannot check CSS layout or physical pointer handling.
const {createCanvas,Image}=require('./canvas.cjs');
const fs=require('fs'), assert=require('node:assert/strict');
const html=fs.readFileSync('out/index.html','utf8');
const events={},nodes={},files=[];
function element(tag) {
  const node=tag==='canvas'?createCanvas(1,1):{};
  return Object.assign(node,{children:[],firstElementChild:{},lastElementChild:{},
    setAttribute(k,v){this[k]=v;},removeAttribute(k){delete this[k];},
    appendChild(child){this.children.push(child);},classList:{add(){},remove(){}},setPointerCapture(){},
    dataset:{},style:{}});
}
for(const [,tag,id,attrs] of html.matchAll(/<(\w+)[^>]*? id="(\w+)"([^>]*)>/g)){
  const node=nodes[id]=element(tag);
  for(const [,k,v] of attrs.matchAll(/(width|height)="(\d+)"/g))node[k]=Number(v);
}
for(const [,id] of html.matchAll(/<canvas width="54" height="24" id="(\w+)"/g))nodes[id]=createCanvas(54,24);
const buttons=[...html.matchAll(/data-key="(\w+)"/g)].map(([,key])=>{
  const b=element('button');b.dataset.key=key;return b;
});
const listen=(key,fn)=>events[key]=fn;
let tick;
Object.assign(globalThis,{
  addEventListener:listen,requestAnimationFrame(fn){tick=fn;},
  document:{getElementById:id=>nodes[id],querySelectorAll:q=>q==='[data-key]'?buttons:[],
    createElement:element,addEventListener:listen,
    head:{appendChild(s){files.push(s.src);require('../out/'+s.src);s.onload();}}},
  location:{search:'?level=3'},history:{pushState(a,b,url){location.search=url;}},
  Image:class extends Image {
    set src(name) {files.push(name);super.src=fs.readFileSync('out/'+name);}
  }
});
async function ready() {
  for(let i=0;i<1000&&!nodes.loading.hidden;i++) await new Promise(resolve=>setTimeout(resolve,5));
  assert(nodes.loading.hidden,nodes.loadText.textContent);
}
(async()=>{
  for(const [,src] of html.matchAll(/script src="([^"]+)"/g))require('../out/'+src);
  await ready();
  assert.equal(nodes.levels.children.length,8);
  assert.equal(nodes.levels.children[2]['aria-current'],'true');
  assert(!files.find(f=>/level-[1245678]/.test(f)));
  assert.equal(nodes.screen.width,1920);assert.equal(nodes.screen.height,1080);
  await nodes.levels.children[0].onclick();await ready();
  tick(0);tick(16);
  fs.writeFileSync('check/harbour.png',nodes.screen.toBuffer('image/png'));
  const down=code=>events.keydown({code,preventDefault(){}});
  // Observe the pose the page actually submits after keyboard and touch events.
  const pose=Walk.pose;
  let drawn;
  Walk.pose=(h,t)=>drawn=pose(h,t);
  down('ArrowDown');tick(26);
  assert.equal(drawn.u.angle,90);
  assert.equal(drawn.f,Walk.common.rosa.movements.stand.frames[0]);
  down('KeyS');tick(36);
  assert.equal(drawn.u.angle,90);
  assert.equal(drawn.f,Walk.common.rosa.movements.crouch.frames[0]);
  events.blur();
  const touch=['crouch','left','up','fire'].map(key=>buttons.find(b=>b.dataset.key===key));
  touch.forEach((b,pointerId)=>b.onpointerdown({pointerId,preventDefault(){}}));
  tick(46);
  assert.equal(drawn.u.angle,-45);assert(drawn.mx<0);
  assert(Walk.common.rosa.movements['crouch-walk'].frames.includes(drawn.f));
  touch.forEach((b,pointerId)=>b.onpointerup({pointerId}));
  Walk.pose=pose;
  nodes.reset.onclick();tick(50);
  down('Digit6');down('KeyD');down('KeyJ');
  tick(56);
  assert.equal(nodes.weapon.lastElementChild.textContent,'激光枪');
  events.blur();nodes.reset.onclick();
  nodes.speed.onclick();
  const right=buttons.find(b=>b.dataset.key==='right');
  right.onpointerdown({pointerId:123,preventDefault(){}});
  for(let i=1;i<=173;i++) tick(100*i);
  assert.equal(nodes.percent.textContent,'100%');
  assert.equal(nodes.finish.hidden,false);
  assert.match(nodes.finish.firstElementChild.textContent,/本关结束/);
  right.onpointerup({pointerId:123});
  await nodes.next.onclick();await ready();assert.equal(location.search,'?level=2');
  assert.equal(nodes.percent.textContent,'0%');
  const jumps=[7,5,4,6,8].map(id=>nodes.levels.children[id-1].onclick());
  await Promise.all(jumps);await ready();
  assert.equal(nodes.levels.children[7]['aria-current'],'true');
  assert.equal(location.search,'?level=8');
  assert(!files.some(f=>f.includes('..')||f.includes('://')));
  console.log('Page OK: direct URL, lazy assets, keyboard, reset, pointer, fast finish, next, rapid switching.');
})();
