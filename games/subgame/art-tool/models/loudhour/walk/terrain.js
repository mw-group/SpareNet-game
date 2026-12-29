(function(W) {
  'use strict';
  // All coordinates are world pixels. Lines are half open at the right edge.
  W.terrain=function(level) {
    const {id,m,pieces}=level, lines=[],ladders=[];
    function line(x,end,y,thin=false,to=y,kind='floor',route) {
      const l={x,end,y,to,thin,kind,route};
      lines.push(l);
      return l;
    }
    function ladder(x,top,bottom,route) {
      const other=ladders.find(l=>l.x===x && l.bottom===top && l.route===route);
      if (other) other.bottom=bottom;
      else ladders.push({x,top,bottom,route});
    }
    if(id===1) {
      for(const s of m.surfaces) {
        const l=line(s.start[0],s.end[0],s.start[1],s.type==='one-way',s.end[1],
          s.material==='channel'?'swim':s.type);
        if(s.top_y) l.sample=x=>s.top_y[Math.floor((x-l.x)/s.step)];
      }
      m.ladders.forEach(l=>ladder(l.x,l.top,l.bottom));
    }
    if(id===2) {
      m.ground.forEach(s=>line(s.x0,s.x1,s.y0,false,s.y1));
      for (const r of m.tileRuns.filter(r=>r.atlas==='platform')) {
        if(r.ids.length===2) ladder(r.x+16,r.y,r.y+16);
        else line(r.x,r.x+r.ids.length*16,r.y,true);
      }
      for(const r of m.pieces) if(r.top) line(r.x,r.x+r.width,r.top,true);
    }
    if(id===3) {
      for (const s of m.surfaces) line(s.x,s.end,s.y,s.collision==='one-way',s.y,
        s.route==='mud'&&s.y===320?'swim':'floor');
      m.ladders_x_top_bottom.forEach(t=>ladder(...t));
    }
    if(id===4) {
      // Include the narrow end plates between adjoining carriage roofs.
      for (const [x,end,y,,type] of m.surfaces) {
        const lip=type==='roof'?12:0;
        line(x-lip,end+lip,y,type==='roof'||type==='one-way');
      }
      // The original trip ends at the boiler. Start on its nose for eastbound travel.
      const boiler=m.surfaces.find(s=>s[4]==='boiler');
      line(0,boiler[0],boiler[2]);
      m.route.ladders.forEach(([x,y,b])=>ladder(x,x===6770?101:128,b-9));
    }
    if(id===5) {
      for(const p of pieces) {
        const {atlas,tiles}=p.raw;
        if(atlas==='ladder') ladder(p.x+16,p.y,p.y+16);
        if(!atlas || atlas==='ladder') continue;
        const k=tiles[0], thin=atlas==='platform' && p.y<260;
        if (/foot$/.test(k)) continue;
        if (/slope|track-/.test(k)) {
          const up=k.includes('up');
          line(p.x,p.x+p.w,p.y+(up?16:0),thin,p.y+(up?0:16));
        } else if (atlas==='platform'||/^cap|corner-left/.test(k))
          line(p.x,p.x+p.w,p.y,thin);
      }
      const ferry=pieces.find(p=>p.key==='chain-ferry');
      // The ferry runs along the haul chain as Rosa walks from bow to stern.
      const dock=lines.find(l=>l.x>=ferry.x+ferry.w && l.y===ferry.raw.deckY && !l.thin);
      line(ferry.x,dock.x,ferry.raw.deckY,true,ferry.raw.deckY,'ferry');
      line(3472,4112,324,false,324,'swim');
    }
    if(id===6) {
      for(const p of pieces) {
        const r=p.raw;
        if(r.profile==='ladder') ladder(p.x+16,p.y,p.y+p.h);
        else if (r.profile || r.collision) {
          const l=line(p.x,p.x+p.w,p.y,r.profile==='thin'||!!r.collision);
          if(p.motion) l.sample=(x,t)=>p.y+p.motion.meta.heights[W.cell(p.motion,0,t)][Math.floor(x-p.x)];
        }
      }
      // Both approaches have a runway. The parked plane carries Rosa through open sky.
      const [a,b]=m.routes.flight;
      const flight=line(a-154,b+144,272,false,288,'flight');
      flight.sample=x=>W.flight(x).feet;
    }
    if(id===7) {
      for(const k of ['shared','lower','rejoin']) {
        const path=m.paths[k];
        for(let i=1;i<path.length;i++) {
          const [x,y]=path[i-1],[end,to]=path[i];
          if(x>=6048&&x<6256) continue;
          line(x,end,y,false,to,x===3472?'swim':'floor');
        }
      }
      line(2224,2256,304);
      line(6048,6256,345,false,345,'swim');
      for (const p of pieces) if (p.tiles) {
        if (p.raw.vertical) ladder(p.x+8,p.y,p.y+p.h);
        else if(p.y<=224 || p.y===272&&p.x>=6064&&p.x<6256)
          line(p.x,p.x+p.w,p.y,true);
      }
    }
    if(id===8) {
      for (const s of m.surfaces) {
        if(s.type==='floor' && s.x>=960&&s.end<=992) continue;
        line(s.x,s.end,s.y,s.type==='one-way'||s.type==='stair',s.endY??s.y,s.type,s.route);
      }
      for (const e of m.events) if(e.type==='ladder') ladder(e.x,e.y,e.endY,e.route);
    }
    // Ladder centres often sit just beyond the end of a catwalk. Locate the
    // actual landing on both ends so the last rungs can lead sideways onto it.
    for(const l of ladders) {
      for(const side of ['top','bottom']) {
        const candidates=lines.filter(s=>W.onRoute(s,l.route==='cellar',l.x) &&
          s.x<=l.x+36 && s.end>=l.x-36 && Math.abs(W.heightAt(s,l.x)-l[side])<18);
        // At the airship exit the flexible skin sits above the top rung.
        const skin=side==='top' && lines.find(s=>s.sample&&s.thin&&
          l.x>=s.x&&l.x<s.end&&Math.abs(W.heightAt(s,l.x)-l.top)<34);
        const target=skin||candidates.find(s=>l.x>=s.x && l.x<s.end)||candidates[0];
        if(target) {
          l[side+'Line']=target;
          l[side+'X']=W.clamp(l.x,target.x+1,target.end-1);
          l[side]=W.heightAt(target,l[side+'X']);
        }
      }
    }
    return {lines,ladders};
  };
  W.heightAt=(l,x,t=0)=>l.sample ? l.sample(W.clamp(x,l.x,l.end-.001),t) :
    l.y+(l.to-l.y)*W.clamp((x-l.x)/(l.end-l.x),0,1);
  W.onRoute=(l,cellar,x)=>l.route==='cellar'?cellar:!(cellar && x>=640&&x<2304 && l.route==='main');
  W.ferryShift=x=>285*W.clamp((x-3519)/591,0,1);
  W.flight=function(x) {
    const ease=u=>{u=W.clamp(u,0,1);return u*u*(3-2*u);};
    const up=ease((x-5062)/203),down=ease((x-6165)/203);
    const lift=up-down;
    return {dx:W.clamp(x-5035,0,1280),dy:-41*lift+16*down,
      feet:272-92*lift+16*down};
  };
})(globalThis.Walk);
