// Authored navigation graph for NPCs. Actor paths use real gallery openings,
// stair steps and a gate edge; never route through the registration kiosk.
// Offline graph validation is not native collision/avoidance acceptance.
import layout from './shift-vii-layout.json' with {type:'json'};
const node=(id,x,y,z,area,capacity=1)=>Object.freeze({id,x,y,z,area,capacity});
export const SHIFT_NODES=Object.freeze([
 node('entry',0,0,24,'entry',2),node('plaza',0,0,12,'plaza',3),node('clerk',0,0,2,'plaza',1),node('worker',-4.8,0,9,'plaza',1),node('west-personal-wait',-4,0,11.4,'plaza',1),node('queue',-2.8,0,7.8,'plaza',2),node('bench-seat',-5.2,0,7.1,'plaza',1),
 node('west-open',-7,0,9,'opening',1),node('west-wait',-9.8,0,9,'public-gallery',2),node('regulation',-10.3,0,13,'public-gallery',1),node('registry',-10.3,0,3.8,'public-gallery',1),
 node('stair-base',-15,0,9,'public-gallery',1),node('stair-top',-15,3,.8,'public-archive',1),node('archive',-12,3,.3,'public-archive',1),
 node('west-corner',-10.3,0,-3.5,'public-gallery',1),node('west-return',-7,0,-3.5,'opening',1),
 node('east-open',7,0,9,'opening',1),node('east-wait',11.5,0,9,'service-gallery',2),node('engineer',11.5,0,7,'service-gallery',1),node('service-corner',11.5,0,-3.5,'service-gallery',1),node('panel',14,0,-3.9,'service-gallery',1),node('east-return',7,0,-3.5,'opening',1),
 node('desk-west',-3.2,0,2,'plaza',1),node('desk-west-south',-3.2,0,-2,'plaza',1),node('guard-post',3.7,0,-5.8,'plaza',1),node('south',0,0,-3.5,'plaza',2),node('gate-in',0,0,-6,'plaza',1),node('gate-out',0,0,-10,'ration',1),node('ration',-3,0,-13.5,'ration',2),node('ration-desk',-4,0,-15,'ration',1),node('exit',0,0,-24,'ration',1)
]);
const edge=(from,to,type='walk')=>Object.freeze({from,to,type});
export const SHIFT_EDGES=Object.freeze([
 edge('entry','plaza'),edge('plaza','clerk'),edge('plaza','queue'),edge('queue','worker'),edge('worker','west-personal-wait'),edge('worker','bench-seat'),edge('worker','west-open'),edge('west-open','west-wait'),edge('west-wait','regulation'),edge('west-wait','registry'),edge('west-wait','stair-base'),edge('stair-base','stair-top','stairs'),edge('stair-top','archive'),edge('registry','west-corner'),edge('west-corner','west-return'),edge('west-return','south'),
 edge('plaza','east-open'),edge('east-open','east-wait'),edge('east-wait','engineer'),edge('engineer','service-corner'),edge('service-corner','panel'),edge('service-corner','east-return'),edge('east-return','south'),
 edge('queue','desk-west'),edge('desk-west','desk-west-south'),edge('desk-west-south','south'),edge('south','guard-post'),edge('guard-post','gate-in'),edge('south','gate-in'),edge('gate-in','gate-out','gate'),edge('gate-out','ration'),edge('ration','ration-desk'),edge('ration','exit')
]);
const byId=new Map(SHIFT_NODES.map(n=>[n.id,n]));
export const shiftNode=id=>byId.get(id)??null;
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
const wallX=[[-7.2,-6.8],[6.8,7.2]],wallZ=[[-8,-5.2],[-1.8,7],[11,24]];
const blocks=[...wallX.flatMap(x=>wallZ.map(z=>({x,z,y:[0,6.4]}))),{x:[-2.4,2.4],z:[-.8,.2],y:[0,1.15]},{x:[-6.1,-5.5],z:[5.9,8.2],y:[0,.55]},{x:[5.5,6.1],z:[6,8.4],y:[0,.55]},...Object.values(layout.heroProps).map(p=>p.foundation)];
function collision(x,y,z,r=.24){return blocks.some(b=>x+r>b.x[0]&&x-r<b.x[1]&&z+r>b.z[0]&&z-r<b.z[1]&&y<b.y[1]&&y+1>b.y[0]);}
export function validateShiftNav(){
 if(byId.size!==SHIFT_NODES.length)throw Error('Duplicate navigation node');
 for(const n of SHIFT_NODES)if(![n.x,n.y,n.z].every(Number.isFinite)||Math.abs(n.x)>17.5||Math.abs(n.z)>27.5||![0,3].includes(n.y)||n.capacity<1||collision(n.x,n.y,n.z))throw Error('Invalid navigation anchor '+n.id);
 const pairs=new Set();
 for(const e of SHIFT_EDGES){const a=shiftNode(e.from),b=shiftNode(e.to),id=[e.from,e.to].sort().join(':');if(!a||!b||a===b||pairs.has(id))throw Error('Invalid navigation edge '+id);pairs.add(id);if((a.y!==b.y)!==(e.type==='stairs'))throw Error('Wrong deck edge '+id);
  if(e.type!=='stairs'){const n=Math.ceil(distance(a,b)/.12);for(let i=0;i<=n;i++){const u=i/n,x=a.x+(b.x-a.x)*u,y=a.y+(b.y-a.y)*u,z=a.z+(b.z-a.z)*u;if(collision(x,y,z))throw Error('Lane crosses authored obstacle '+id+' at '+[x,y,z]);}}
 }
 if(SHIFT_EDGES.filter(e=>e.type==='gate').length!==1||SHIFT_EDGES.filter(e=>e.type==='stairs').length!==1)throw Error('Expected one gate and one stair');
 return {nodes:SHIFT_NODES.length,edges:SHIFT_EDGES.length};
}
export function findShiftPath(from,to,{gateOpen=false,blocked=[]}={}){
 if(!byId.has(from)||!byId.has(to))return null;
 const dis=new Map([[from,0]]),prev=new Map(),queue=[from],closed=new Set(blocked);
 while(queue.length){queue.sort((a,b)=>dis.get(a)-dis.get(b));const id=queue.shift();if(id===to){const path=[id];while(prev.has(path[0]))path.unshift(prev.get(path[0]));return path;}
  for(const e of SHIFT_EDGES){if(e.type==='gate'&&!gateOpen)continue;const other=e.from===id?e.to:e.to===id?e.from:null;if(!other||closed.has(other))continue;const d=dis.get(id)+distance(byId.get(id),byId.get(other));if(d<(dis.get(other)??Infinity)){dis.set(other,d);prev.set(other,id);if(!queue.includes(other))queue.push(other);}}
 }
 return null;
}
export function sampleShiftSegment(from,to,t){
 const a=shiftNode(from),b=shiftNode(to);if(!a||!b)throw Error('Unknown lane');const u=Math.max(0,Math.min(1,t)),x=a.x+(b.x-a.x)*u,z=a.z+(b.z-a.z)*u;
 let y=a.y+(b.y-a.y)*u;
 if(a.y!==b.y){const s=layout.stair,progress=(s.zStart-z)/(s.zStart-s.zEnd);y=Math.max(0,Math.min(s.rise,Math.ceil(progress*s.steps)*s.rise/s.steps));}
 return{x,y,z,yaw:Math.atan2(-(b.z-a.z),b.x-a.x)+Math.PI};
}

