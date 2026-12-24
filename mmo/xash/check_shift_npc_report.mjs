// Validate the recorded engine-submitted client entity poses against authored
// obstacle geometry. Not a claim that NPCs have server-simulated hulls.
import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {shiftWalkPointClear} from './view/shift-vii-navigation.mjs';
const r=JSON.parse(await readFile(process.argv[2],'utf8'));assert.equal(r.status,'pass');assert(r.seconds>=120);assert(r.nativeChanged.length>=6);let min=Infinity,count=0;
for(const frame of r.frames){
 const entries=Object.entries(frame.native).filter(([,a])=>a.submitted);
 for(const [slot,a] of entries){assert(shiftWalkPointClear(a),slot+' submitted into authored obstacle');if(slot!=='6')assert(a.z>-8.7,'NPC crossed closed gate');count++;}
 for(let i=0;i<entries.length;i++)for(let j=i+1;j<entries.length;j++){const a=entries[i][1],b=entries[j][1];if(Math.abs(a.y-b.y)<.4)min=Math.min(min,Math.hypot(a.x-b.x,a.z-b.z));}
}
assert(count>300);assert(min>=.45,'NPC visual separation below safe bound');
console.log(JSON.stringify({submittedSamples:count,seconds:r.seconds,minSeparation:min,actors:r.nativeChanged.length},null,2));
