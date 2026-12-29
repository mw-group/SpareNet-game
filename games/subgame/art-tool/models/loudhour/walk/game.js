(function(W){
  'use strict';
  const {heightAt,clamp,onRoute}=W;
  const approach=(x,y,rate,dt)=>x+(y-x)*(1-Math.exp(-dt*rate));
  class Game {
    constructor(level) {
      this.level=level;
      this.time=0; this.elapsed=0; this.started=false; this.finished=false;
      this.camera={x:0,rise:0,look:0};
      this.fast=false; this.cellar=false;
      this.broken=new Map();
      this.effects=[]; this.shots=[]; this.last={};
      Object.assign(this,W.terrain(level));
      const x=level.m.paths?.spawn?.[0] || (level.id===4?76:86);
      const floor=this.nearest(x,310);
      const y=heightAt(floor,x);
      this.camera.rise=clamp((211-y)*.29,0,26);
      this.start=x; this.end=level.width-16;
      this.hero={x,y,drawY:y,vy:0,face:1,dir:0,floor,ladder:null,stride:0,air:0,
        jumpBuffer:0,jumps:0,drop:0,action:'',act:0,immune:0,hurt:0,fire:1,
        weapon:0,aim:0,crouch:false,cool:0,dash:0,rest:0,safe:[x,y,floor],rescues:0};
      W.populate(this);
    }
    at(x,cellar=this.cellar) {
      return this.lines.filter(l=>x>=l.x&&x<l.end&&onRoute(l,cellar,x));
    }
    nearest(x,y,cellar=this.cellar) {
      return this.at(x,cellar).sort((a,b)=>Math.abs(heightAt(a,x,this.time)-y)-Math.abs(heightAt(b,x,this.time)-y))[0];
    }
    hidden(p) {
      // Replace only the map's placeholder combatants, keeping structural scenery.
      if (this.replaced.has(p.key)||this.replaced.has(p.raw.parent)) return true;
      switch(this.level.id) {
        case 1:return p.x>6400 && ['smoke','bow-foam'].includes(p.key);
        case 2:return p.x>6600 && p.key==='smoke';
        case 6:return p.x>5350 && ['propeller','pennant','chain','exhaust','triplane'].includes(p.key);
        default:return false;
      }
    }
    offset(p) {
      const t=this.time,x=this.hero.x;
      if(p.key==='chain-ferry'||p.raw.parent==='chain-ferry') return [W.ferryShift(x),0];
      if(p.key==='lift-cage') return [0,p.raw.travel[1]*(1-Math.cos(t*1.02))/2];
      if(p.raw.railPath) {
        const path=p.raw.railPath;
        const dx=(path[path.length-1][0]-p.x)*(1-Math.cos(t*.29))/2;
        const i=Math.max(1,path.findIndex(q=>q[0]>=p.x+dx));
        const [start,a]=path[i-1], [end,b]=path[i];
        return [dx,a+(b-a)*(p.x+dx-start)/(end-start)-path[0][1]];
      }
      if(p.key==='biplane') {
        const f=W.flight(x); return [f.dx,f.dy];
      }
      if(p.raw.patrol) {
        const [a,b]=p.raw.patrol;
        return [a+W.mod(p.x-a+t*p.raw.velocity[0],b-a)-p.x,0];
      }
      if(/^(gull|swallow|magpie|dragonfly|bat|dove|pigeon|wisp)$/.test(p.key))
        return [Math.sin(t*.47+p.x)*40,Math.sin(t*1.3+p.x)*6];
      if(/^(crab|mouse|rat|hare|frog)$/.test(p.key)) return [Math.sin(t*1.6+p.x)*11,0];
      if(p.key==='fishing-boat'||p.key==='bell-buoy') return [0,Math.sin(t*2)*2];
      return null;
    }
    step(dt,keys={}) {
      if(this.finished) return;
      if(!this.started && Object.values(keys).some(Boolean)) this.started=true;
      // Subdivide long frames for contacts only. Never quantize elapsed distance to a cel.
      const steps=Math.ceil(dt*120);
      for(let i=0;i<steps&&!this.finished;i++) {
        const d=dt/steps;
        this.time+=d;
        if(this.started) this.elapsed+=d;
        this.move(d,keys);
        W.combat(this,d,keys);
        this.follow(d);
        this.last={...keys};
      }
    }
    move(dt,k) {
      const h=this.hero,t=this.time,x=h.x;
      const pressed=key=>k[key]&&!this.last[key];
      const dir=+!!k.right-+!!k.left;
      h.dir=dir;
      if(dir) h.face=dir;
      if(k.weapon && k.weapon-1!==h.weapon) {
        h.weapon=k.weapon-1;
        h.fire=1; // Don't carry the previous weapon's recoil into the new grip.
      }
      if(pressed('dash') && !h.action) { h.dash=.21; h.action='special';h.act=0;h.ladder=null; }
      if(pressed('jump')) h.jumpBuffer=.12;
      h.drop=Math.max(0,h.drop-dt);
      h.jumpBuffer=Math.max(0,h.jumpBuffer-dt);
      h.dash=Math.max(0,h.dash-dt);
      if(this.level.id===8 && x>=505 && x<=860 && !k.jump) {
        if(k.down && !this.cellar && !h.ladder && h.y>265) this.cellar=true;
        if(k.up && this.cellar && x<800) this.cellar=false;
      }
      const climb=+!!k.down-+!!k.up;
      if(!h.ladder && !dir && climb && !h.jumpBuffer && !h.drop && !h.dash && !k.fire && !k.crouch) {
        h.ladder=this.ladders.find(l=>Math.abs((climb>0?l.topX:l.x)-x)<17 && onRoute(l,this.cellar,x) &&
          (climb<0?h.y>l.top+3&&h.y<=l.bottom+12:h.y>=l.top-6&&h.y<l.bottom-4));
      }
      if(h.ladder && (dir||h.jumpBuffer)) {
        h.ladder=null;h.jumps=0;h.drop=.09;
        if(k.down&&h.jumpBuffer) {
          h.jumpBuffer=0;h.jumps=1;h.drop=.2;h.vy=72;
        }
      }
      if(h.ladder) {
        const l=h.ladder;
        h.floor=null;h.vy=0;h.jumps=0;
        h.y+=climb*dt*(this.fast?285:114);
        const atLip=clamp(1-(h.y-l.top)/Math.min(46,l.bottom-l.top),0,1);
        h.x=approach(h.x,l.x+(l.topX-l.x)*atLip,22,dt);
        h.stride+=Math.abs(climb)*dt;
        if(h.y<=l.top || h.y>=l.bottom) {
          const side=climb<0?'top':'bottom', floor=l[side+'Line'];
          if(floor) {
            h.floor=floor; h.x=l[side+'X']; h.y=heightAt(floor,h.x,t);
          }
          h.ladder=null; h.drop=.12;
        }
        h.drawY=h.y;
        return;
      }
      if(h.jumpBuffer && (h.floor || h.jumps<2)) {
        if(k.down && h.floor?.thin) {
          h.drop=.20; h.vy=72; h.y+=1; h.jumps=1;
        } else {
          // On high roofs shorten the arc while preserving the crossing time.
          const room=h.y-59+this.camera.rise;
          h.gravity=clamp(room/(h.jumps?79:103),.26,1);
          h.vy=(h.jumps?-382:-438)*h.gravity; h.jumps++;h.air=0;
          if(h.floor?.kind==='swim') W.effect(this,'splash_small',x,h.y-9);
        }
        h.floor=null; h.jumpBuffer=0;
      }
      h.crouch=!!(k.crouch && h.floor && !h.dash);
      const aim=climb*(dir?45:90);
      if(aim!==h.aim) {
        // Adjacent directions share a single, short in-between drawing.
        h.between=Math.abs(aim-h.aim)===45 ? (aim+h.aim)/2 : 0;
        h.aimAt=t;
        h.aim=aim;
      }
      const swim=h.floor?.kind==='swim';
      const speed=h.dash?458:h.crouch?62.5:swim?112:150;
      const travel=(h.dash?h.face:dir)*speed*(this.fast?3:1)*dt;
      h.x=clamp(x+travel,16,this.end);
      if(dir) h.stride+=Math.abs(travel)/(h.crouch?62.5:150);
      else h.stride=0;
      const surfaces=this.at(h.x);
      const before=h.y;
      if(h.floor) {
        // Follow solid ramps and short changes of step height in either direction.
        const matches=surfaces.filter(s=>{
          const delta=heightAt(s,h.x,t)-before;
          return delta>=-34 && delta<=14 && (!s.thin || h.floor.thin ||
            s.kind==='stair'||s.kind==='flight'||s.kind==='ferry'||this.level.id===7&&s.y===272);
        });
        matches.sort((a,b)=>heightAt(a,h.x,t)-heightAt(b,h.x,t));
        const edge=h.floor;
        h.floor=matches[0]||null;
        if(!h.floor) {
          h.air=0; h.jumps=1;
          // At a broken floor, spring from the last plank on a sustained run.
          // A deliberate drop or a player-initiated jump always wins.
          const gap=!surfaces.some(s=>!s.thin && heightAt(s,h.x,t)>=before &&
            (s.kind!=='swim'||this.level.id===3));
          if(dir && !k.crouch && gap && (!edge.thin || edge.kind==='ferry' ||
              this.level.id===7 && edge.y===272)) h.vy=-419;
        }
      }
      if(!h.floor) {
        h.air+=dt;
        h.vy+=940*(h.gravity||1)*dt;
        h.y+=h.vy*dt;
        if(h.y<58-this.camera.rise) {h.y=58-this.camera.rise;h.vy=Math.max(0,h.vy);}
        if(h.vy>=0) {
          let best=Infinity;
          for(const s of surfaces) {
            if(s.thin&&h.drop>0) continue;
            const y=heightAt(s,h.x,t);
            if(y>=before-3 && y<=h.y && y<best) {best=y;h.floor=s;}
            // Catch a low lip when swimming to shore.
            else if(!s.thin && !h.drop && y<before-3 && h.y-y<40 && y<best) {best=y;h.floor=s;}
          }
          if(h.floor?.kind==='swim') W.effect(this,'splash_small',h.x,best-15);
          else if(h.floor&&h.vy>310) W.effect(this,'dust_land',h.x,best);
        }
      }
      if(h.floor) {
        h.y=heightAt(h.floor,h.x,t);h.gravity=1;h.vy=0;h.jumps=0;
        if(h.floor.kind!=='swim' && h.x>h.floor.x+5 && h.x<h.floor.end-5)
          h.safe=[h.x,h.y,h.floor];
      }
      if(h.y>395) {
        [h.x,h.y,h.floor]=h.safe;
        h.vy=0; h.jumps=0; h.rescues++; h.drawY=h.y;
      }
      // Ease abrupt step-ups without delaying the soles on ordinary slopes.
      h.drawY=h.floor ? h.drawY+clamp(h.y-h.drawY,-dt*450,dt*450) : h.y;
      if(h.x>=this.end) this.finished=true;
    }
    follow(dt) {
      const h=this.hero,c=this.camera;
      c.look=approach(c.look,53*h.face,3.8,dt);
      const goal=clamp(h.x-310+c.look,0,this.level.width-640);
      c.x=approach(c.x,goal,7.6,dt);
      if(this.finished || Math.abs(c.x-goal)<.002) c.x=goal;
      if(h.floor||h.ladder) c.rise=approach(c.rise,clamp((211-h.y)*.29,0,26),3,dt);
    }
  }
  W.Game=Game;
})(globalThis.Walk);