// Conservative authored sight check for same-deck memory witnesses. Native
// player interactions still require engine traces; this is NPC perception,
// not a claim of a native server line-of-sight collision system.
export function shiftSightClear(a,b,{gateOpen=false}={}){
 if(!a||!b||![a.x,a.y,a.z,b.x,b.y,b.z].every(Number.isFinite)||Math.abs(a.y-b.y)>.45)return false;
 const n=Math.max(1,Math.ceil(dist2(a,b)/.12));
 for(let i=1;i<n;i++){const t=i/n,x=a.x+(b.x-a.x)*t,z=a.z+(b.z-a.z)*t,y=a.y+1.35+(b.y-a.y)*t;
  if(blocks.some(q=>x>q.x[0]&&x<q.x[1]&&z>q.z[0]&&z<q.z[1]&&y>q.y[0]&&y<q.y[1]))return false;
  if(z>-8.5&&z<-7.9&&(!gateOpen||Math.abs(x)>2.1))return false;
 }
 return true;
}
const dist2=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
export function shiftWalkPointClear(p,r=.18){return !!p&&[p.x,p.y,p.z].every(Number.isFinite)&&Math.abs(p.x)<=18-r&&Math.abs(p.z)<=28-r&&!collision(p.x,p.y,p.z,r);}
