import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {validateSteam} from './view/atrium-fx.mjs';
import layout from './view/atrium-layout.json' with {type:'json'};
const base=new URL('./.build/atrium-fx/',import.meta.url);
test('native original sprite has bounded alpha, verified IDSP v2 header and identity',()=>{
 const bytes=readFileSync(new URL('atrium_steam.spr',base)),m=JSON.parse(readFileSync(new URL('manifest.json',base)));
 assert(validateSteam(bytes,m));assert.equal(createHash('sha256').update(bytes).digest('hex'),m.sha256);
 const pixels=bytes.subarray(830);assert.equal(pixels.length,4096);assert(pixels[0]===0&&pixels.at(-1)===0&&Math.max(...pixels)>80);
 const bad=Buffer.from(bytes);bad[4]=1;assert(!validateSteam(bad,m));assert(!validateSteam(bytes,{...m,file:'../bad.spr'}));
});
test('authored vent positions have floor support and do not obstruct route',()=>{
 for(const v of layout.atmosphere.ventEmitters){
  const [x,y,z]=v.origin;assert(Math.abs(y-v.floor-1.05)<.001);assert(layout.zones.some(a=>a.level===v.floor&&x-.7>a.x[0]&&x+.7<a.x[1]&&z-.61>a.z[0]&&z+.61<a.z[1]));
  if(v.id==='landing')assert(x+.7<-12.4);
  if(v.id==='upper')assert(x-.7>15);
 }
 assert.equal(layout.atmosphere.dustEmitters.length,4);assert(layout.atmosphere.accentLights.every(l=>l.radius<=12&&l.rgb.every(v=>v>=0&&v<=255)));
});
