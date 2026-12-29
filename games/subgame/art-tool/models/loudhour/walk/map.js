// The same decoder runs during packaging, in the browser and in the canvas proofs.
globalThis.Walk = globalThis.Walk || {};
(function (W) {
  'use strict';
  W.levelNames = ['灯塔渔港','旧城集市','红树沼泽','雪山铁路','深井矿山','云上舰队','首都','元帅府'];
  W.mod = (n,d) => (n % d + d) % d;
  W.clamp = (n,a,b) => Math.max(a,Math.min(n,b));
  W.decode = function (source) {
    const {id, map:m, tiles, sizes} = source;
    const catalog = m.catalog || m.assets || source.assets || {};
    const animation = m.animation || source.animations || {};
    const width = m.width || (m.size || m.world)[0];
    const files = new Set(), errors = [], pieces = [], sprites = {};
    const depthNames = /^(sky|far|middle|near-back|front)(-|$)/;
    const base = 'level-'+id+'/';
    function sprite(key, override) {
      if (sprites[key]) return sprites[key];
      const meta = override || catalog[key] || {};
      const anim = animation[key] || meta;
      const file = meta.file || anim.file || (key+'.png');
      if (!sizes[file]) throw Error('missing '+file);
      files.add(base+file);
      const [iw,ih] = sizes[file];
      const [w,h] = anim.frame_size || anim.frame || anim.cell || (id===5 && meta.size) || [iw,ih];
      const cols = anim.columns || Math.floor(iw/w);
      const count = anim.frames || 1;
      const fps = anim.fps || (anim.ms ? 1000/anim.ms : 0);
      const cycle = Array.isArray(anim.loop) ? anim.loop :
        anim.states?.driving || anim.walk || anim.drive || (anim.loop===false || anim.states ? null : [0,count-1]);
      if (!w || !h || cols*w>iw || Math.ceil(count/cols)*h>ih) throw Error('bad cell in '+file);
      return sprites[key] = {key,file:base+file,w,h,cols,count,fps,cycle,meta};
    }
    function breakable(key,art) {
      if (!/^(crate|barrel|fuel-barrel|spar-crate|munitions|fuel)$/.test(key)) return null;
      const d=art.meta.destruction;
      const name=art.meta.breaksInto || art.meta.breaking || m.breakables?.[key]?.sequence ||
        key+(d?'-breaking':'-break');
      const seq=id===7 ? art : sprite(name,d);
      const same=[2,3,7].includes(id);
      const rest=same ? seq : sprite(key+'-remains',d ? {file:d.remains}:undefined);
      function offset(s) {
        if (s.meta.offset) return s.meta.offset;
        const [ax,ay]=animation[s.key]?.anchor || s.meta.anchor || s.meta.origin ||
          [s.w/2,s.h-(id===4?5:0)];
        return [Math.round((id===6?0:art.w/2)-ax),art.h-ay];
      }
      return {seq,rest,first:+same,last:same?6:seq.count-1,end:same?7:0,
        shift:offset(seq),remains:offset(rest)};
    }
    // Some maps have explicit layers and run lists, others put everything in draw order.
    const records=[...m.pieces];
    if (Array.isArray(m.layers)) records.push(...m.layers.map(l=>({...l,x:0,y:0,png:l.file})));
    if (m.depths) {
      records.push(...m.depths.map((l,i)=>({...l,z:l.asset==='front'?30:i-6})));
      records.push(...m.tileRuns.map(r=>({...r,z:1})));
    }
    const depths=new Set();
    records.forEach((r,index)=>{
      const tiled = r.tile!=null || !!r.tiles || !!r.ids;
      const atlas = r.atlas || (typeof r.tiles==='string' ? r.tiles : null);
      const key = atlas ? 'tiles-'+atlas : r.asset || r.id || r.png?.replace(/\.png$/,'');
      try {
        if(!key || !Number.isFinite(r.x+r.y)) throw Error('bad position or id');
        const a = sprite(key,tiled ? {} : undefined);
        const depth = depthNames.exec(key)?.[1];
        const z = r.z ?? (r.aboveTiles?2:0);
        let speed=r.parallax ?? r.scroll ?? m.parallax?.[key] ?? m.layers?.[r.layer] ?? a.meta.speed ?? 1;
        if(depth==='near-back') speed=1;
        if(id===4 && /^sun/.test(key)) speed=.16;
        const layer={x:r.x,y:r.y,z,speed,a,key,depth,raw:r,index,frame:r.frame||0,
          flip:r.flip||r.mirror,clip:id===8?r.clip:null,route:r.route,cols:1,rows:1};
        if (layer.frame>=a.count) throw Error('frame '+layer.frame+' out of range');
        if (depth) {
          // A repeated strip is one infinitely wrapping layer even if authored as copies.
          layer.copy=depths.has(key);
          depths.add(key);
        }
        if (tiled) {
          const cells=r.cells || (Array.isArray(r.rows)?r.rows:null) || [r.ids || r.tiles || [r.tile]];
          const vertical=r.vertical;
          const table=id===5 ? tiles.atlases[atlas].tiles : null;
          const columns=tiles.columns || a.w/16;
          layer.tiles=[];
          for (let y=0;y<cells.length;y++) for (let x=0;x<cells[y].length;x++) {
            const n=cells[y][x];
            const info=table?.find(t=>t.id===n);
            const u=info?.x ?? n%columns*16, v=info?.y ?? Math.floor(n/columns)*16;
            if (!(u>=0 && v>=0 && u+16<=a.w && v+16<=a.h)) throw Error('unknown tile '+n);
            layer.tiles.push([u,v,vertical?0:x*16,vertical?x*16:y*16]);
          }
          layer.w=16*(vertical?1:cells[0].length);
          layer.h=16*(vertical?cells[0].length:cells.length);
        } else {
          layer.w=id===3&&r.clip?r.clip[0]:a.w;
          layer.h=r.clipHeight || (id===3&&r.clip?r.clip[1]:a.h);
          layer.break=breakable(key,a);
        }
        if(r.motion || r.collision?.sheet) layer.motion=sprite((r.motion||r.collision).sheet);
        if (Array.isArray(r.repeat)) [layer.cols,layer.rows]=r.repeat;
        else if (r.repeat) layer.cols=r.repeat;
        if(r.repeatX) layer.cols=Math.ceil(r.repeatX/layer.w);
        if(r.repeatY) layer.rows=Math.ceil(r.repeatY/layer.h);
        layer.front=depth==='front' || id===1&&z>=23 || id===3&&z>=6 ||
          id===4&&z>=55 || id===7&&key==='water' || id===5&&key==='water';
        pieces.push(layer);
      } catch(e) {
        errors.push('level '+id+' piece #'+index+' '+key+' ('+r.x+','+r.y+') '+e.message);
      }
    });
    pieces.sort((a,b)=>a.z-b.z);
    return {id,name:W.levelNames[id-1],width,m,pieces,sprites,files:[...files,...(source.castFiles||[])],errors,
      soldiers:source.soldiers,machines:source.machines,bosses:source.bosses};
  };

  // Keep frame selection independent of screen position and the simulation step.
  W.cell = function(a,start,time,reverse) {
    if (!a.cycle || !a.fps || a.count<2) return start;
    const lo=a.cycle[0],hi=a.cycle[a.cycle.length-1];
    return lo+W.mod(start-lo+Math.floor(time*a.fps)*(reverse?-1:1),hi-lo+1);
  };
  W.visible = (level,p,cellar) => level.id!==8 || (cellar ?
    p.route==='cellar' || p.x<640 || p.x+p.w>2304 : p.route!=='cellar');

  W.paintMap = function(ctx,images,level,cam,time,scale,game,front=false,cellar=false) {
    const fixed=!game, rise=game?.camera.rise || 0;
    const snap=n=>Math.round(n*scale)/scale;
    for (const p of level.pieces) {
      if(p.copy || p.raw.only || !W.visible(level,p,cellar)) continue;
      if(!fixed && !!p.front!==front) continue;
      const parallax=fixed ? 1 : p.speed;
      const scroll=snap(cam*parallax);
      let x=p.x-scroll, y=p.y+(p.depth?0:snap(rise*Math.min(1,parallax)));
      let [left,right]=p.clip||[0,level.width];
      if (cellar && level.id===8 && p.route==='main' && p.x<640) right=Math.min(right,640);
      if (cellar && level.id===8 && p.route==='main' && p.x>=640) left=Math.max(left,2304);
      left=Math.max(0,left-snap(cam));
      right=Math.min(640,right-snap(cam));
      if(left>=right) continue;
      let {a,w,h,cols,rows,tiles,flip}=p, frame=p.frame;
      if (p.depth) {
        if (!fixed && p.clip) x=p.x-snap((cam-p.clip[0])*parallax+p.clip[0]);
        x=left-W.mod(left-x,w);
        cols=Math.ceil((right-x)/w);
      } else if(!fixed) {
        const shift=game.offset(p);
        if(shift) { x+=snap(shift[0]);y+=snap(shift[1]); }
        if (x+w*cols<-100 || x>740 || game.hidden(p)) continue;
        if(p.motion) {a=p.motion;tiles=null;w=a.w;h=a.h;}
        frame=W.cell(a,frame,time,p.raw.reverse);
        const damage=game.broken.get(p);
        if (damage!=null) {
          const b=p.break, n=b.first+Math.floor((time-damage)*(b.seq.fps||14));
          const remains=n>b.last;
          a=remains?b.rest:b.seq; frame=remains?b.end:n;
          const delta=remains?b.remains:b.shift;
          x+=delta[0]; y+=delta[1]; w=a.w; h=a.h;
        }
      }
      if(x+w*cols<=left || x>=right) continue;
      const img=images[a.file];
      const clipped=(left>0 && x<left || right<640 && x+w*cols>right);
      if(clipped) {ctx.save();ctx.beginPath();ctx.rect(left,0,right-left,360);ctx.clip();}
      for(let j=0;j<rows;j++) for(let i=Math.max(0,Math.floor((left-x)/w));i<cols;i++){
        const dx=x+i*w,dy=y+j*h;
        if(dx>=right) break;
        if(tiles) {
          for (const [u,v,s,t] of tiles) if (dx+s+16>left && dx+s<right)
            ctx.drawImage(img,u,v,16,16,dx+s,dy+t,16,16);
        } else {
          if(flip){ctx.save();ctx.translate(dx+w,dy);ctx.scale(-1,1);}
          ctx.drawImage(img,frame%a.cols*a.w,Math.floor(frame/a.cols)*a.h,w,h,flip?0:dx,flip?0:dy,w,h);
          if(flip)ctx.restore();
        }
      }
      if(clipped)ctx.restore();
    }
  };
})(globalThis.Walk);
