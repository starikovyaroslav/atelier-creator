import fs from 'node:fs';
import {wormSceneSample,WORM_DURATION} from '../../../view/arrakis-worm-scene.mjs';
const scenarios={steady16:[16.6667],steady33:[33.333],steady66:[66.667],steady100:[100],slow200:[200],jitter:[16,60,120,25,90,33,150,16,44,72]};
let results={};
for(const [name,seq] of Object.entries(scenarios)){
 let lastDraw=-1000,t=0,k=0,active=[],known=new Map(),rows=[];
 while(t<=WORM_DURATION){
  if(t-lastDraw>=66){active=wormSceneSample(t).segments.map(a=>({...a,x:Number(a.x.toFixed(3)),y:Number(a.y.toFixed(3)),z:Number(a.z.toFixed(3)),yaw:Number(a.yaw.toFixed(3)),pitch:-Number((-a.pitch).toFixed(3))}));lastDraw=t;}
  let segments=[];
  for(const a of active){
   let z=known.get(a.slot);let fresh=!z;
   if(!z)z={...a,at:t};
   const dt=Math.max(0,Math.min(.10,(t-z.at)/1000)),dist=Math.hypot(z.x-a.x,z.y-a.y,z.z-a.z),blend=fresh||dist>144?1:1-Math.exp(-dt/.048);
   const ang=(a,b)=>{let v=(a-b)%360;return v>180?v-360:v<-180?v+360:v};
   const n={...a,x:z.x+(a.x-z.x)*blend,y:z.y+(a.y-z.y)*blend,z:z.z+(a.z-z.z)*blend,yaw:z.yaw+ang(a.yaw,z.yaw)*blend,pitch:z.pitch+ang(a.pitch,z.pitch)*blend,at:t};
   known.set(a.slot,n);segments.push(n);
  }
  rows.push({ms:t,segments});t+=seq[k++%seq.length];
 }
 results[name]=rows;
}
fs.writeFileSync(new URL('interpolated-paths-corrected-quantized.json',import.meta.url),JSON.stringify(results));
