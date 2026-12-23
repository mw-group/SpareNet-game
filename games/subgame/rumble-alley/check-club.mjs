import {Sim,SPOTS} from './pins.ts';
import {place,points} from './rules.ts';
import {choose} from './ai.ts';
let s=7;const next=()=>{s=(s*16807)%2147483647;return s/2147483647};
const T0=Date.now();
for(let lv=0;lv<3;lv++)for(let a=0;a<4;a++){const r=[];let st=0,nx=0;for(let g=0;g<3;g++){const rolls=[];let up,at;for(let p=place(rolls);p.frame<10;p=place(rolls)){if(p.fresh){up=Array(10).fill(true);at=SPOTS.map(q=>[...q])}
const m=new Sim(up,at);const t=choose(a,lv,at.filter((_,i)=>up[i]),next);m.roll(t);m.run(20000);const before=up.filter(Boolean).length;up=m.pins.map(q=>m.stands(q));at=m.pins.map(q=>[q.x,q.z]);const d=before-up.filter(Boolean).length;if(p.fresh){nx++;if(d===10)st++}rolls.push(d)}r.push(points(rolls))}
console.log('level',lv,'animal',a,r.join(' '),'strikes',st+'/'+nx,Math.round((Date.now()-T0)/1000)+'s')}
