import {createMotion37} from './late-motion-r37.mjs';
import {validateCastBytes} from './shift-cast-policy.mjs';
import {verifyWorker} from './tithe-worker-motion.mjs';
import {verifyWatchman} from './tithe-watchman-motion.mjs';
import {verifySari} from './tithe-sari-motion.mjs';

// Exact V75 assets. Source descriptors and placements are deliberately independent.
const refs={
  "shift-ivo": {
    "uri": "/xash/shift/cast/a_78d1e75ba1552cd59a99.mdl",
    "manifestURI": "/xash/shift/cast/manifest.json",
    "manifestSHA": "907e5635ded3029a7ee552428cb8725f625a4a3f5536be46b02866ada43634f7",
    "sha": "78d1e75ba1552cd59a99fba8cd9cf1422f445d850d7320f48832df434bb14aa7",
    "bytes": 1511800,
    "bones": 80,
    "stride": 1.3110938567605428,
    "draw": [
      2380,
      5772,
      3892,
      1132,
      132
    ],
    "offset": 270
  },
  "tithe-sari-original": {
    "uri": "/xash/worlds/hive/tithe/cast/a_6ba53bc9f4ef788fd0d6.mdl",
    "manifestURI": "/xash/worlds/hive/tithe/cast/manifest.json",
    "manifestSHA": "9cd43cf9a156819441c0f091c237d8bd88bb3bbebb2d3d6075638eb1daae342b",
    "sha": "6ba53bc9f4ef788fd0d6bee093c408f12b2a931f68d155e67f577f9fa928404c",
    "bytes": 3642496,
    "bones": 61,
    "stride": 1.291398978862481,
    "draw": [
      14168,
      4632,
      10976,
      1892
    ],
    "offset": 90
  },
  "shift-resident": {
    "uri": "/xash/worlds/hive/epilogue/r37b/a_30f45d1702c14a561976.mdl",
    "manifestURI": "/xash/worlds/hive/epilogue/r37b/manifest.json",
    "manifestSHA": "3fbd1a563db8da85fb3d779d8fd459e62f26cb66afa2d0df849422163b5559cb",
    "sha": "30f45d1702c14a561976e85a1d7dd50500cc82eb2be4604879b2f65f19512838",
    "bytes": 1228792,
    "bones": 80,
    "stride": 1.0,
    "draw": [
      24,
      6137,
      4027,
      1130,
      146,
      86
    ],
    "offset": 270,
    "variant": true,
    "sourceSHA": "e36292c696c460d70da0eb519f65fce83493e9b8b894081f54a6ad78661b8bdf"
  },
  "tithe-worker": {
    "uri": "/xash/worlds/hive/epilogue/r37b/a_9cd1cb548d4f016be588.mdl",
    "manifestURI": "/xash/worlds/hive/epilogue/r37b/manifest.json",
    "manifestSHA": "3fbd1a563db8da85fb3d779d8fd459e62f26cb66afa2d0df849422163b5559cb",
    "sha": "9cd1cb548d4f016be588771ad479468cdbc6c3d39246d453110bd47ae90f833b",
    "bytes": 1451876,
    "bones": 80,
    "stride": 1.0,
    "draw": [
      2348,
      5330,
      3738,
      1132
    ],
    "offset": 270,
    "variant": true,
    "sourceSHA": "296213445ffb004b9f9a3319bee24f5a39b4ff03c33ac448b366e6373db6a130"
  },
  "tithe-watchman": {
    "uri": "/xash/worlds/hive/epilogue/r37b/a_dca6e704e84bcab29a12.mdl",
    "manifestURI": "/xash/worlds/hive/epilogue/r37b/manifest.json",
    "manifestSHA": "3fbd1a563db8da85fb3d779d8fd459e62f26cb66afa2d0df849422163b5559cb",
    "sha": "dca6e704e84bcab29a1238e1555c9a14582eac5c40824cc8871287066c73e430",
    "bytes": 1292928,
    "bones": 80,
    "stride": 1.0,
    "draw": [
      3049,
      4408,
      3790
    ],
    "offset": 270,
    "variant": true,
    "sourceSHA": "5cb51c5ec820f25c8ae69ba5501c713e6ed6b5d249c304f2df162084b99d35ec"
  }
};
const REPAIRED=new Set(['shift-resident','tithe-worker','tithe-watchman']);
const generic='/xash/avatars/manifest.json';
const genericPin='520bb50a2f011bc8df315155ea3143400b64912598bb664280008570a96323c3';
const digest=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
function require37(ok){if(!ok)throw Error('Не удалось проверить состав квартала');}
function drawBudget(bytes,ref){
 const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),i=n=>v.getInt32(n,true);
 require37(i(140)===ref.bones&&i(204)===ref.draw.length);
 ref.draw.forEach((limit,j)=>{
  const bp=i(208)+76*j,m=i(bp+72);
  require37(i(bp+64)===1&&i(bp+68)===1&&i(m+80)>0&&i(m+80)<=16384);
  let count=0;
  for(let k=0;k<i(m+72);k++){
   const mesh=i(m+76)+20*k;
   let p=i(mesh+4),triangles=0;
   for(;;){
    const n=Math.abs(v.getInt16(p,true));p+=2;
    if(!n)break;
    count+=n;triangles+=n-2;p+=8*n;
    require37(n>=3&&count<=16384&&p<bytes.length);
   }
   require37(i(mesh)===triangles);
  }
  require37(count===limit);
 });
}
// Strict isolated repair policy. Original shared validators and accepted models are unchanged.
function validateVariant(item,bytes,ref,style){
 require37(REPAIRED.has(style)&&ref.variant&&item.sourceStyle===style&&item.sourceSHA===ref.sourceSHA&&item.style===style+'-late37b'&&item.stride===1&&item.bones===80&&item.sequences===17&&bytes.length===item.bytes&&bytes.length<=2**21);
 const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),i=n=>v.getInt32(n,true),f=n=>v.getFloat32(n,true);
 require37(String.fromCharCode(...bytes.slice(0,4))==='IDST'&&i(4)===10&&i(72)===bytes.length&&v.getUint32(136,true)===0xc0000000&&i(140)===80&&i(164)===17&&i(172)===1);
 const seqoff=i(168);require37(seqoff>=244&&seqoff+17*176<=bytes.length);
 const durations=Array.from({length:17},(_,j)=>{const p=seqoff+j*176,n=i(p+56),fps=f(p+32);require37(n>=2&&fps>=1&&fps<=120&&(n-1)/fps<=30);return (n-1)/fps;});
 const clips={0:'idle',1:'walk',4:'launch',5:'brake',6:'launch-r',7:'brake-r',13:'turn'};
 require37(Object.keys(item.clips).length===7&&Object.keys(item.profiles).length===7&&JSON.stringify(item.draw)===JSON.stringify(ref.draw));
 for(const [seq,label] of Object.entries(clips)){
  const p=seqoff+176*Number(seq),meta=item.clips[seq],profile=item.profiles[seq],name=String.fromCharCode(...bytes.slice(p,p+32)).split('\0')[0];
  require37(meta.name===label&&name===label&&meta.frames===i(p+56)&&Math.abs(meta.fps-f(p+32))<.00001&&i(p+124)>0&&i(p+124)<bytes.length&&i(p+36)===(['0','1'].includes(seq)?1:0));
  for(const key of ['distance','heading'])require37(Array.isArray(profile[key])&&profile[key].length===meta.frames&&profile[key][0]===0&&profile[key].every((x,j)=>Number.isFinite(x)&&(j===0||x+1e-8>=profile[key][j-1])));
  require37(Math.abs(profile.distance.at(-1)-(seq==='1'?1:['4','5','6','7'].includes(seq)?.25:0))<1e-8&&Math.abs(profile.heading.at(-1)-(seq==='13'?90:0))<1e-8);
 }
 return {weighted:true,stride:1,durations,profiles:item.profiles};
}
export async function prepareLate37(zone,roster,state,fetcher=fetch){
 const epi=zone==='epilogue',choice=state?.decisions?.verdict;
 require37(epi?['order','compromise','residents'].includes(choice):zone==='verdict');
 const expected=epi?[
  ['ivo','worker',-12,0,0,'shift-ivo'],['sari','felinid',12,0,2,'tithe-sari-original'],
  ['resident-a','merchant',-14,0,6,'shift-resident'],['resident-b',choice==='order'?'guard':'default',9,0,-5,choice==='order'?'tithe-watchman':'tithe-worker']
 ]:[['raven','prefect',-13,0,1],['ivo','worker',13,0,1,'shift-ivo'],['scribe','merchant',-3,0,-15],['guard','guard',4.5,0,-19],['resident','felinid',14,0,5]];
 require37(roster.length===expected.length);
 expected.forEach(([id,style,x,y,z],slot)=>{
  const [legacy,u,v,w,yaw,key]=roster[slot];
  require37(key===id&&style===legacy&&x===u&&y===v&&z===w&&Number.isFinite(yaw));
 });
 async function read(uri,sha){
  const res=await fetcher(uri,{redirect:'error'});require37(res.ok&&!res.redirected);
  const b=new Uint8Array(await res.arrayBuffer());require37(await digest(b)===sha);return b;
 }
 const sources=new Map();
 for(const row of expected){
  const r=refs[row[5]],uri=r?.manifestURI??generic;
  if(!sources.has(uri))sources.set(uri,read(uri,r?.manifestSHA??genericPin).then(bytes=>{const parsed=JSON.parse(new TextDecoder().decode(bytes));return r?.variant?parsed.models:parsed;}));
 }
 await Promise.all(sources.values());
 const selected=await Promise.all(expected.map(async([id,legacy,x,y,z,style],slot)=>{
  const ref=refs[style],manifest=await sources.get(ref?.manifestURI??generic);
  const matches=manifest.filter(m=>m.style===(ref?.variant?style+'-late37b':style??legacy));require37(matches.length===1);
  const item=matches[0];
  require37(/^[a-f0-9]{20}$/.test(item.hash)&&item.file==='a_'+item.hash+'.mdl');
  if(ref)require37(item.sha===ref.sha&&item.bytes===ref.bytes&&item.hash===ref.sha.slice(0,20)&&ref.uri===ref.manifestURI.replace('manifest.json',item.file));
  const bytes=await read(ref?.uri??'/xash/avatars/'+item.file,item.sha);
  if(!ref){validateCastBytes(item,bytes);return {legacy,item,bytes};}
  require37(bytes.length===ref.bytes);
  const verify={'tithe-worker':verifyWorker,'tithe-watchman':verifyWatchman,'tithe-sari-original':verifySari}[style];
  const policy=ref.variant?validateVariant(item,bytes,ref,style):verify?verify(item,bytes,ref.sha):validateCastBytes(item,bytes,{artCast:true});
  require37(policy.weighted&&(ref.variant?policy.profiles:policy.turn)&&policy.stride===ref.stride);
  drawBudget(bytes,ref);
  return {item,bytes,ref,tick:createMotion37({id,slot,x,y,z,yaw:roster[slot][4],style,policy})};
 }));
 return function mount(fs,models,command){
  const probe=globalThis.__HIVE_R37_OBSERVER__===true&&['localhost','127.0.0.1'].includes(globalThis.location?.hostname);
  const slots=selected.map(({item,bytes,legacy,tick,ref})=>{
   const model='a_'+item.hash;
   fs.writeFile('/rodir/valve/models/hive/'+item.file,bytes);
   if(legacy){models.set(legacy,model);return null;}
   return {tick,model,offset:ref.offset};
  });
  // Retain neither fetched bytes nor editor metadata in the update function.
  selected.length=0;
  if(probe)command('hive_npc_probe 1');
  function submit(slot,now,player,talking,paused){
   const actor=slots[slot];if(!actor)return false;
   const p=actor.tick(now,{player,talking,paused}),yaw=(p.yaw*180/Math.PI-actor.offset)%360;
   const args=[slot,actor.model,(p.x*36).toFixed(4),(-p.z*36).toFixed(4),(p.y*36).toFixed(4),yaw.toFixed(4),p.seq,p.phase.toFixed(6),p.rate.toFixed(6)];
   command('hive_actor '+args.join(' '));
   if(probe)console.debug('R37_SAMPLE '+JSON.stringify({...p,now,model:actor.model,paused,nativeYaw:yaw}));
   return true;
  }
  submit.freeze=()=>slots.forEach(actor=>actor?.tick.freeze());return submit;
 };
}
