// R10 V2 optional native index-alpha wind. No screen layer, gameplay state,
// engine RNG, sound, collision or worm/Shift effect changes.
const ROOT='/xash/worlds/arrakis/basin/wind/';
const FILE='arrakis_wind.spr';
const hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
export async function prepareArrakisWind(fs,fetcher=globalThis.fetch){
 const m=await fetcher(ROOT+'manifest.json').then(r=>{if(!r.ok)throw Error('Missing wind manifest');return r.json();});
 if(m.version!==1||m.file!==FILE||m.bytes!==13158||m.frames!==3||!Array.isArray(m.size)||m.size[0]!==128||m.size[1]!==32||!/^[a-f0-9]{64}$/.test(m.sha256))throw Error('Invalid wind manifest');
 const bytes=new Uint8Array(await fetcher(ROOT+FILE).then(r=>{if(!r.ok)throw Error('Missing original wind sprite');return r.arrayBuffer();})),d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 if(bytes.length!==m.bytes||await hash(bytes)!==m.sha256||String.fromCharCode(...bytes.slice(0,4))!=='IDSP'||d.getInt32(4,true)!==2||d.getInt32(8,true)!==2||d.getInt32(12,true)!==2||d.getInt32(20,true)!==128||d.getInt32(24,true)!==32||d.getInt32(28,true)!==3||d.getUint16(40,true)!==256)throw Error('Invalid wind sprite');
 let off=42+768;
 for(let i=0;i<3;i++){if(d.getInt32(off,true)!==0||d.getInt32(off+4,true)!==-64||d.getInt32(off+8,true)!==16||d.getInt32(off+12,true)!==128||d.getInt32(off+16,true)!==32)throw Error('Invalid wind frame');off+=20+128*32;}
 if(off!==bytes.length)throw Error('Unexpected wind trailing bytes');
 const dir='/rodir/valve/sprites/hive';fs.mkdirTree(dir);fs.writeFile(dir+'/'+FILE,bytes);return true;
}
export function createArrakisWind(available,body){
 let requested=false,actual=false,loaded=false,requests=0,submitted=0,near=0,births=0,reports=0;
 body.dataset.arrakisWind=available?'pending':'unavailable';
 function report(){Object.assign(body.dataset,{arrakisWindLoaded:loaded?'1':'0',arrakisWindActive:actual?'true':'false',arrakisWindRequests:String(requests),arrakisWindSubmitted:String(submitted),arrakisWindNear:String(near),arrakisWindBirths:String(births),arrakisWindReports:String(reports)});}
 report();
 return{
  apply(command,enabled){const next=available&&Boolean(enabled);if(next===requested)return;requested=next;requests++;command('hive_arrakis_wind '+(requested?'1':'0'));report();},
  observe(line){
   let m=/(?:^|\s)HIVE_ARRAKIS_WIND_MODE ([01])(?:\s|$)/.exec(line);
   if(m){actual=m[1]==='1';if(!actual){submitted=near=births=0;}report();return true;}
   m=/(?:^|\s)HIVE_ARRAKIS_WIND_MODEL ([01])(?:\s|$)/.exec(line);
   if(m){loaded=m[1]==='1';body.dataset.arrakisWind=loaded?'loaded':'unavailable';report();return true;}
   m=/(?:^|\s)HIVE_ARRAKIS_WIND (\d+) (\d+) (\d+)(?:\s|$)/.exec(line);
   if(!m)return false;const [s,n,b]=m.slice(1).map(Number);
   if(s>18||n>4||!Number.isSafeInteger(b))return false;
   submitted=s;near=n;births=b;reports++;report();return true;
  }
 };
}
