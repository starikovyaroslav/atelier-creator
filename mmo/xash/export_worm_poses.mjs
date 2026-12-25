import {pathToFileURL} from 'node:url';
const m=await import(pathToFileURL(process.argv[2]));const p=[];
for(let t=0;t<=m.WORM_DURATION;t+=Number(process.argv[3]||100)){const s=m.wormSceneSample(t);p.push({t,segments:s.segments});}
console.log(JSON.stringify(p));
