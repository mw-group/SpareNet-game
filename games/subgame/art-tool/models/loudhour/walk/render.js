(function(W){
  'use strict';
  const {frameIndex}=W;
  function blit(c,img,rect,x=0,y=0) {
    c.drawImage(img,...rect,x,y,rect[2],rect[3]);
  }
  function heroSprite(c,images,h,t) {
    const moves=W.common.rosa.movements;
    const flight=h.floor?.kind==='flight', swim=h.floor?.kind==='swim';
    const whole=h.hurt>0?'hurt':h.action==='special'?'special':h.ladder?'ladder':
      !h.action && h.fire>.21 && (flight?'ride':swim?'swim':
        h.jumps===2 && h.air<.61?'double-jump':h.rest>4.5?'idle-joke':'');
    c.clearRect(0,0,160,128);
    if(whole) {
      const age=whole==='special'?h.act:whole==='hurt'?.17-h.hurt:whole==='idle-joke'?h.rest-4.5:
        whole==='ladder'?h.stride:whole==='double-jump'?h.air:t;
      const clip=moves[whole];
      blit(c,images['rosa/whole.png'],clip.frames[frameIndex(clip,age)].rect);
      return;
    }
    const {lower,lowerRect,u,rect,cover,atlas,x,y,ox,oy}=W.pose(h,t);
    const upper=images['rosa/'+atlas+'.png'];
    blit(c,images['rosa/'+lower],lowerRect);
    blit(c,upper,rect,x,y);
    if(u.hold) {
      // Use the viewer's grip-centred drawings without their baked-in flash.
      const cell=W.common.angles[h.weapon+'/'+u.angle];
      blit(c,images['rosa/angles.png'],[cell%16*96,Math.floor(cell/16)*96,96,96],
        u.hand[0]+x+ox-48,u.hand[1]+y+oy-48);
      const [cx,cy,width,height]=cover;
      blit(c,upper,[rect[0]+cx,rect[1]+cy,width,height],x+cx,y+cy);
    }
    blit(c,images['rosa/hand.png'],u.handRect,x+ox,y+oy);
  }
  function fx(c,images,name,x,y,age,row=0,flip=false) {
    const a=W.common.fx[name];
    let ms=age*1000;
    if(ms<0) return;
    if(a.loop) ms%=a.ms.reduce((s,v)=>s+v,0);
    let idx=0;
    while(idx<a.frames && ms>=a.ms[idx]) ms-=a.ms[idx++];
    idx=Math.min(idx,a.frames-1);
    const [w,h]=a.cell, [ox,oy]=a.anchor;
    const col=a.columns?idx%a.columns:idx;
    const r=a.columns?Math.floor(idx/a.columns):a.directions>1?row:0;
    if(flip){c.save();c.translate(x,y);c.scale(-1,1);}
    c.drawImage(images[a.file],col*w,r*h,w,h,flip?-ox:x-ox,flip?-oy:y-oy,w,h);
    if(flip)c.restore();
  }
  function machine(c,images,e,x,y,t) {
    const {animations:a,cell:[w,h],columns,origin,file}=e.art;
    const clip=e.hp<=0?a.breakup:e.hp<5?a.damaged:a.drive||a.bob||a.walk||a.fly||a.rotors||a.aim;
    const clock=e.hp>0?t:t-e.died;
    let i=Math.floor(clock*clip.fps);
    if(e.hp<=0 && i>=clip.frames.length) return;
    if(!clip.loop&&e.hp>0) i=Math.floor((.5+.49*Math.sin(t))*clip.frames.length);
    const idx=clip.frames[i%clip.frames.length];
    c.drawImage(images[file],idx%columns*w,Math.floor(idx/columns)*h,w,h,x-origin[0],y-origin[1],w,h);
  }
  function boss(c,images,e,x,y,t,snap) {
    const {art,stage}=e;
    const [w,h]=art.size;
    x-=Math.round(w/2);y-=h;
    if(stage>0) {
      c.drawImage(images[art.states[stage]],x,y);
      if(stage===1) fx(c,images,'smoke_small',x+Math.floor(w*.59),y+Math.floor(h*.4),t);
      return;
    }
    // Parts use absolute rest coordinates in both boss formats. Subtle translation
    // leaves the treads planted while the crew, vents and barrels drift out of phase.
    const pulse=Math.sin(t*2.7);
    for (const part of art.parts) {
      const {rect,xy,motion}=part;
      let dx=0,dy=0;
      if(/lean|heave|rock|vent|pitch|nod|talk|shout|pulse|lift|sway|stoke|flutter|blink|argue|bob|rise|duck|swing|pump|flap|compress/.test(motion))
        dy=snap(1.4*pulse);
      if(/recoil|slide|traverse|steer|pull|spin|ram|curl|grip|extend/.test(motion))
        dx=snap(Math.sin(t*2.3+xy[1]*.02)*1.2);
      if(art.key==='red-kestrel'||art.key==='still-cloud') dy+=snap(3*Math.sin(t*1.5));
      blit(c,images[art.atlas],rect,x+xy[0]+dx,y+xy[1]+dy);
    }
  }
  W.renderer=function(canvas,images,createCanvas) {
    const c=canvas.getContext('2d'),s=canvas.width/640;
    const actor=createCanvas(160,128),pen=actor.getContext('2d');
    c.imageSmoothingEnabled=pen.imageSmoothingEnabled=false;
    const snap=n=>Math.round(s*n)/s;
    return function paint(g) {
      const {level,hero:h,time:t,camera}=g;
      c.setTransform(s,0,0,s,0,0);
      W.paintMap(c,images,level,camera.x,t,s,g,false,g.cellar);
      const screen=x=>snap(x-camera.x), row=y=>snap(y+camera.rise);
      for (const type of ['boss','machine','soldier']) for(const e of g.enemies) {
        if(e.type!==type||e.gone||!W.visibleEnemy(g,e)) continue;
        const x=screen(e.x),y=row(e.y);
        if(x+e.w/2<-125 || x-e.w/2>765) continue;
        if(type==='machine') machine(c,images,e,x,y,t);
        if(type==='boss') boss(c,images,e,x,y,t,snap);
        if(type==='soldier') {
          const clip=e.art.animations[e.mode];
          const frame=clip.frames[frameIndex(clip,e.age)];
          c.save();
          c.translate(x,y); c.scale(-e.face,1);
          blit(c,images[e.art.file],frame.rect,-e.art.origin[0],-e.art.origin[1]);
          c.restore();
        }
      }
      const x=screen(h.x),y=row(h.drawY);
      heroSprite(pen,images,h,t);
      if(h.floor && !['swim','flight'].includes(h.floor.kind)){
        c.fillStyle='rgba(31,18,46,.52)';
        c.fillRect(x-16,y,33,2);
      }
      // Mirror about the centre of pixel 72, keeping the muzzle on its socket.
      c.save();c.translate(x+(h.face<0?1:0),y);c.scale(h.face,1);
      c.drawImage(actor,-72,-116);c.restore();
      if (h.floor?.kind==='swim') fx(c,images,'wade',x,y-6,t);
      W.paintMap(c,images,level,camera.x,t,s,g,true,g.cellar);
      for(const e of g.effects) fx(c,images,e.name,screen(e.x),row(e.y),e.age,e.row,e.flip);
      for(const b of g.shots) if(b.kind!=='foe') fx(c,images,b.kind==='bounce'?'bounce':b.kind+'_flight',
        screen(b.x),row(b.y),b.age,b.row);
      for(const b of g.shots) if(b.kind==='foe') fx(c,images,'foe_rifle',screen(b.x),row(b.y),b.age);
    };
  };
})(globalThis.Walk);
