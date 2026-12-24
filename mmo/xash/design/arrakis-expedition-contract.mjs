// R8 preproduction route & conservation model. No gameplay integration;
// future native runtime must authorize each crossing via collision/trace
// and each resource operation via physical object interaction. Not a timer.
export const NODES=Object.freeze([
 {id:'camp',shelter:true},{id:'rock-ledge',shelter:true},{id:'condenser',shelter:true},
 {id:'island',shelter:true},{id:'lookout',shelter:true},{id:'return-station',shelter:true},{id:'exit',shelter:true}
]);
const link=(id,a,b,cost,kind)=>Object.freeze({id,a,b,cost,kind});
export const EDGES=Object.freeze([
 link('rock-west','camp','rock-ledge',0,'shade'),
 link('rock-condenser','rock-ledge','condenser',0,'shade'),
 link('rock-lookout','condenser','lookout',0,'shade'),
 link('exposed-depart','camp','island',1,'direct'),
 link('exposed-arrive','island','lookout',1,'direct'),
 link('safe-return','lookout','return-station',0,'shade'),
 link('sheltered-exit','return-station','exit',0,'shade')
]);
const neighbors=id=>EDGES.filter(e=>e.a===id||e.b===id).map(e=>({...e,to:e.a===id?e.b:e.a}));
export function waterToSafeReturn(node){const dist=new Map(NODES.map(n=>[n.id,Infinity]));dist.set('camp',0);dist.set('return-station',0);for(let i=0;i<NODES.length;i++)for(const e of EDGES){dist.set(e.a,Math.min(dist.get(e.a),dist.get(e.b)+e.cost));dist.set(e.b,Math.min(dist.get(e.b),dist.get(e.a)+e.cost));}if(!dist.has(node))throw Error('Unknown route node');return dist.get(node);}
export function expeditionInitial(){return{node:'camp',water:0,received:0,spent:0,allocated:0,used:{},routeEdges:[],decision:null,wormSeen:false,finished:false};}
export function expeditionActions(s){
 if(s.finished)return[];
 const choices=[];
 if(s.node==='camp'&&!s.used.take)choices.push({id:'take',water:3});
 if(!s.used.take)return choices;
 for(const e of neighbors(s.node)){
   if(e.to==='exit'&&!s.decision)continue;
   if(s.water-e.cost>=waterToSafeReturn(e.to)+(s.decision?0:1))choices.push({id:e.id,to:e.to,water:-e.cost,kind:e.kind});
 }
 if(s.node==='condenser'&&!s.used.condense)choices.push({id:'condense',water:1});
 if(s.node==='lookout'&&!s.wormSeen)choices.push({id:'observe',water:0});
 if(s.node==='return-station'&&s.wormSeen&&!s.decision){
   // Both outcomes remain feasible even on the costly exposed route.
   if(s.water>=1)choices.push({id:'give',water:-1},{id:'reserve',water:-1});
 }
 if(s.node==='exit'&&s.decision)choices.push({id:'finish',water:0});
 return choices;
}
export function expeditionApply(s,id){
 const a=expeditionActions(s).find(e=>e.id===id);if(!a)return null;
 const n=structuredClone(s);n.water+=a.water;
 if(a.to){n.node=a.to;n.routeEdges.push(id);n.spent-=a.water;}
 else{n.used[id]=true;if(id==='take'||id==='condense')n.received+=a.water;if(id==='observe')n.wormSeen=true;if(id==='give'){n.allocated=1;n.decision='community';}if(id==='reserve'){n.allocated=1;n.decision='expedition';}if(id==='finish')n.finished=true;}
 if(n.water<0||n.water!==n.received-n.spent-n.allocated)throw Error('Water conservation violated');
 return n;
}
export function replayExpedition(history){if(!Array.isArray(history)||history.length>120)throw Error('Invalid design history');let s=expeditionInitial();for(const id of history){s=expeditionApply(s,id);if(!s)throw Error('Invalid route/action '+id);}return s;}
