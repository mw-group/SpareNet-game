(function(W) {
  'use strict';
  const $=id=>document.getElementById(id);
  const canvas=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h});
  const pad2=n=>String(n).padStart(2,'0');
  const clock=t=>pad2(Math.floor(t/60))+':'+pad2(Math.floor(t%60))+'.'+Math.floor(t*10)%10;
  const keys={KeyA:'left',KeyD:'right',KeyS:'crouch',ArrowLeft:'left',ArrowRight:'right',
    ArrowUp:'up',ArrowDown:'down',Space:'jump',KeyJ:'fire',KeyK:'throw',KeyU:'strike',KeyL:'dash'};
  const held=new Map(), pending=new Set(), scripts={}, images={};
  let game,paint,selected,request=0,lastTime,weapon=-1,switchTo=0,fast=false;
  W.data={};
  function press(id,action) {
    if(!held.has(id)) pending.add(action);
    held.set(id,action);
  }
  function releaseAll() {
    held.clear();pending.clear();switchTo=0;
    document.querySelectorAll('.held').forEach(el=>el.classList.remove('held'));
  }
  addEventListener('keydown',event=>{
    if(event.altKey||event.metaKey||event.ctrlKey) return;
    if(/^Digit[1-8]$/.test(event.code)) switchTo=Number(event.code.slice(-1));
    if(!keys[event.code]) return;
    event.preventDefault();
    if(!event.repeat) press(event.code,keys[event.code]);
  });
  addEventListener('keyup',event=>held.delete(event.code));
  addEventListener('blur',releaseAll);
  document.addEventListener('visibilitychange',()=>{releaseAll();lastTime=undefined;});
  for(const button of document.querySelectorAll('[data-key]')) {
    button.onpointerdown=e=>{
      e.preventDefault();button.setPointerCapture(e.pointerId);
      press(e.pointerId,button.dataset.key); button.classList.add('held');
    };
    button.onpointerup=button.onpointercancel=button.onlostpointercapture=e=>{
      held.delete(e.pointerId);
      button.classList.remove('held');
    };
    button.oncontextmenu=e=>e.preventDefault();
  }
  $('switch').onclick=()=>{if(game) switchTo=(game.hero.weapon+1)%8+1;};
  $('speed').onclick=()=>{
    fast=!fast;
    if(game) game.fast=fast;
    $('speed').setAttribute('aria-pressed',String(fast));
  };
  $('full').onclick=async()=>{
    try {
      if(document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch(e) {console.warn(e);}
  };
  if(!document.fullscreenEnabled) $('full').hidden=true;
  $('reset').onclick=()=>game?restart(game.level):choose(selected);
  $('next').onclick=()=>choose(selected%8+1,true);
  function script(id) {
    if(W.data[id]) return Promise.resolve();
    return scripts[id]??=new Promise((resolve,reject)=>{
      const s=document.createElement('script');
      s.src='data/level-'+id+'.js';
      s.onload=resolve;
      s.onerror=()=>{delete scripts[id];reject(Error('读取关卡失败 '+id));};
      document.head.appendChild(s);
    });
  }
  function image(file) {
    return new Promise((resolve,reject)=>{
      const img=new Image();
      img.onload=()=>resolve(img);
      img.onerror=()=>reject(Error('找不到图片 '+file));
      img.src='data/'+file;
    });
  }
  async function choose(id,update=false) {
    const token=++request;
    selected=id;game=null;paint=null;
    releaseAll();
    if(update && levelFromURL()!==id) {
      try { history.pushState(null,'','?level='+id); }
      catch { /* Some browsers restrict History API on file URLs. */ }
    }
    [...$('levels').children].forEach((el,i)=>{
      if(id===i+1) el.setAttribute('aria-current','true');
      else el.removeAttribute('aria-current');
    });
    $('finish').hidden=$('fork').hidden=true;
    $('loading').hidden=false;
    const report=n=>{
      $('loaded').style.width=n+'%';
      $('loadText').textContent='正在装载　'+W.levelNames[id-1]+'　'+n+'%';
    };
    report(0);
    try {
      await script(id);
      if(token!==request) return;
      const level=W.decode(W.data[id]);
      if(level.errors.length) throw Error('无法放置素材 '+level.errors.join(' / '));
      const files=[...W.common.files,...level.files];
      let count=0;
      await Promise.all(files.map(async file=>{
        const img=images[file]||await image(file);
        if(token!==request) return;
        images[file]=img;
        if(file==='rosa/upper.png') $('portrait').getContext('2d').drawImage(img,36,48,54,34,0,0,54,34);
        report(Math.floor(++count*100/files.length));
      }));
      if(token!==request) return;
      for(const file of Object.keys(images)) if(!files.includes(file)) delete images[file];
      paint=W.renderer($('screen'),images,canvas);
      restart(level);
    } catch(error) {
      if(token===request) $('loadText').textContent=error.message;
      console.error(error);
    }
  }
  function restart(level) {
    releaseAll(); game=new W.Game(level);game.fast=fast;
    weapon=-1;lastTime=undefined;
    $('finish').hidden=$('loading').hidden=true;
    paint(game);display();
  }
  function display() {
    const h=game.hero;
    const percent=W.clamp((h.x-game.start)/(game.end-game.start)*100,0,100);
    $('progress').style.width=percent.toFixed(2)+'%';
    const label=Math.floor(percent)+'%', stamp=clock(game.elapsed);
    if($('percent').textContent!==label) $('percent').textContent=label;
    if($('time').textContent!==stamp) $('time').textContent=stamp;
    if(weapon!==h.weapon) {
      weapon=h.weapon;
      const c=$('gun').getContext('2d'),gun=W.common.rosa.guns[weapon];
      c.clearRect(0,0,54,24);
      c.drawImage(images['rosa/guns.png'],gun.rect[0]+56,gun.rect[1]+53,54,24,0,0,54,24);
      $('weapon').lastElementChild.textContent=W.weaponNames[weapon];
    }
    const fork=$('fork'),hide=selected!==8 || h.x<310 || h.x>860;
    if(fork.hidden!==hide) fork.hidden=hide;
    if(!hide) {
      const tip=game.cellar?'已进入地窖　按 ↑ 返回花园':'前方岔路　按住 ↓ 进入地窖，直行穿过花园';
      if(fork.textContent!==tip) fork.textContent=tip;
    }
    if(game.finished) {
      $('finish').firstElementChild.textContent=W.levelNames[selected-1]+' · 本关结束　'+clock(game.elapsed);
      $('next').textContent=selected===8?'回到第一关':'下一关　▶';
      $('finish').hidden=false;
    }
  }
  function tick(now) {
    const dt=lastTime===undefined?0:Math.min((now-lastTime)/1000,.10);
    lastTime=now;
    if(game&&!game.finished&&dt>0&&!document.hidden) {
      const input={weapon:switchTo};
      for(const key of held.values()) input[key]=true;
      for(const key of pending) input[key]=true;
      pending.clear();switchTo=0;
      game.step(dt,input);
      paint(game);
      display();
    }
    requestAnimationFrame(tick);
  }
  function levelFromURL() {
    const id=Number(new URLSearchParams(location.search).get('level'));
    return Number.isInteger(id)&&id>=1&&id<=8?id:1;
  }
  W.levelNames.forEach((name,index)=>{
    const button=document.createElement('button');
    button.innerHTML='<b>'+pad2(index+1)+'</b>'+name;
    button.onclick=()=>choose(index+1,true);
    $('levels').appendChild(button);
  });
  addEventListener('popstate',()=>choose(levelFromURL()));
  choose(levelFromURL());
  requestAnimationFrame(tick);
})(globalThis.Walk);
