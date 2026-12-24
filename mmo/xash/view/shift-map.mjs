import layout from './shift-vii-layout.json' with {type:'json'};
const byArea=Object.fromEntries(layout.interactions.map(a=>[a.id,a.area]));
const names={entry:'Вход',plaza:'Площадь', 'public-gallery':'Публичная галерея','service-gallery':'Служебная галерея','public-archive':'Архив · +3 м',ration:'Окно пайка'};
export function shiftAreaAt(pos){
 if(!pos||![pos.x,pos.y,pos.z].every(Number.isFinite))return null;
 return layout.zones.find(z=>Math.abs(z.level-pos.y)<.7&&pos.x>=z.x[0]&&pos.x<=z.x[1]&&pos.z>=z.z[0]&&pos.z<=z.z[1])?.id??null;
}
export function shiftMapProjection(state,visited=[],position=null){
 const known=new Set(['entry',...visited]);
 for(const key of Object.keys(state.used??{}))if(state.used[key]){
  const map={accept:'clerk',listen:'worker','worker-copy':'worker','skill-trust-copy':'worker','confirm-witness':'queue-witness','service-access':'engineer','record-signal':'service-panel','skill-selftest':'service-panel','print-counter-copy':'service-panel','read-rule':'public-regulation','inspect-seal':'public-registry','skill-regulation':'public-registry','skill-observe-seal':'public-registry','archive-copy':'public-archive',ration:'ration',exit:'exit'};
  const area=byArea[map[key]];if(area)known.add(area);
 }
 const current=shiftAreaAt(position);if(current)known.add(current);
 const zones=layout.zones.filter(z=>known.has(z.id)).map(z=>({id:z.id,name:names[z.id],level:z.level,x:[...z.x],z:[...z.z]}));
 // No hidden rooms, NPC coordinates or undiscovered quest markers.
 return{zones,current,position:current?{x:position.x,z:position.z,y:position.y}:null,stairs:known.has('public-gallery')?{x:layout.stair.x,z:[layout.stair.zEnd,layout.stair.zStart]}:null};
}
