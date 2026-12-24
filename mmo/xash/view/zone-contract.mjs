// Shared authored metre coordinates: [x, y(height), z]. The map build,
// native motion, interaction anchors and journal consume one contract.
// Physical collision/visibility remain native BSP traces, never this schema.
const id=v=>typeof v==='string'&&/^[a-z][a-z0-9_-]*$/.test(v);
const finite=Number.isFinite;
const range=r=>Array.isArray(r)&&r.length===2&&r.every(finite)&&r[0]<r[1];
const point=p=>Array.isArray(p)&&p.length===3&&p.every(finite);
const inside=(v,r)=>v>=r[0]&&v<=r[1];
const unique=(items,name)=>{const ids=items.map(x=>x.id);if(ids.some(x=>!id(x))||new Set(ids).size!==ids.length)throw Error('Invalid '+name+' IDs');};
const within=(p,b)=>point(p)&&inside(p[0],b.x)&&inside(p[1],b.y)&&inside(p[2],b.z);
const inZone=(p,z)=>p[1]===z.level&&inside(p[0],z.x)&&inside(p[2],z.z);
export function validateZone(l){
 if(!l||!id(l.worldId)||!id(l.zoneId)||!id(l.map)||l.unitsPerMeter!==36)throw Error('Invalid zone identity or units');
 if(!l.bounds||!['x','y','z'].every(k=>range(l.bounds[k]))||!within(l.spawn,l.bounds))throw Error('Invalid bounds or spawn');
 if(!Array.isArray(l.decks)||!l.decks.length||!Array.isArray(l.zones)||!l.zones.length)throw Error('Missing decks/zones');
 unique(l.decks,'deck');unique(l.zones,'zone');
 const levels=new Set(l.decks.map(d=>d.level));
 if(levels.size!==l.decks.length||l.decks.some(d=>!finite(d.level)||!inside(d.level,l.bounds.y)||typeof d.name!=='string'||typeof d.label!=='string'))throw Error('Invalid deck levels');
 for(const z of l.zones){
  if(!levels.has(z.level)||!range(z.x)||!range(z.z)||!z.x.every(x=>inside(x,l.bounds.x))||!z.z.every(x=>inside(x,l.bounds.z)))throw Error('Invalid zone bounds: '+z.id);
 }
 if(!l.route||Object.values(l.route).some(p=>!within(p,l.bounds)))throw Error('Invalid route point');
 const s=l.stair;
 if(s&&(!range(s.x)||!s.x.every(x=>inside(x,l.bounds.x))||!inside(s.zStart,l.bounds.z)||!inside(s.zEnd,l.bounds.z)||s.zStart===s.zEnd||!levels.has(s.base)||!levels.has(s.base+s.rise)||!Number.isInteger(s.steps)||s.steps<1))throw Error('Invalid stair contract');
 if(!Array.isArray(l.interactions)||!Array.isArray(l.actors))throw Error('Missing interaction/actor contract');
 unique(l.interactions,'interaction');unique(l.actors,'actor');
 const byId=new Map(l.interactions.map(t=>[t.id,t]));
 for(const t of l.interactions){
  const z=l.zones.find(z=>z.id===t.area);
  if(!z||!within(t.position,l.bounds)||!inZone(t.position,z))throw Error('Invalid interaction area: '+t.id);
  if(t.prop){
   const p=l.heroProps?.[t.prop],f=p?.foundation;
   if(!f||!point(p.anchor)||!range(f.y)||!range(f.x)||!range(f.z)||f.y[0]!==t.position[1]||
   Math.hypot(t.position[0]-p.anchor[0],t.position[2]-p.anchor[2])>2)throw Error('Interaction not tied to prop: '+t.id);
  }
 }
 for(const a of l.actors){
  const p=a.target?byId.get(a.target)?.position:a.position;
  if(!id(a.style)||!finite(a.yaw)||Math.abs(a.yaw)>360||!within(p,l.bounds)||!l.zones.some(z=>inZone(p,z)))throw Error('Invalid actor: '+a.id);
  if(a.target&&a.position)throw Error('Ambiguous actor anchor: '+a.id);
 }
 return l;
}
export function interactionPositions(l){
 validateZone(l);return Object.fromEntries(l.interactions.map(t=>[t.id,Object.freeze({x:t.position[0],y:t.position[1],z:t.position[2]})]));
}
export function actorRoster(l){
 const t=interactionPositions(l);
 return l.actors.map(a=>{const p=a.target?t[a.target]:{x:a.position[0],y:a.position[1],z:a.position[2]};return Object.freeze([a.style,p.x,p.y,p.z,a.yaw*Math.PI/180,a.id]);});
}
