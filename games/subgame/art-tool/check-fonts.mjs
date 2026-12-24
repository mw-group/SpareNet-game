// Which games have cut fonts that lack characters, or hold many of another game (run from the repo root).
import {readFileSync,existsSync,readdirSync} from 'node:fs';
import {neededChars,staleReason} from '../../../tools/fonts.mjs';
const b='games/subgame/';
for(const g of readdirSync(b)){const d=b+g;if(!existsSync(d+'/fonts.json'))continue;try{
const w=JSON.parse(readFileSync(d+'/fonts.json')),l=existsSync(d+'/fonts.lock.json')?JSON.parse(readFileSync(d+'/fonts.lock.json')):{};
const why=staleReason(d);const o=[];for(const n in w){if(!l[n])continue;const need=new Set(neededChars(d,w[n]));const x=[...l[n].has].filter(c=>!need.has(c)).length;if(x>40)o.push(n+' +'+x)}
if(why||o.length)console.log(g,'|',why??'ok','|',o.join(', '))}catch(e){console.log(g,'ERR',e.message)}}
