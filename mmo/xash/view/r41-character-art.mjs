// R41a original weighted Sigma only. Fixed narrative anchors; no role or save changes.
const R41_MANIFEST='/xash/worlds/hive/r41/manifest.json';
const R41_MANIFEST_SHA='9d468cb738d9516960703ab19bff169792f208ac891e0405fb55ba4585b4becf';
const R41_ROLES={
 sigma:{zone:'vox',slot:0,legacy:'worker',anchor:[-10,0,10],file:'a_bcb00817ad5b60b3e5ee.mdl',sha:'bcb00817ad5b60b3e5eede120644ee372a34910ddbadebf95a37cb868e786091',bytes:1451876,sourceSHA:'9cd1cb548d4f016be588771ad479468cdbc6c3d39246d453110bd47ae90f833b',sourceStyle:'tithe-worker-late37b',draw:[2348,5330,3738,1132]}
};
const r41Require=(ok)=>{if(!ok)throw Error('Не удалось проверить персонажа наряда');};
const r41Digest=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const r41Delta=(to,from)=>((to-from+Math.PI*3)%(Math.PI*2)+Math.PI*2)%(Math.PI*2)-Math.PI;
const r41Face=(dx,dz)=>Math.atan2(-dz,dx)+Math.PI;
const r41Sample=(a,u)=>{const p=Math.min(1,Math.max(0,u))*(a.length-1),i=Math.floor(p);return a[i]+(a[Math.min(i+1,a.length-1)]-a[i])*(p-i);};
export function r41Role(zone,roster){
 const entry=Object.entries(R41_ROLES).find(([,x])=>x.zone===zone);if(!entry)return null;
 const [id,ref]=entry;const row=roster[ref.slot];r41Require(row&&row[0]===ref.legacy&&row[5]===id&&ref.anchor.every((v,i)=>v===row[i+1])&&Number.isFinite(row[4])&&roster.filter(x=>x[5]===id).length===1);return {id,ref,home:row[4]};
}
function r41Validate(item,bytes,ref,id){
 r41Require(item.role===id&&item.style===id+'-r41'&&item.file===ref.file&&item.hash===ref.sha.slice(0,20)&&item.sha===ref.sha&&item.bytes===bytes.length&&item.bytes===ref.bytes&&item.bytes<=2**21&&item.bones===80&&item.sequences===17&&item.sourceSHA===ref.sourceSHA&&item.sourceStyle===ref.sourceStyle&&item.offset===270&&item.stride===1&&JSON.stringify(item.draw)===JSON.stringify(ref.draw));
 const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),i=n=>v.getInt32(n,true),f=n=>v.getFloat32(n,true);r41Require(String.fromCharCode(...bytes.slice(0,4))==='IDST'&&i(4)===10&&i(72)===bytes.length&&v.getUint32(136,true)===0xc0000000&&i(140)===80&&i(164)===17&&i(172)===1&&i(204)===ref.draw.length);
 for(const [j,limit] of ref.draw.entries()){
  const bp=i(208)+j*76,m=i(bp+72);r41Require(i(bp+64)===1&&i(bp+68)===1&&i(m+80)>0&&i(m+80)<=16384);let count=0;
  for(let k=0;k<i(m+72);k++){const mesh=i(m+76)+k*20;let p=i(mesh+4),triangles=0;for(;;){r41Require(p>=244&&p+2<=bytes.length);const n=Math.abs(v.getInt16(p,true));p+=2;if(!n)break;count+=n;triangles+=n-2;p+=8*n;r41Require(n>=3&&count<=16384&&p<bytes.length);}r41Require(i(mesh)===triangles);}r41Require(count===limit);
 }
 const durs=[];const seqoff=i(168);r41Require(seqoff>=244&&seqoff+17*176<=bytes.length);
 for(let seq=0;seq<17;seq++){const p=seqoff+176*seq,frames=i(p+56),fps=f(p+32);r41Require(frames>=2&&fps>=1&&fps<=120&&(frames-1)/fps<=30&&i(p+124)>0&&i(p+124)<bytes.length);durs.push((frames-1)/fps);}
 for(const [seq,label,frames,fps] of [[0,'idle',61,24],[13,'turn',49,24]]){const p=seqoff+176*seq,e=item.clips[seq],profile=item.profiles[seq];r41Require(e.name===label&&e.frames===frames&&e.fps===fps&&i(p+56)===frames&&f(p+32)===fps&&String.fromCharCode(...bytes.slice(p,p+32)).split('\0')[0]===label&&i(p+36)===(seq===0?1:0));for(const key of ['distance','heading'])r41Require(Array.isArray(profile[key])&&profile[key].length===frames&&profile[key][0]===0&&profile[key].every((x,j)=>Number.isFinite(x)&&(j===0||x+1e-8>=profile[key][j-1])));r41Require(profile.distance.every(x=>Math.abs(x)<1e-8)&&Math.abs(profile.heading.at(-1)-(seq===13?90:0))<1e-8);}
 return {idle:durs[0],turn:durs[13],heading:item.profiles[13].heading};
}
// Accepted donor quarter turn. No arbitrary fast body yaw or partial clip stop:
// take physical full quarter steps until facing within a broad natural quadrant.
export function createR41Motion(id,anchor,home,policy){
 r41Require(id==='sigma'&&Array.isArray(anchor)&&anchor.length===3&&anchor.every(Number.isFinite)&&Number.isFinite(home)&&policy.idle>0&&policy.turn>0&&policy.heading?.length===49);
 let yaw=home,age=0,last=null,prior=null,turn=null,near=false;
 const pose=(seq,phase,mode,rate=0)=>({id,x:anchor[0],y:anchor[1],z:anchor[2],yaw,seq,phase:Math.max(0,Math.min(.999999,phase)),mode,rate});
 const tick=(now,{player=null,paused=false,talking=false}={})=>{
  if(!Number.isFinite(now)||now<0)throw Error('Некорректное время кадра');if(player&&(!Number.isFinite(player.x)||!Number.isFinite(player.z)))throw Error('Некорректная позиция наблюдателя');
  if(last!==null&&now<last&&prior)return {...prior,rate:0,staleFrame:true};const gap=last===null?0:now-last;last=now;if(prior&&(paused||gap>350||gap===0)){if(paused)last=null;return {...prior,rate:0};}
  const dt=Math.min(gap,160)/1000;age+=dt;const dx=player?player.x-anchor[0]:0,dz=player?player.z-anchor[2]:0,range=Math.hypot(dx,dz);near=range>.25&&range<(near?4.65:3.85);const target=near?r41Face(dx,dz):home;
  if(turn){turn.clock=Math.min(policy.turn,turn.clock+dt);const u=turn.clock/policy.turn,deg=turn.sign>0?r41Sample(policy.heading,u):90-r41Sample(policy.heading,1-u);yaw=turn.from+turn.sign*deg*Math.PI/180;prior=pose(13,turn.sign>0?u:1-u,'quarter');if(u>=1){yaw=turn.from+turn.sign*Math.PI/2;turn=null;}return prior;}
  const angle=r41Delta(target,yaw);if(Math.abs(angle)>.94){turn={from:yaw,sign:Math.sign(angle),clock:0};prior=pose(13,turn.sign>0?0:1,'quarter');return prior;}
  prior=pose(0,(age/policy.idle)%1,talking?'listening':'idle');return prior;
 };tick.freeze=()=>{last=null;};return tick;
}
export async function prepareR41(zone,roster,fetcher=fetch){
 const role=r41Role(zone,roster);if(!role)return null;const{id,ref,home}=role;
 async function read(uri,sha){const r=await fetcher(uri,{redirect:'error'});r41Require(r.ok&&!r.redirected);const bytes=new Uint8Array(await r.arrayBuffer());r41Require(await r41Digest(bytes)===sha);return bytes;}
 const m=JSON.parse(new TextDecoder().decode(await read(R41_MANIFEST,R41_MANIFEST_SHA)));r41Require(m.id==='r41'&&m.version===1&&m.models.length===1&&m.models[0].role==='sigma');const item=m.models.find(x=>x.role===id);r41Require(item&&item.file===ref.file);const bytes=await read(R41_MANIFEST.replace('manifest.json',item.file),ref.sha);const policy=r41Validate(item,bytes,ref,id);
 return function mount(fs,command){
  const model='a_'+item.hash;fs.writeFile('/rodir/valve/models/hive/'+item.file,bytes);const tick=createR41Motion(id,ref.anchor,home,policy);const probe=globalThis.__HIVE_R41_OBSERVER__===true&&['localhost','127.0.0.1'].includes(globalThis.location?.hostname);if(probe)command('hive_npc_probe 1');
  function submit(slot,now,player,talking,paused){if(slot!==ref.slot)return false;const p=tick(now,{player,talking,paused}),yaw=(p.yaw*180/Math.PI-270)%360;command('hive_actor '+[slot,model,(p.x*36).toFixed(4),(-p.z*36).toFixed(4),(p.y*36).toFixed(4),yaw.toFixed(4),p.seq,p.phase.toFixed(6),p.rate.toFixed(6)].join(' '));if(probe)console.debug('R41_SAMPLE '+JSON.stringify({...p,slot,model,now,paused,nativeYaw:yaw}));return true;}submit.freeze=tick.freeze;return submit;
 };
}
