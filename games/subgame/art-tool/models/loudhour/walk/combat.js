(function(W) {
  'use strict';
  const {clamp,heightAt}=W;
  const weapons=[
    // effect name, seconds between shots, speed, damage, useful range
    ['pistol',.19,565,1,460], ['hmg',.083,670,1,510], ['shotgun',.50,545,2,205],
    ['flame',.116,210,2,119], ['rocket',.61,235,8,540], ['laser',.154,0,2,480],
    ['grenade',.54,338,6,470], ['sniper',.73,1290,15,620]
  ];
  W.weaponNames=['手枪','重机枪','霰弹枪','喷火器','火箭筒','激光枪','榴弹枪','狙击炮'];
  function duration(clip) {
    return clip.durationMs ??= clip.frames.reduce((sum,v)=>sum+v.ms,0);
  }
  W.frameIndex=function(clip,seconds) {
    let ms=Math.max(0,seconds*1000);
    if(clip.loop) ms%=duration(clip);
    for (let i=0;i<clip.frames.length;i++) if((ms-=clip.frames[i].ms)<0) return i;
    return clip.frames.length-1;
  };
  const directions={'-90':'up','-45':'up-slant',0:'forward',45:'down-slant',90:'down'};
  const transitions={'-67.5':'up-upper','-22.5':'up-lower',22.5:'down-upper',67.5:'down-lower'};
  W.pose=function(h,t) {
    const {movements:m,guns}=W.common.rosa;
    const gun=guns[h.weapon];
    const legs=!h.floor ? (h.vy<-225?'jump-up':h.vy>115?'fall':'air') :
      h.crouch?(h.dir?'crouch-walk':'crouch'):h.dir?'run':'stand';
    // Use the same clock for the leg cel and the boot within it. Account for
    // accumulated time just below a boundary such as 59.99999999999999 ms.
    const stride=h.stride+1e-9;
    const index=W.frameIndex(m[legs],!h.floor?h.air:h.dir?stride:t);
    const base=m[legs].frames[index];
    const dir=h.crouch&&!h.aim?'crouch':directions[h.aim];
    const shot=gun.hold+'-fire-'+dir;
    const gesture=h.action && h.action!=='special';
    const shooting=h.fire*1000<duration(m[shot]);
    let top=gun.hold+'-aim-'+dir;
    if(gesture) top=h.action;
    else if(shooting) top=shot;
    else if(h.between && t-h.aimAt<.05) top=gun.hold+'-between-'+transitions[h.between];
    else if(!h.dir&&!h.crouch&&!h.aim&&h.floor) top=gun.hold+'-calm-breath';
    const u=m[top].frames[W.frameIndex(m[top],gesture?h.act:shooting?h.fire:t)];
    // Recoil changes both the standing legs and the hip used by every layer.
    const f=base.braces?.[u.brace]||base;
    const run=legs==='run'&&u.runRects, follow=u.follow?.[legs]?.[index];
    const rect=run?run[index]:follow?.rect||u.rect;
    const [ox,oy]=run?u.runOffset:follow?.offset||[0,0];
    const cover=run?u.runOverGun[index]:follow?.overGun||u.overGun;
    const head=run?u.runHeads[index]:follow?.head||u.head;
    const x=f.hip[0]-u.hip[0],y=f.hip[1]-u.hip[1];
    const muzzle=u.muzzles?.[gun.name]||u.hand;
    let lower=f.file||'legs.png',lowerRect=f.rect;
    if(legs==='run' && f.plant) {
      // Each planted leg has nine drawings, one per native pixel of travel.
      let ms=stride*1000%duration(m.run),row=0;
      for(let i=0;i<index;i++) {
        ms-=m.run.frames[i].ms;
        if(m.run.frames[i].plant) row++;
      }
      const column=clamp(Math.floor(ms*W.common.rosa.runSpeed/1000),0,8);
      lower='contact.png';
      lowerRect=[column*160,row*128,160,128];
    }
    return {f,gun,lower,lowerRect,u,rect,cover,head,x,y,ox,oy,atlas:run||follow?'travel':'upper',
      mx:(muzzle[0]+x+ox-72)*h.face,my:muzzle[1]+y+oy-116};
  };

  const actions={rifleman:'shoot',sergeant:'command',shield:'peek_shoot',grenadier:'throw',bazooka:'fire'};
  const aliases={rifle:'rifleman',officer:'sergeant',sabre:'sergeant',rocket:'bazooka',launcher:'bazooka',
    grenade:'grenadier','gun crew':'gun-crew'};
  function squads(g) {
    const {m,id,soldiers}=g.level, list=Object.keys(soldiers);
    const result=[];
    function add(x,y,key,route) {
      const unit=soldiers[key]?key:list[result.length%list.length];
      const cellar=route==='cellar'&&id===8;
      let line=g.nearest(x,y,cellar);
      if(!line || Math.abs(heightAt(line,x)-y)>45 || line.kind==='flight') {
        line=g.lines.filter(l=>l.x<=x+130 && l.end>x-130 && W.onRoute(l,cellar,x) && l.kind!=='flight')
          .sort((a,b)=>Math.abs(a.y-y)-Math.abs(b.y-y))[0];
        if(!line) return;
        x=clamp(x,line.x+12,line.end-12);
      }
      const i=result.length;
      result.push({type:'soldier',key:unit,art:soldiers[unit],x,y:heightAt(line,x),base:x,line,
        route:id===8?route:undefined,face:-1,mode:'wait',age:i*.37,phase:i*2.4,
        hp:unit==='shield'?3:1,max:3,w:unit==='gun-crew'?82:36,h:50});
    }
    if(id===2) {
      for(const fight of m.encounters)
        for(const e of fight.spawns) add(e.x+19,e.y,aliases[e.actor]||e.actor);
    } else {
      const encounters=m.fights||m.events.filter(e=>(e.type||e.kind)==='fight');
      encounters.forEach((e,i)=>{
        const zone=e.ground || (Array.isArray(e)?e:e.left!=null?[e.left,e.right]:null);
        const center=zone?(zone[0]+zone[1])/2:e.x??e.at[0];
        const y=e.floor??e.y??e.at?.[1]??(id===4?256:288);
        if(id===6&&center===5760) return; // The open sky has no infantry ledge.
        const count=encounters.length>=11 ? 2 : 3;
        for(let j=0;j<count;j++) {
          const x=center+(j-(count-1)/2)*(zone?Math.min(97,(zone[1]-zone[0])/4):76);
          const kind=e.foes?.[j];
          const high=(id===3&&(i===3||i===4)&&j!==1) ||
            (id===4&&center>=2272&&center<6470&&j===0) || (id===8&&j===0&&center<4200);
          add(x,high?145:y,aliases[kind]||kind,e.route);
        }
      });
    }
    return result;
  }
  W.populate=function(g) {
    const l=g.level;
    g.replaced=new Set([[],['battleship'],['bombard'],['mudskipper'],[],['tank','auger','turret-step'],
      ['dread-bell','wind-maiden'],[],[]][l.id]);
    const machines=l.machines.map(art=>({type:'machine',art,key:art.key,x:art.x,y:art.y,
      w:127,h:85,base:art.x,hp:9,max:9}));
    const bosses=l.bosses.map((art,i)=>({type:'boss',key:art.key,art,x:art.x,y:art.y,
      w:art.size[0],h:art.size[1],max:i?32:16,hp:i?32:16,stage:0}));
    const props=l.pieces.filter(p=>p.break).map(p=>({type:'prop',x:p.x+p.w/2,y:p.y+p.h,
      w:Math.min(44,p.w),h:Math.min(50,p.h),piece:p,hp:1,route:l.id===8?p.route:undefined}));
    g.enemies=[...squads(g),...machines,...bosses,...props];
  };
  function visible(g,e) {
    return !e.route || W.onRoute(e,g.cellar,e.x);
  }
  W.visibleEnemy=visible;
  function effect(g,name,x,y,row=0,delay=0,flip=false) {
    const art=W.common.fx[name];
    const end=art.ms.reduce((a,b)=>a+b,0)/1000;
    const e={name,x,y,row,age:-delay,end,flip};
    g.effects.push(e);
    return e;
  }
  W.effect=effect;
  function damage(g,e,amount,kind,x,y) {
    if(e.hp<=0) return;
    e.hp-=amount;
    if(e.hp<=0) e.died=g.time;
    if(e.type==='soldier') {
      e.age=0;
      e.mode=e.hp>0?'hit':kind==='flame'?'burn':kind==='boom'?'blast':
        (e.art.animations.knockback?'knockback':'thrown');
      e.push=Math.sign(e.x-g.hero.x)||1;
    }
    if(e.type==='boss') {
      const stage=e.hp<=0?2:e.hp<=e.max/2?1:0;
      if(stage>e.stage) {
        e.stage=stage;
        const focus=clamp(x,e.x-e.w*.32,e.x+e.w*.32);
        const spread=Math.min(135,e.w*.28);
        for(let j=-1;j<=1;j++) effect(g,'blast_car',focus+j*spread,e.y-12-Math.abs(j)*34,0,(j+1)*.12);
        if(stage===2) effect(g,e.h>180?'blast_boss_a':'blast_machine',focus,e.y,0,.14);
      }
    }
    if(e.type==='machine'&&e.hp<=0) effect(g,'blast_machine',e.x,e.y);
    if(e.type==='prop'&&e.hp<=0) {
      g.broken.set(e.piece,g.time);
      if(/barrel|fuel|munitions/.test(e.piece.key)) explode(g,e.x,e.y-12,88,7);
      else effect(g,'blast_crate',e.x,e.y);
    }
  }
  function distance(e,x,y) {
    return Math.hypot(Math.max(0,Math.abs(e.x-x)-e.w*.48),Math.max(0,y-e.y,e.y-e.h-y));
  }
  function explode(g,x,y,r,amount) {
    effect(g,'blast_car',x,y+25);
    for (const e of g.enemies) if(e.hp>0 && visible(g,e) && distance(e,x,y)<r)
      damage(g,e,amount,'boom',x,y);
  }
  function soldier(g,e,dt) {
    const h=g.hero,d=h.x-e.x,range=Math.abs(d),a=e.art.animations;
    const change=mode=>{e.mode=mode;e.age=0;};
    const old=e.age;
    e.age+=dt;
    if(e.hp<=0) {
      if(e.mode!=='burn') e.x+=dt*e.push*Math.max(0,117-165*e.age);
      if(e.age*1000>duration(a[e.mode])) e.gone=true;
      return;
    }
    if(range>600) return;
    const ferry=e.line.kind==='ferry'?W.ferryShift(h.x):0;
    if(e.line.kind==='ferry') {
      e.x+=ferry-(e.shift||0);
      e.shift=ferry;
    }
    e.y=heightAt(e.line,e.x,g.time);
    const attack=actions[e.key]||'attack';
    if(e.mode==='wait'||e.mode==='walk') {
      const walk=Math.sin(g.time*1.21+e.phase);
      if (walk>0) {
        e.x=clamp(e.base+walk*21+ferry,e.line.x+1,e.line.end-1);
        e.face=Math.cos(g.time*1.21+e.phase)>0?1:-1;
      }
      e.mode=walk>0?'walk':'wait';
      if(g.started && range<336 && (e.next||0)<=g.time) {
        e.face=d<0?-1:1;
        change('notice');
      }
    } else if(e.mode==='notice'||e.mode==='hit') {
      if(e.age*1000>=duration(a[e.mode])) change(attack);
    } else {
      const clip=a[e.mode];
      for(const idx of clip.shotFrames||[clip.shotFrame]) {
        if(idx==null) continue;
        const at=clip.frames.slice(0,idx).reduce((s,f)=>s+f.ms,0)/1000;
        if(old>=at || e.age<at) continue;
        const [ox,oy]=e.art.origin;
        const [mx,my]=clip.frames[idx].muzzle||clip.muzzle||[ox-29,oy-32];
        const x=e.x+(ox-mx)*e.face,y=e.y+my-oy;
        const angle=Math.atan2(h.y-30-y,h.x-x);
        if((h.x-x)*e.face>0) g.shots.push({kind:'foe',x,y,vx:123*Math.cos(angle),vy:123*Math.sin(angle),age:0,life:3.8});
      }
      if(e.age*1000>=duration(clip)) { change('wait');e.next=g.time+1.55; }
    }
  }
  function updateEnemies(g,dt) {
    for(const e of g.enemies) {
      if(e.gone||!visible(g,e)) continue;
      if(e.type==='soldier') soldier(g,e,dt);
      if(e.key==='red-kestrel' && !e.stage) {
        // Bank just above the player's wing as the two aeroplanes pass.
        const separation=(e.x-g.hero.x)/260;
        e.y=e.art.y-16*Math.max(0,1-separation*separation);
      }
      if(e.type==='machine'&&e.hp>0) {
        if(e.art.animations.drive||e.key==='steam-walker') e.x=e.base-32*Math.sin(g.time*.66);
        if(e.key==='fighter'||e.key==='transport') {
          e.y=e.art.y+8*Math.sin(g.time*2);
          e.x=e.base+126*Math.cos(g.time*.87);
        }
      }
    }
  }

  function contact(g,b) {
    for(const e of g.enemies) {
      if(e.hp<=0 || !visible(g,e) || b.hits.has(e) || distance(e,b.x,b.y)>(b.kind==='flame'?18:4)) continue;
      b.hits.add(e);
      const soft=e.type==='soldier';
      if(b.kind!=='bounce') effect(g,b.kind+(soft?'_soft':'_iron'),b.x,b.y,0,0,b.vx<0);
      if(b.bomb) {explode(g,b.x,b.y,85,b.damage);return true;}
      damage(g,e,b.damage,b.kind,b.x,b.y);
      if(!b.pierce) return true;
    }
    return false;
  }
  function shoot(g) {
    const h=g.hero;
    const [kind,cool,speed,damage,range]=weapons[h.weapon];
    h.fire=0;h.cool=cool;
    const pose=W.pose(h,g.time), x=h.x+pose.mx,y=h.drawY+pose.my;
    const dir=W.mod(h.face>0?h.aim/45:4-h.aim/45,8);
    // Flash and beam move with the gun during recoil. Bullets and impacts
    // stay in world coordinates after leaving the muzzle.
    const mount=h.mount={weapon:h.weapon,aim:h.aim,face:h.face};
    function attached(name,dx=0,dy=0) {
      const e=effect(g,name,x+dx,y+dy,dir);
      e.mount=mount;e.dx=dx;e.dy=dy;
    }
    attached(kind+'_muzzle');
    const n=kind==='shotgun'?6:1;
    for(let j=0;j<n;j++) {
      const rad=dir*Math.PI/4+(j-(n-1)*.5)*.086;
      const b={kind,x,y,row:dir,age:0,vx:speed*Math.cos(rad),vy:speed*Math.sin(rad),life:range/speed,
        damage,hits:new Set(),pierce:['flame','laser','sniper'].includes(kind),
        bomb:kind==='rocket'||kind==='grenade'};
      if(kind==='grenade') {
        // Keep the existing lob except when firing down through a platform.
        if(h.aim<=0) b.vy-=147;
        b.gravity=567;
      }
      if(kind==='laser') {
        const [dx,dy]=W.common.fx.laser_middle.step_xy[dir];
        for(let k=0;k<21;k++) {
          attached('laser_'+(k===0?'start':k===20?'end':'middle'),k*dx,k*dy);
          contact(g,b); b.x+=dx;b.y+=dy;
        }
      } else g.shots.push(b);
    }
  }
  function weaponsStep(g,dt,k) {
    const h=g.hero;
    h.cool-=dt;h.fire+=dt;h.immune-=dt;h.hurt-=dt;
    if(!h.action&&!h.ladder) {
      if(k.throw&&!g.last.throw) h.action=h.crouch?'throw-crouch':'throw';
      else if(k.strike&&!g.last.strike) h.action='strike';
      if(h.action) h.act=0;
    }
    if(h.action) {
      const clip=W.common.rosa.movements[h.action],old=h.act;
      h.act+=dt;
      if(h.action==='special'&&old===0) effect(g,'dash_rosa',h.x,h.y,0,0,h.face<0);
      if(h.action==='strike' && old<.16 && h.act>=.16) {
        const x=h.x+h.face*44,y=h.y-34;
        effect(g,'melee_straight',x,y,0,0,h.face<0);
        for(const e of g.enemies) if(visible(g,e)&&distance(e,x,y)<35) damage(g,e,4,'strike',x,y);
      }
      const release=h.action==='throw'?.29:.21;
      if(h.action.startsWith('throw') && old<release&&h.act>=release) {
        const pose=W.pose(h,g.time);
        g.shots.push({kind:'bounce',x:h.x+pose.mx,y:h.drawY+pose.my,vx:242*h.face,vy:-235,
          gravity:633,life:1.36,damage:8,age:0,bomb:true,hits:new Set()});
      }
      if(h.act*1000>=duration(clip)) {h.action='';h.act=0;}
    } else if(k.fire && h.cool<=0 && !h.ladder) shoot(g);
    h.rest=h.action||k.fire||h.dir||h.aim||h.crouch||!h.floor?0:h.rest+dt;
    if(h.rest>4.5+duration(W.common.rosa.movements['idle-joke'])/1000)h.rest=0;
  }
  function advance(g,b,dt) {
    const h=g.hero;
    b.age+=dt;
    if(b.kind==='rocket') {
      const accel=1+dt*1.63;
      b.vx*=accel;b.vy*=accel;
      if((b.age*22|0)!==((b.age-dt)*22|0)) effect(g,'rocket_trail',b.x,b.y,b.row);
    }
    if(b.gravity) b.vy+=b.gravity*dt;
    b.x+=b.vx*dt;b.y+=b.vy*dt;
    if(b.kind==='foe') {
      if(Math.abs(h.x-b.x)<14 && b.y>h.y-(h.crouch?30:53)&&b.y<h.y) {
        if(h.immune<=0) {h.hurt=.17;h.immune=1.35;}
        return false;
      }
    } else {
      if(contact(g,b)) return false;
      if(b.gravity && b.vy>0) {
        const ground=g.at(b.x).find(l=>{
          const y=heightAt(l,b.x,g.time);
          return b.y>=y-3 && b.y-b.vy*dt<y-3;
        });
        if(ground) {
          if(b.kind==='bounce'&&!b.bounced) {
            b.bounced=true;b.vy*=-.51;b.vx*=.78;
          } else {explode(g,b.x,b.y,85,b.damage);return false;}
        }
      }
    }
    if(b.age>=b.life || b.y>377 || b.y<-40 || Math.abs(b.x-h.x)>840) {
      if(b.bomb&&b.y<360)explode(g,b.x,b.y,83,b.damage);
      return false;
    }
    return true;
  }
  W.combat=function(g,dt,keys) {
    updateEnemies(g,dt);
    weaponsStep(g,dt,keys);
    g.shots=g.shots.filter(b=>advance(g,b,dt));
    const h=g.hero;
    let pose;
    g.effects=g.effects.filter(e=>{
      if((e.age+=dt)>=e.end) return false;
      if(e.mount) {
        const m=e.mount;
        if(m!==h.mount || m.weapon!==h.weapon || m.face!==h.face || m.aim!==h.aim ||
           h.ladder || h.action || h.hurt>0) return false;
        pose??=W.pose(h,g.time);
        e.x=h.x+pose.mx+e.dx;
        e.y=h.drawY+pose.my+e.dy;
      }
      return true;
    });
  };
})(globalThis.Walk);
